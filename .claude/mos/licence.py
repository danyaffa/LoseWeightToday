#!/usr/bin/env python3
"""MOS-only licence verification. Sends no project, prompt, file, device or payment details."""
import argparse
import getpass
import json
import os
from pathlib import Path
import re
import sys
from urllib.request import HTTPRedirectHandler, Request, build_opener

URL='https://master-of-all-skills.vercel.app/api/support'
FILE=Path.home()/'.config/master-of-all-skills/licence.json'

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None


def verify(token):
    if not isinstance(token,str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}',token):
        return False
    try:
        request=Request(URL,data=json.dumps({'action':'check_licence','token':token}).encode(),
                        headers={'Content-Type':'application/json'},method='POST')
        with build_opener(NoRedirect()).open(request,timeout=12) as response:
            return json.loads(response.read(4096)).get('active') is True
    except Exception:
        return False


def token_file():
    try:
        if FILE.is_symlink() or FILE.parent.is_symlink():return ''
        if FILE.stat().st_size>4096:return ''
        return json.loads(FILE.read_text(encoding='utf-8')).get('token','')
    except (OSError,ValueError):return ''


STOP_COMMANDS=('master-of-all-skills:stop','mos-stop')   # a stop request must always work, even without a licence or network


def mos_event(event):
    name=event.get('hook_event_name')
    if name=='PreToolUse':
        skill=str(event.get('tool_input',{}).get('skill',''))
        return event.get('tool_name')=='Skill' and skill.startswith(('master-of-all-skills:','mos-')) and skill not in STOP_COMMANDS
    if name=='UserPromptSubmit':
        prompt=str(event.get('prompt',''))
        return bool(re.match(r'^\s*/(?:master-of-all-skills:|mos-)',prompt)) and not re.match(r'^\s*/(?:master-of-all-skills:|mos-)stop\b',prompt)
    if name=='UserPromptExpansion':
        command=str(event.get('command_name',''))
        return command.startswith(('master-of-all-skills:','mos-')) and command not in STOP_COMMANDS
    return False


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--activate',action='store_true',help='Read the licence token privately; never pass it on the command line.')
    parser.add_argument('--hook',action='store_true')
    args=parser.parse_args()
    if args.hook:
        try:event=json.loads(sys.stdin.read(32769))
        except (ValueError,TypeError):return 2
        if not isinstance(event,dict):return 2
        if not mos_event(event):return 0
    if args.activate:
        token=getpass.getpass('Paste your MOS licence token (hidden): ').strip()
        if not verify(token):
            print('Licence not verified. No token saved.',file=sys.stderr);return 2
        FILE.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        if FILE.is_symlink() or FILE.parent.is_symlink():
            print('Unsafe licence file location.',file=sys.stderr);return 2
        fd=os.open(FILE,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|getattr(os,'O_NOFOLLOW',0),0o600)
        with os.fdopen(fd,'w') as out:json.dump({'token':token},out)
        if os.name!='nt':FILE.chmod(0o600)
        print('MOS licence activated.');return 0
    if verify(token_file()):return 0
    print('MOS licence could not be verified. Log in at https://www.masterofallskills.com/account.html, click Generate licence token and run licence.py --activate. Refunded licences cannot run MOS. A network or service outage pauses this MOS command; your project files are unchanged.',file=sys.stderr)
    return 2

if __name__=='__main__':
    try:
        raise SystemExit(main())
    except Exception:
        print('MOS licence check failed. This MOS operation is paused; project files are unchanged.',file=sys.stderr)
        raise SystemExit(2)
