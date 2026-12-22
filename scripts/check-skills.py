#!/usr/bin/env python3
"""Check that the skill listings match the skills/ tree: check-skills.py [repo]

Shipped buckets are listed in README.md, their bucket README.md and .claude-plugin/plugin.json,
each linked to its SKILL.md. Other buckets appear in neither README.md nor plugin.json.
Every SKILL.md names its own folder and has a description. Tests: test_check_skills.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

SHIPPED = ["engineering", "productivity", "misc"]
UNSHIPPED = ["personal", "in-progress", "deprecated"]
PLUGIN = ".claude-plugin/plugin.json"
# A list item that opens with a linked skill name, then its description: - **[name](./path/SKILL.md)** — text
ENTRY = re.compile(r"^\s*[-*]\s+\**\[([^\]]+)\]\(\./([^)]+)/SKILL\.md\)\**[ \t]*(?:[—–:-]+[ \t]*(\S.*))?", re.M)
LINK = re.compile(r"\]\(\./([^)]+)/SKILL\.md\)")


def frontmatter(text):
    # shortcut: reads the one-line and block values skills use, not all of YAML; use PyYAML if that stops being enough
    m = re.match(r"---\n(.*?\n)---\n", text, re.S)
    found = re.findall(r"^([\w-]+):[ \t]*(.*)\n((?:[ \t]+.*\n)*)", m[1], re.M) if m else []
    # a block value comes back quoted, since like a quoted one it may hold any text
    return {key: f'"{more.strip()}"' if re.fullmatch(r"[>|][+-]?", value) else value for key, value, more in found}


def files_in(repo):
    """Every file git tracks or would track, so ignored leftovers don't count."""
    names = subprocess.run(["git", "ls-files", "-coz", "--exclude-standard"], cwd=repo, check=True,
                           capture_output=True, text=True).stdout.split("\0")
    return sorted(n for n in names if n and (repo / n).is_file())


def check_skill(repo, bucket, name):
    path = f"skills/{bucket}/{name}/SKILL.md"
    meta = frontmatter((repo / path).read_text())
    if meta.get("name", "").strip("\"'") != name:
        yield f"{path}: frontmatter name is not {name!r}"
    description = meta.get("description", "")
    if not description.strip("\"'"):
        yield f"{path}: frontmatter has no description"
    elif description[0] not in "\"'" and ": " in description:
        yield f"{path}: frontmatter description needs quotes, it contains ': '"


def check_entries(file, text, wanted):
    """wanted: {the path an entry links to: the skill's name}"""
    entries = {path: (label, description) for label, path, description in ENTRY.findall(text)}
    for path, name in wanted.items():
        if path not in entries:
            yield f"{file}: no entry linking to ./{path}/SKILL.md"
            continue
        label, description = entries[path]
        if label != name:
            yield f"{file}: link text {label!r} is not the skill {name!r}"
        if not description:
            yield f"{file}: {name} has no one-line description"


def check(repo):
    files = files_in(repo)
    folders = sorted({tuple(f.split("/")[1:3]) for f in files if re.match(r"skills/[^/]+/[^/]+/", f)})
    skills = [(b, n) for b, n in folders if f"skills/{b}/{n}/SKILL.md" in files]
    errors = []
    for bucket in sorted({f.split("/")[1] for f in files if re.match(r"skills/[^/]+/", f)}):
        if bucket not in SHIPPED + UNSHIPPED:
            errors.append(f"skills/{bucket}: not a known bucket ({', '.join(SHIPPED + UNSHIPPED)})")
        elif f"skills/{bucket}/README.md" not in files:
            errors.append(f"skills/{bucket}/README.md: missing")
    known = [(b, n) for b, n in folders if b in SHIPPED + UNSHIPPED]
    for bucket, name in known:
        if (bucket, name) in skills:
            errors += check_skill(repo, bucket, name)
        else:
            errors.append(f"skills/{bucket}/{name}: no SKILL.md")

    shipped = {f"skills/{b}/{n}": n for b, n in skills if b in SHIPPED}
    readme = (repo / "README.md").read_text()
    errors += check_entries("README.md", readme, shipped)
    errors += [f"README.md: ./{p} is not a shipped skill" for p in sorted(set(LINK.findall(readme)) - shipped.keys())]
    for bucket, name in skills:
        listed = rf"^\s*[-*]\s+[*`\[]*{re.escape(name)}(?![\w-])"
        by_name = name not in shipped.values() and re.search(listed, readme, re.M)
        if bucket in UNSHIPPED and (f"skills/{bucket}/{name}" in readme or by_name):
            errors.append(f"README.md: mentions unshipped skills/{bucket}/{name}")

    plugin = json.loads((repo / PLUGIN).read_text())["skills"]
    errors += [f"{PLUGIN}: no entry ./{p}" for p in shipped if f"./{p}" not in plugin]
    for entry in plugin:
        if not re.fullmatch(r"\./skills/[^/]+/[^/]+", entry):
            errors.append(f"{PLUGIN}: bad entry {entry!r}")
        elif entry[2:] not in shipped:
            errors.append(f"{PLUGIN}: {entry} is not a shipped skill")

    for bucket in SHIPPED + UNSHIPPED:
        file = f"skills/{bucket}/README.md"
        if file in files:
            text, have = (repo / file).read_text(), {n: n for b, n in skills if b == bucket}
            errors += check_entries(file, text, have)
            errors += [f"{file}: ./{p}/SKILL.md does not exist" for p in sorted(set(LINK.findall(text)) - have.keys())]
    return errors


if __name__ == "__main__":
    problems = check(Path(sys.argv[1]) if sys.argv[1:] else Path(__file__).resolve().parent.parent)
    print("\n".join(problems) or "ok")
    sys.exit(1 if problems else 0)
