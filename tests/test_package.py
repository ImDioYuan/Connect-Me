"""Build only in disposable trees containing synthetic inputs."""
from io import BytesIO
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from tools import package


SKILL_FILES = {
    "START.txt", "SKILL.md", "agents/openai.yaml", "scripts/vault.py",
    "references/start.md", "references/profile.md", "references/tools.md",
    "references/work.md", "assets/en.json", "assets/zh-CN.json",
}
EXTRAS = {"LICENSE", "docs/guide.md", "docs/guide.zh-CN.md", "docs/flow.svg", "docs/flow.zh-CN.svg"}
SVG = '<svg xmlns="http://www.w3.org/2000/svg">{}</svg>'


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.skill = self.root / "skills" / "connect-me"
        overrides = patch.multiple(package, ROOT=self.root, SKILL=self.skill)
        overrides.start()
        self.addCleanup(overrides.stop)
        for name in SKILL_FILES | EXTRAS:
            path = (self.skill if name in SKILL_FILES else self.root) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            text = {".json": "{}", ".svg": SVG.format("<path/>")}.get(path.suffix, name)
            path.write_bytes(text.encode() + b"\n")

    def test_exact_contents_and_reproducibility(self):
        first = package.build()
        for name in ("README.md", "docs/cover.svg", "docs/preview.html", "tests/example.py"):
            path = self.root / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(b"excluded")
        start = self.skill / "START.txt"
        start.write_bytes(b"START.txt\r\n")
        os.utime(start, (100, 100))
        self.assertEqual(first, package.build())
        with zipfile.ZipFile(BytesIO(first)) as archive:
            self.assertEqual(archive.namelist(), sorted("connect-me/" + n for n in SKILL_FILES | EXTRAS))
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.comment, b"")
            for entry in archive.infolist():
                self.assertEqual(entry.date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual(entry.extra + entry.comment, b"")
                self.assertEqual(entry.external_attr, 0o100644 << 16)
                self.assertEqual(entry.compress_type, zipfile.ZIP_STORED)

    def test_unexpected_skill_entries_stop_the_build(self):
        (self.skill / "scripts" / "__pycache__").mkdir()
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            package.build()

    def test_private_content(self):
        for path, text in (
            (self.root / "docs/guide.md", "reader" + "@" + "example.invalid"),
            (self.skill / "assets/en.json", r'{"name":"reader\u0040example.invalid"}'),
            (self.root / "docs/flow.svg", SVG.format("<text>reader&#64;example.invalid</text>")),
        ):
            with self.subTest(path=path):
                original = path.read_bytes()
                path.write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Potential private data"):
                    package.build()
                path.write_bytes(original)

    def test_linked_file(self):
        os.link(self.skill / "SKILL.md", self.root / "second-name")
        with self.assertRaisesRegex(ValueError, "no links"):
            package.build()

    def test_symlinked_docs_directory(self):
        docs = self.root / "docs"
        docs.rename(self.root / "other")
        try:
            docs.symlink_to(self.root / "other", target_is_directory=True)
        except (NotImplementedError, OSError) as error:
            self.skipTest(str(error))
        with self.assertRaises(ValueError):
            package.build()

    def test_diagrams_are_static(self):
        for element in ('<script/>', '<g onload="run()"/>', '<a href="other.svg"/>',
                        '<image href="https://example.invalid/pic"/>', '<style/>',
                        '<path fill="u&#114;l(other.svg)"/>', '<?xml-stylesheet href="file"?>'):
            with self.subTest(element=element):
                (self.root / "docs/flow.zh-CN.svg").write_text(SVG.format(element), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "SVG"):
                    package.build()
