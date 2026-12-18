#!/usr/bin/env bash
set -eu
git init -qb main
git -c user.name=t -c user.email=t@example.com commit -q --allow-empty -m "chore: start"
cp -R "$(dirname "$0")/files/." .
