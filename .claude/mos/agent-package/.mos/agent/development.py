"""Explicit, hash-bound approval of feature work using the existing bounded runner."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import time

from common import Blocked, ROOT, host_repo, path_protected, run

BRIEF_PATH = '.mos/approved-brief.json'


def brief(root):
    path = root / BRIEF_PATH
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 150000:
        raise Blocked('Approved brief missing, linked or oversized')
    raw = path.read_bytes()
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError):
        raise Blocked('Invalid approved brief')
    if (not isinstance(data, dict) or data.get('schema') != 'mos-project-brief' or data.get('version') != 1
            or data.get('status') != 'APPROVED_FOR_HANDOFF' or not isinstance(data.get('requirements'), dict)
            or not isinstance(data.get('plan'), str) or not 1 <= len(data['plan']) <= 40000):
        raise Blocked('Export and review an approved project brief first')
    return data, hashlib.sha256(raw).hexdigest()


def validate_paths(config, spec):
    paths = spec.get('approved_paths')
    if not isinstance(paths, list) or not 1 <= len(paths) <= 30:
        raise Blocked('Set specific development.approved_paths in .mos/config.json first')
    if any(not isinstance(p, str) or not p or p.startswith('/') or '\\' in p or '..' in Path(p).parts
           or path_protected(p.rstrip('/'), config) for p in paths):
        raise Blocked('Development scope includes an invalid or protected path')
    maximum = spec.get('max_files', 8)
    if type(maximum) is not int or not 1 <= maximum <= 20:
        raise Blocked('Development max_files must be between 1 and 20')
    return paths


def approve(config, root, developer):
    if not isinstance(developer, str) or not 1 <= len(developer.strip()) <= 160:
        raise Blocked('Supply --developer with your name to record this execution approval')
    data, sha = brief(root)
    spec = config.get('development', {})
    validate_paths(config, spec)
    repo = data['requirements'].get('repository', '')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repo):
        raise Blocked('The brief must identify owner/repository')
    # Owner records the base before committing approval files. At runtime only
    # the two approval files may differ from this base.
    base = run(['git', 'rev-parse', 'HEAD'], cwd=root, capture=True).strip()
    if not re.fullmatch(r'[a-f0-9]{40}', base):
        raise Blocked('Cannot identify the approval base commit')
    spec.update({'enabled': True, 'brief_sha256': sha, 'repository': repo,
                 'approved_by': developer.strip(), 'approved_at': int(time.time()),
                 'expires_at': int(time.time()) + 86400, 'base_commit': base})
    config['development'] = spec
    (root / '.mos/config.json').write_text(json.dumps(config, indent=2) + '\n')
    return spec


def configure(config, root=ROOT):
    data, sha = brief(root)
    spec = config.get('development', {})
    if (spec.get('enabled') is not True or spec.get('brief_sha256') != sha
            or not isinstance(spec.get('approved_by'), str) or not spec['approved_by'].strip()
            or type(spec.get('expires_at')) is not int or spec['expires_at'] <= time.time()
            or spec.get('repository') != host_repo() or data['requirements'].get('repository') != host_repo()):
        raise Blocked('Feature approval missing, changed, expired or for another repository')
    paths = validate_paths(config, spec)
    base = spec.get('base_commit', '')
    if not re.fullmatch(r'[a-f0-9]{40}', base):
        raise Blocked('Invalid approval base')
    # Diff against the reviewed base, not arbitrary later source changes.
    run(['git', 'merge-base', '--is-ancestor', base, 'HEAD'], cwd=root)
    diff = run(['git', 'diff', '--name-only', base, 'HEAD'], cwd=root, capture=True).splitlines()
    if set(diff) - {BRIEF_PATH, '.mos/config.json'}:
        raise Blocked('Project changed after approval; inspect and approve again')
    if run(['git', 'status', '--porcelain', '-uall'], cwd=root, capture=True).strip():
        raise Blocked('Commit the reviewed approval files before running a build')
    result = copy.deepcopy(config)
    result['repair'] = {'enabled': True, 'approved_paths': paths, 'max_files': spec.get('max_files', 8),
                        'instructions': data['plan']}
    result['_development'] = True
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--approve', action='store_true')
    parser.add_argument('--developer')
    args = parser.parse_args()
    try:
        if args.approve:
            config_path = ROOT / '.mos/config.json'
            if config_path.is_symlink():
                raise Blocked('Linked config refused')
            config = json.loads(config_path.read_text())
            approve(config, ROOT, args.developer)
            print('Recorded execution approval for 24 hours. Review and commit .mos/config.json and .mos/approved-brief.json; then run the manual build task. No build started.')
        else:
            import repair
            raise SystemExit(repair.main('build'))
    except (Blocked, OSError, ValueError) as error:
        parser.exit(2, str(error) + '\n')
