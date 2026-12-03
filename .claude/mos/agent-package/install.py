#!/usr/bin/env python3
"""Install inert MOS files in an existing repository, preserving existing work.

  python3 install.py <repo>                      preview a new installation
  python3 install.py <repo> --apply              install (refuses if agent files already differ)
  python3 install.py <repo> --upgrade            preview an upgrade from an earlier MOS agent release
  python3 install.py <repo> --upgrade --apply    upgrade: replaces only agent files you never edited
  add --replace-modified                         also replace edited agent files, after backing them up to
                                                 .mos/upgrade-backup/ (review them in the pull request)
.mos/config.json (your settings) is never changed by any of these.
"""
import argparse
import hashlib
from pathlib import Path
import json
import shutil
import time

SOURCE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def known_hashes():
    try:
        return {k: set(v) for k, v in json.loads((SOURCE / 'RELEASES.json').read_text()).items()}
    except (OSError, ValueError):
        return {}


def write_version_record(root):
    """Same .mos/VERSION format install.sh writes: version plus sha256 of the installed agent files."""
    import re
    version = re.search(r'VERSION = "([^"]+)"', (SOURCE / '.mos/agent/common.py').read_text()).group(1)
    files = sorted([*root.glob('.mos/agent/*.py'), *root.glob('.mos/agent/tests/*.py'), root / '.github/workflows/mos-agent.yml'])
    lines = ['version=' + version] + ['%s  %s' % (sha(f), f.relative_to(root).as_posix()) for f in files if f.is_file()]
    (root / '.mos' / 'VERSION').write_text('\n'.join(lines) + '\n')


def installation(destination, apply=False, upgrade=False, replace_modified=False):
    root = Path(destination).expanduser().absolute()
    if root.is_symlink() or not (root / '.git').exists():
        raise ValueError('Choose an existing Git checkout, not a symlink.')
    files = sorted(p for p in (SOURCE / '.mos').rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    files += [SOURCE / '.github/workflows/mos-agent.yml']
    entries = [(p, root / p.relative_to(SOURCE)) for p in files]
    config = root / '.mos/config.json'
    if config.is_symlink():
        raise ValueError('Linked configuration path refused.')
    if not config.exists():
        entries.append((SOURCE / '.mos/config.example.json', config))
    # Validate the entire plan before creating anything.
    for src, dst in entries:
        if src.is_symlink() or any(p.is_symlink() for p in [dst, *dst.parents]):
            raise ValueError('Linked installation paths are refused.')
        if dst.exists() and not dst.is_file():
            raise ValueError('Existing agent path is not a file: ' + str(dst.relative_to(root)))
    known, plan, edited = known_hashes(), [], []
    for src, dst in entries:
        rel = str(dst.relative_to(root))
        if not dst.exists():
            plan.append(('COPY', src, dst))
        elif dst.read_bytes() == src.read_bytes() or dst == config:
            plan.append(('KEEP', src, dst))
        elif not upgrade:
            raise ValueError('Existing agent file differs; review it before installing: ' + rel
                             + ' (to upgrade from an earlier MOS agent, add --upgrade)')
        elif sha(dst) in known.get(rel, set()):
            plan.append(('UPGRADE', src, dst))
        elif replace_modified:
            plan.append(('BACKUP+UPGRADE', src, dst))
        else:
            edited.append(rel)
    if edited:
        raise ValueError('These agent files were edited in your repository, so they are not replaced automatically: '
                         + ', '.join(edited) + '. Review them, or add --replace-modified to back them up to '
                         '.mos/upgrade-backup/ and replace them.')
    backup = root / '.mos' / 'upgrade-backup' / time.strftime('%Y%m%d-%H%M%S')
    for action, src, dst in plan:
        print(action + ' ' + str(src.relative_to(SOURCE)) + ' -> ' + str(dst))
        if not apply or action == 'KEEP':
            continue
        if action == 'BACKUP+UPGRADE':
            saved = backup / dst.relative_to(root)
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(dst, saved)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    if apply:
        write_version_record(root)
    if not apply:
        print('Preview only. Add --apply to make these changes. Existing .mos/config.json is preserved.')
    else:
        print('Installed files only. No workflow enabled, credentials changed, commands run or project files overwritten.'
              + (' Edited agent files were backed up to ' + str(backup.relative_to(root)) + '.' if backup.exists() else '')
              + ' Commit on a branch and review the pull request.')
    return entries


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('repository')
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--upgrade', action='store_true', help='upgrade an earlier MOS agent installation')
    parser.add_argument('--replace-modified', action='store_true', help='with --upgrade: back up and replace edited agent files')
    args = parser.parse_args()
    if args.replace_modified and not args.upgrade:
        parser.exit(2, '--replace-modified only works with --upgrade\n')
    try:
        installation(args.repository, args.apply, args.upgrade, args.replace_modified)
    except (ValueError, OSError) as error:
        parser.exit(2, str(error) + '\n')
