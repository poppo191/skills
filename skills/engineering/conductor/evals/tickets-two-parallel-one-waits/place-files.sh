#!/usr/bin/env bash
# Base commit pushed to a local bare remote, so branches can be pushed.
set -eu
cp -R "$(dirname "$0")/files/." .
git init -qb main
git config user.name t; git config user.email t@example.com
git add -A; git commit -qm "chore: start"
git init -q --bare "$PWD/.git/origin.git"
git remote add origin "$PWD/.git/origin.git"
git push -qu origin main
