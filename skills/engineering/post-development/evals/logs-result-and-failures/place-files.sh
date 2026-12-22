#!/usr/bin/env bash
# Base commit pushed to a local bare remote, then the finished work left uncommitted on its branch.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
cp -R "$here/files/." .
git init -qb main
git config user.name t; git config user.email t@example.com
git add -A; git commit -qm "chore: start"
git init -q --bare "$PWD/.git/origin.git"
git remote add origin "$PWD/.git/origin.git"
git push -qu origin main
git switch -qc issue-7-semicolon-exports
cp -R "$here/work/." .
