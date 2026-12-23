#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
git init -qb main
git add -A
git -c user.name=t -c user.email=t@example.com commit -qm "chore: start"
