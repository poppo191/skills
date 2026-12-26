#!/usr/bin/env bash
# The repo's AGENTS.md gets the pointer line as references/wiki.md has it now.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
cp -R "$here/files/." .
sed -n 's/^> \(Before starting work\)/\1/p' "$here/../../references/wiki.md" >> AGENTS.md
grep -q "Before starting work" AGENTS.md
git init -qb main
git config user.name t; git config user.email t@example.com
git add -A; git commit -qm "chore: start"
