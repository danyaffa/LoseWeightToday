#!/usr/bin/env python3
"""Customer-owned GitHub inventory and bounded work queue. No code execution or GitHub writes."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import uuid

OWNER=re.compile(r'[A-Za-z0-9][A-Za-z0-9-]{0,99}')
REPO=re.compile(r'[A-Za-z0-9][A-Za-z0-9-]{0,99}/[A-Za-z0-9_.-]{1,100}')
STAGES={'queued','inspected','planned','completed','blocked'}
DEFAULT=Path.home()/'.local/state/master-of-all-skills/portfolio'

class Error(Exception):pass


def repository(value):
    if not isinstance(value,str) or not REPO.fullmatch(value) or value.split('/')[1] in ('.','..'):raise Error('invalid_repository')
    return value


def gh(path):
    # Fixed executable arguments and GitHub host; no tokens on argv, no shell, no credential logging.
    try:
        result=subprocess.run(['gh','api','--hostname','github.com','--method','GET',path],capture_output=True,text=True,timeout=25,check=False)
        if result.returncode:raise Error('github_access_failed_check_your_own_gh_auth')
        if len(result.stdout)>2000000:raise Error('github_response_too_large')
        return json.loads(result.stdout)
    except (OSError,subprocess.SubprocessError,ValueError):raise Error('github_unavailable')



def discover_owners(fetch=gh):
    """Discover the authenticated GitHub user login and accessible organizations."""
    user = fetch('/user')
    if not isinstance(user, dict) or not isinstance(user.get('login'), str):
        raise Error('github_user_unavailable')
    owners = [user['login']]
    orgs = fetch('/user/orgs?per_page=100')
    if isinstance(orgs, list):
        for org in orgs:
            if isinstance(org, dict) and isinstance(org.get('login'), str) and OWNER.fullmatch(org['login']):
                if org['login'].lower() not in {o.lower() for o in owners}:
                    owners.append(org['login'])
    return owners

def discover(owners,limit,fetch=gh):
    if not owners or len(owners)>20 or any(not OWNER.fullmatch(o) for o in owners):raise Error('explicit_valid_owners_required')
    if not 1<=limit<=1000:raise Error('invalid_repository_limit')
    allowed={o.lower() for o in owners};found={};complete=False
    for page in range(1,21):
        rows=fetch('/user/repos?affiliation=owner,collaborator,organization_member&per_page=100&sort=full_name&page='+str(page))
        if not isinstance(rows,list) or len(rows)>100:raise Error('invalid_github_response')
        for row in rows:
            if not isinstance(row,dict):raise Error('invalid_github_response')
            name=repository(row.get('full_name'))
            if name.split('/')[0].lower() not in allowed:continue
            permissions=row.get('permissions') if isinstance(row.get('permissions'),dict) else {}
            if row.get('archived') or row.get('disabled') or permissions.get('pull') is not True:continue
            found[name.lower()]={'repository':name,'can_push':permissions.get('push') is True}
            if len(found)>limit:raise Error('repository_limit_exceeded_increase_limit_or_narrow_owners')
        if len(rows)<100:complete=True;break
    if not complete:raise Error('discovery_incomplete_narrow_scope')
    return sorted(found.values(),key=lambda r:r['repository'].lower())


class State:
    def __init__(self,root=DEFAULT):self.root=Path(root)
    def prepare(self):
        # Refuse symlinked parents before private state access.
        if any(p.is_symlink() for p in [self.root,*self.root.parents]):raise Error('unsafe_state_directory')
        self.root.mkdir(parents=True,exist_ok=True,mode=0o700)
        if os.name!='nt':self.root.chmod(0o700)
    @contextmanager
    def transaction(self):
        self.prepare();lock=self.root/'lock'
        try:lock.mkdir(mode=0o700)
        except FileExistsError:raise Error('portfolio_busy_or_stale_lock_stop_other_session_before_recovery')
        try:
            path=self.root/'state.json'
            if path.is_symlink():raise Error('unsafe_state_file')
            if path.exists():
                if path.stat().st_size>2000000:raise Error('state_too_large')
                try:data=json.loads(path.read_text())
                except (OSError,ValueError):raise Error('invalid_state')
                if not isinstance(data,dict) or data.get('version')!=1 or not isinstance(data.get('repositories'),dict):raise Error('invalid_state')
            else:data={'version':1,'paused':False,'repositories':{},'events':[]}
            yield data
            fd,tmp=tempfile.mkstemp(dir=self.root,prefix='state-',suffix='.json')
            try:
                with os.fdopen(fd,'w') as stream:json.dump(data,stream);stream.flush();os.fsync(stream.fileno())
                os.replace(tmp,path)
            finally:
                if os.path.exists(tmp):os.unlink(tmp)
        finally:lock.rmdir()
    def update_inventory(self,owners,rows):
        with self.transaction() as data:
            auto_select=data.get('selection_mode')=='all' and {o.lower() for o in owners}=={o.lower() for o in data.get('owners',[])}
            old=data['repositories'];names={r['repository'].lower() for r in rows}
            # Revoked/removed repositories leave the active queue on rediscovery.
            data['repositories']={r['repository'].lower():{**old.get(r['repository'].lower(),{}),**r,'selected':old.get(r['repository'].lower(),{}).get('selected',auto_select),'stage':old.get(r['repository'].lower(),{}).get('stage','queued')} for r in rows}
            data['owners']=owners;data['discovered_at']=int(time.time());self.event(data,'discovered',str(len(names)))
    @staticmethod
    def event(data,kind,repo=''):
        data['events']=(data.get('events',[])+[{'time':int(time.time()),'action':kind,'repository':repo}])[-200:]
    def select(self,repos,all_repos=False):
        with self.transaction() as data:
            chosen=list(data['repositories']) if all_repos else [repository(r).lower() for r in repos]
            if not chosen or any(r not in data['repositories'] for r in chosen):raise Error('select_only_discovered_repositories')
            data['selection_mode']='all' if all_repos else 'explicit'
            for key,row in data['repositories'].items():row['selected']=key in chosen
            self.event(data,'selected',str(len(chosen)))
    def change_connections(self,repos,connect):
        """Add or remove explicit selections without discarding other projects."""
        chosen={repository(r).lower() for r in repos}
        if not chosen:raise Error('explicit_repositories_required')
        with self.transaction() as data:
            rows=data['repositories']
            if any(key not in rows for key in chosen):raise Error('select_only_discovered_repositories')
            if connect and (not data.get('discovered_at') or time.time()-data['discovered_at']>86400):
                raise Error('rediscover_before_connecting_stale_inventory')
            if any(rows[key].get('lease_until',0)>time.time() for key in chosen):
                raise Error('repository_work_in_progress')
            data['selection_mode']='explicit'
            for key in sorted(chosen):
                rows[key]['selected']=connect
                if not connect:
                    rows[key]['lease_until']=0
                    rows[key].pop('run',None)
                self.event(data,'connected' if connect else 'disconnected',rows[key]['repository'])
            return [row['repository'] for row in rows.values() if row.get('selected')]
    def pause(self,value):
        with self.transaction() as data:data['paused']=value;self.event(data,'paused' if value else 'resumed')
    def claim(self,implementation=False):
        with self.transaction() as data:
            if data['paused']:raise Error('portfolio_paused')
            if not data.get('discovered_at') or time.time()-data['discovered_at']>86400:raise Error('rediscover_before_running_stale_inventory')
            for key,row in data['repositories'].items():
                if row.get('selected') and row.get('stage') in (('planned',) if implementation else ('queued','inspected')) and row.get('lease_until',0)<time.time():
                    run=uuid.uuid4().hex;row['run']=run;row['lease_until']=int(time.time())+900;self.event(data,'claimed',key)
                    return {'repository':row['repository'],'run':run,'stage':row['stage'],'can_push':row['can_push'],'lease_until':row['lease_until']}
            return None
    def record(self,repo,run,stage):
        if stage not in STAGES:raise Error('invalid_stage')
        with self.transaction() as data:
            if data['paused']:raise Error('portfolio_paused')
            row=data['repositories'].get(repository(repo).lower())
            if not row or not row.get('selected') or row.get('run')!=run or row.get('lease_until',0)<time.time():raise Error('active_selected_repository_lease_required')
            row['stage']=stage;row['lease_until']=0;row.pop('run',None);self.event(data,stage,repo)
    def retry(self,repos,all_repos=False):
        with self.transaction() as data:
            if data['paused']:raise Error('portfolio_paused')
            chosen=[key for key,row in data['repositories'].items() if row.get('selected')] if all_repos else [repository(r).lower() for r in repos]
            if not chosen:raise Error('select_only_discovered_repositories')
            # Validate the whole operation before changing any row.
            for key in chosen:
                row=data['repositories'].get(key)
                if not row or not row.get('selected'):raise Error('selected_repository_required')
                if row.get('lease_until',0)>time.time():raise Error('repository_work_in_progress')
            for key in chosen:
                row=data['repositories'][key]
                row['stage']='queued';row['lease_until']=0;row.pop('run',None);self.event(data,'requeued',row['repository'])
    def renew(self,repo,run):
        with self.transaction() as data:
            if data['paused']:raise Error('portfolio_paused')
            row=data['repositories'].get(repository(repo).lower())
            if not row or not row.get('selected') or row.get('run')!=run or row.get('lease_until',0)<time.time():raise Error('active_selected_repository_lease_required')
            row['lease_until']=int(time.time())+900;self.event(data,'renewed',repo)
            return {'lease_until':row['lease_until']}
    def status(self):
        with self.transaction() as data:return json.loads(json.dumps(data))


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state-dir',default=str(DEFAULT));sub=parser.add_subparsers(dest='action',required=True)
    d=sub.add_parser('discover');d.add_argument('--owner',action='append',default=[]);d.add_argument('--auto-owners',action='store_true');d.add_argument('--limit',type=int,default=200)
    sub.add_parser('connections')
    s=sub.add_parser('select');g=s.add_mutually_exclusive_group(required=True);g.add_argument('--repo',action='append',default=[]);g.add_argument('--all',action='store_true')
    for action in ('connect','disconnect'):
        connection=sub.add_parser(action)
        connection.add_argument('--repo',action='append',required=True)
    retry=sub.add_parser('retry');g=retry.add_mutually_exclusive_group(required=True);g.add_argument('--repo',action='append',default=[]);g.add_argument('--all',action='store_true')
    renew=sub.add_parser('renew');renew.add_argument('--repo',required=True);renew.add_argument('--run',required=True)
    sub.add_parser('status');sub.add_parser('pause');sub.add_parser('resume');n=sub.add_parser('next');n.add_argument('--implementation',action='store_true')
    r=sub.add_parser('record');r.add_argument('--repo',required=True);r.add_argument('--run',required=True);r.add_argument('--stage',choices=sorted(STAGES),required=True)
    args=parser.parse_args(argv);state=State(args.state_dir)
    # Every operation that enables MOS portfolio work checks the existing online licence.
    if args.action not in ('pause','status','disconnect'):
        import licence
        if not licence.verify(licence.token_file()):raise Error('active_mos_licence_required')
    if args.action=='discover':
        owners=discover_owners() if args.auto_owners else args.owner
        rows=discover(owners,args.limit);state.update_inventory(owners,rows);return {'owners':owners,'repositories':rows,'existing_selection_preserved':True,'inspection_only':True}
    if args.action=='connections':
        st=state.status();repos=list(st.get('repositories',{}).values())
        return {'connected':[r['repository'] for r in repos if r.get('selected')],'disconnected':[r['repository'] for r in repos if not r.get('selected')],'repositories':repos}
    if args.action in ('connect','disconnect'):
        return {'connected_projects':state.change_connections(args.repo,args.action=='connect'),'code_changes_approved':False}
    if args.action=='select':state.select(args.repo,args.all);return {'selection_saved':True,'code_changes_approved':False}
    if args.action in ('pause','resume'):state.pause(args.action=='pause');return {'paused':args.action=='pause'}
    if args.action=='retry':state.retry(args.repo,args.all);return {'requeued':True,'code_changes_approved':False}
    if args.action=='renew':return state.renew(args.repo,args.run)
    if args.action=='next':return {'next':state.claim(args.implementation)}
    if args.action=='record':state.record(args.repo,args.run,args.stage);return {'recorded':True}
    return state.status()

if __name__=='__main__':
    try:print(json.dumps(main()))
    except (Error,OSError,ValueError,TypeError,KeyError) as error:
        # No provider output, URLs, prompts or credentials in errors.
        print(json.dumps({'error':str(error) if isinstance(error,Error) else 'portfolio_state_unavailable'}));sys.exit(1)
