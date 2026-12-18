"""The README is the specification: every example in it must parse as documented.

Run: python3 -m unittest discover tests
"""
import datetime as dt
import re
import unittest
from pathlib import Path

from workdown.parser import parse

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
DAY = dt.date(2026, 12, 22)
NOT_LINES = {"5k`, `400m", "24:10`, `1:02:30", "10'`, `30\"", "10cal",
             "superset:", "3 rounds:", "emom 12:", "amrap 20:", "for time:"}


def lines(text):
    return [ln for s in parse(text, DAY) for ln in s.lines]


class Readme(unittest.TestCase):
    def test_table_rows(self):
        flags = README.split("## What a parser accepts")[1].split("## Examples")[0]
        flagged = set(re.findall(r"^\| `(.+?)` \|", flags, re.M))
        for row in re.findall(r"^\| `(.+?)` \|", README, re.M):
            if row in NOT_LINES:
                continue
            with self.subTest(row=row):
                got = any(ln.kind == "flag" for ln in lines(row))
                self.assertEqual(got, row in flagged)

    def test_suggested_fixes(self):
        flags = README.split("## What a parser accepts")[1].split("## Examples")[0]
        for row, fix in re.findall(r"^\| `(.+?)` \| .+? \| `(.+?)` \|$", flags, re.M):
            with self.subTest(row=row):
                self.assertEqual(lines(row)[0].suggestion, fix)

    def test_code_blocks(self):
        for block in re.findall(r"```\n(.*?)```", README, re.S):
            if block.startswith("python3"):
                continue
            with self.subTest(block=block[:30]):
                self.assertFalse([ln.text for ln in lines(block) if ln.kind == "flag"])

    def test_examples_folder(self):
        for f in sorted((ROOT / "examples").glob("*.wd")):
            with self.subTest(file=f.name):
                text = f.read_text(encoding="utf-8")
                self.assertFalse([ln.text for ln in lines(text) if ln.kind == "flag"])


if __name__ == "__main__":
    unittest.main()
