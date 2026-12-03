#!/usr/bin/env bash
set -eu
root=${1:-.}
[ -d "$root" ] || { printf '%s\n' 'Project directory not found.' >&2; exit 1; }
cd "$root"
printf '%s\n' 'READ ONLY INVENTORY - not a completed audit' "Directory: $(pwd)"
if command -v git >/dev/null 2>&1 && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git status --short
  git diff --stat
  git log -1 --format='HEAD %h %s'
fi
for item in AGENTS.md CLAUDE.md package.json package-lock.json pnpm-lock.yaml yarn.lock bun.lock bun.lockb next.config.js next.config.mjs next.config.ts firebase.json firestore.rules firestore.indexes.json vercel.json; do
  if [ -f "$item" ]; then printf 'Present: %s\n' "$item"; fi
done
for folder in app src/app pages src/pages; do
  if [ -d "$folder" ]; then
    printf 'Route candidate files under %s\n' "$folder"
    find "$folder" -type f \( -name 'page.*' -o -name 'route.*' -o -name 'layout.*' -o -name '*.tsx' -o -name '*.jsx' \) -print
  fi
done
printf '%s\n' 'Read actual source, imports, rules and scripts next. No tests were run.'
