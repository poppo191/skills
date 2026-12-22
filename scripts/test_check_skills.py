#!/usr/bin/env python3
"""Tests for the scripts beside this file, run as commands on a small repo."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
PLUGIN = ".claude-plugin/plugin.json"
A = "skills/engineering/a/SKILL.md"
BUCKET = "skills/engineering/README.md"


def skill(name, description="does it"):
    return f"---\nname: {name}\ndescription: {description}\n---\nbody\n"


class Repo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "repo"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        self.write(".gitignore", ".DS_Store\n*-workspace/\n")
        self.write("README.md", "- **[a](./skills/engineering/a/SKILL.md)** — does a\n")
        self.write(PLUGIN, json.dumps({"skills": ["./skills/engineering/a"]}))
        self.write(BUCKET, "- **[a](./a/SKILL.md)** — does a\n")
        self.write(A, skill("a"))
        self.write("skills/engineering/a/evals/x/SKILL.md", "fixture, not a skill\n")
        self.write("skills/deprecated/README.md", "- **[z](./z/SKILL.md)** — old\n")
        self.write("skills/deprecated/z/SKILL.md", skill("z"))

    def write(self, path, text):
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_text(text)

    def append(self, path, text):
        self.write(path, (self.root / path).read_text() + text)

    def errors(self):
        run = subprocess.run([sys.executable, SCRIPTS / "check-skills.py", self.root], capture_output=True, text=True)
        self.assertEqual(run.stderr, "")
        lines = run.stdout.splitlines()
        self.assertEqual(run.returncode, 0 if lines == ["ok"] else 1, run.stdout)
        return [] if lines == ["ok"] else lines


class Listings(Repo):
    def test_matching_listings_pass(self):
        self.assertEqual(self.errors(), [])

    def test_unlisted_skill_fails_in_all_three_places(self):
        self.write("skills/engineering/b/SKILL.md", skill("b"))
        self.assertEqual(self.errors(), [
            "README.md: no entry linking to ./skills/engineering/b/SKILL.md",
            f"{PLUGIN}: no entry ./skills/engineering/b",
            f"{BUCKET}: no entry linking to ./b/SKILL.md"])

    def test_links_to_removed_skill_fail(self):
        self.append("README.md", "- **[gone](./skills/engineering/gone/SKILL.md)** — x\n")
        self.append(BUCKET, "- **[gone](./gone/SKILL.md)** — x\n")
        self.write(PLUGIN, '{"skills": ["./skills/engineering/a", "./skills/engineering/gone"]}')
        self.assertEqual(self.errors(), [
            "README.md: ./skills/engineering/gone is not a shipped skill",
            f"{PLUGIN}: ./skills/engineering/gone is not a shipped skill",
            f"{BUCKET}: ./gone/SKILL.md does not exist"])

    def test_link_text_must_be_the_skill_name(self):
        self.write("README.md", "- **[wrong](./skills/engineering/a/SKILL.md)** — does a\n")
        self.write(BUCKET, "- **[wrong](./a/SKILL.md)** — does a\n")
        self.assertEqual(self.errors(), ["README.md: link text 'wrong' is not the skill 'a'",
                                         f"{BUCKET}: link text 'wrong' is not the skill 'a'"])

    def test_malformed_plugin_entry_fails(self):
        self.write(PLUGIN, '{"skills": ["./skills/engineering/a", "skills/deprecated/z"]}')
        self.assertEqual(self.errors(), [f"{PLUGIN}: bad entry 'skills/deprecated/z'"])

    def test_unshipped_skill_in_plugin_fails(self):
        self.write(PLUGIN, '{"skills": ["./skills/engineering/a", "./skills/deprecated/z"]}')
        self.assertEqual(self.errors(), [f"{PLUGIN}: ./skills/deprecated/z is not a shipped skill"])

    def test_unshipped_skill_in_readme_fails_by_path_or_name(self):
        good = (self.root / "README.md").read_text()
        for line in ["see skills/deprecated/z\n", "- **z** — my own\n", "- z — my own\n"]:
            with self.subTest(line):
                self.write("README.md", good + line)
                self.assertEqual(self.errors(), ["README.md: mentions unshipped skills/deprecated/z"])

    def test_shipped_skill_may_share_a_name_with_an_unshipped_one(self):
        self.write("skills/deprecated/a/SKILL.md", skill("a"))
        self.append("skills/deprecated/README.md", "- **[a](./a/SKILL.md)** — old a\n")
        self.assertEqual(self.errors(), [])

    def test_description_comes_from_the_skills_own_entry(self):
        self.append(BUCKET, "\nSee [a](./a/SKILL.md).\n")
        self.assertEqual(self.errors(), [])
        self.write(BUCKET, "- **[a](./a/SKILL.md)**\n\nSee [a](./a/SKILL.md) - pairs with b\n")
        self.assertEqual(self.errors(), [f"{BUCKET}: a has no one-line description"])

    def test_bucket_needs_readme_and_known_name(self):
        (self.root / "skills/deprecated/README.md").unlink()
        self.write("skills/stuff/x/SKILL.md", skill("x"))
        found = self.errors()
        self.assertEqual(found[0], "skills/deprecated/README.md: missing")
        self.assertIn("skills/stuff: not a known bucket", found[1])
        self.assertEqual(len(found), 2)


class SkillFolders(Repo):
    def test_skill_outside_a_bucket_fails(self):
        self.write("skills/foo/SKILL.md", skill("foo"))
        found = self.errors()
        self.assertEqual(len(found), 1)
        self.assertIn("skills/foo: not a known bucket", found[0])

    def test_folder_without_skill_md_fails(self):
        self.write("skills/engineering/c/notes.md", "x")
        self.assertEqual(self.errors(), ["skills/engineering/c: no SKILL.md"])

    def test_leftovers_git_ignores_are_skipped(self):
        (self.root / "skills/engineering/empty/sub").mkdir(parents=True)
        self.write("skills/engineering/a-workspace/notes.md", "x")
        self.write("skills/engineering/moved/.DS_Store", "x")
        self.assertEqual(self.errors(), [])

    def test_name_must_match_folder(self):
        self.write(A, skill("b"))
        self.assertEqual(self.errors(), [f"{A}: frontmatter name is not 'a'"])

    def test_description_must_have_text(self):
        for text in ["---\nname: a\n---\n", skill("a", ""), skill("a", '""'), skill("a", ">"), skill("a", "|-")]:
            with self.subTest(text):
                self.write(A, text)
                self.assertEqual(self.errors(), [f"{A}: frontmatter has no description"])
        self.write(A, skill("a", ">\n  does a"))
        self.assertEqual(self.errors(), [])

    def test_unquoted_colon_is_invalid_yaml(self):
        self.write(A, skill("a", "Prime a session: load it"))
        self.assertEqual(self.errors(), [f"{A}: frontmatter description needs quotes, it contains ': '"])
        for valid in ['"Prime a session: load it"', ">\n  Prime a session: load it"]:
            with self.subTest(valid):
                self.write(A, skill("a", valid))
                self.assertEqual(self.errors(), [])


class ShellScripts(Repo):
    def test_link_and_list_skip_nested_fixtures(self):
        for name in ["link-skills.sh", "list-skills.sh"]:
            (self.root / "scripts").mkdir(exist_ok=True)
            shutil.copy(SCRIPTS / name, self.root / "scripts")
        home = self.root.parent / "home"
        kept = home / ".claude/skills/x/mine.txt"
        kept.parent.mkdir(parents=True)
        kept.write_text("mine")
        env = {**os.environ, "HOME": str(home)}
        subprocess.run(["bash", self.root / "scripts/link-skills.sh"], check=True, capture_output=True, env=env)
        self.assertTrue(kept.is_file(), "a fixture named x replaced the user's own skill x")
        self.assertEqual((home / ".claude/skills/a").resolve(), self.root / "skills/engineering/a")
        self.assertEqual(sorted(p.name for p in (home / ".claude/skills").iterdir()), ["a", "x"])
        listed = subprocess.run(["bash", self.root / "scripts/list-skills.sh"], check=True, capture_output=True, text=True)
        self.assertEqual(listed.stdout.splitlines(), ["skills/deprecated/z/SKILL.md", A])


if __name__ == "__main__":
    unittest.main()
