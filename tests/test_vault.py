"""在隔离的临时目录测试公开命令，不使用真实笔记或用户配置。"""
from itertools import product
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "connect-me"
SCRIPT = SKILL / "scripts" / "vault.py"
MODULES = {
    "daily": ({"日记"}, {"日记"}),
    "project": ({"项目"}, {"项目"}),
    "study": ({"学习"}, {"课程", "概念", "学期"}),
    "profile": ({"档案", "档案/来源", "档案/主题", "档案/决定"}, {"来源", "主题", "决定"}),
}
CORE = {"AGENTS.md", "CLAUDE.md", "从这里开始.md", "当前状态.md"}


class VaultTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name).resolve()
        self.root = self.work / "测试 笔记"

    def cli(self, *args, code=0, script=SCRIPT):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(script), *map(str, args)],
            cwd=self.work, capture_output=True, encoding="utf-8", timeout=15,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, code, output)
        return output

    def test_preview_and_all_module_combinations(self):
        for flags in product((False, True), repeat=len(MODULES)):
            enabled = [key for key, flag in zip(MODULES, flags) if flag]
            with self.subTest(enabled=enabled):
                root = self.work / (" ".join(enabled) or "基础")
                args = ["setup", root]
                dirs = {"随手记", "回顾", "归档", "模板"}
                templates = {"随手记", "周回顾"}
                for key in enabled:
                    args += ["--module", key]
                    dirs.update(MODULES[key][0])
                    templates.update(MODULES[key][1])
                expected = CORE | {"模板/" + name + ".md" for name in templates}
                preview = self.cli(*args)
                self.assertFalse(root.exists())
                planned = {line[3:] for line in preview.splitlines() if line.startswith("文件 ")}
                self.assertEqual(planned, expected)
                self.cli(*args, "--apply")
                files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
                folders = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_dir()}
                self.assertEqual(files, expected)
                self.assertEqual(folders, dirs)
                self.assertEqual((root / "CLAUDE.md").read_text(encoding="utf-8"), "@AGENTS.md\n")
                for file in CORE:
                    body = (root / file).read_text(encoding="utf-8")
                    self.assertNotRegex(body, r"@[A-Z]+@|\{\{")
                    for target in re.findall(r"\]\(([^)]+)\)", body):
                        self.assertIn(target, files)
                self.cli("check", root, *sorted(files))

    def test_styles_and_duplicate_modules(self):
        policies = set()
        for style in ("brief", "ask", "compare"):
            root = self.work / style
            self.cli("setup", root, "--module", "daily", "--module", "daily",
                     "--style", style, "--apply")
            policies.add((root / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertEqual(len(policies), 3)

    def test_existing_targets_unchanged(self):
        self.root.mkdir()
        self.cli("setup", self.root, "--apply", code=2)
        self.assertEqual(list(self.root.iterdir()), [])
        original = self.root / "AGENTS.md"
        original.write_bytes(b"original")
        self.cli("setup", self.root, code=2)
        self.cli("setup", self.root, "--apply", code=2)
        self.cli("setup", original, "--apply", code=2)
        self.assertEqual(list(self.root.iterdir()), [original])
        self.assertEqual(original.read_bytes(), b"original")

    def test_invalid_targets_and_flags_never_create_files(self):
        for target in ("", "   ", ".hidden", "私密", "99-PRIVATE", "１－Ｐｒｉｖａｔｅ",
                       "missing/new", "../escape", "bad.", "bad:name"):
            with self.subTest(target=target):
                self.cli("setup", target, "--apply", code=2)
        for flags in (["--app"], ["--module", "bad", "--apply"], ["--style", "bad", "--apply"]):
            self.cli("setup", self.root, *flags, code=2)
        self.assertEqual(list(self.work.iterdir()), [])

    def test_check_reads_only_listed_files_and_rejects_escape(self):
        self.cli("setup", self.root, "--apply")
        other = self.root / "随手记" / "不读取.md"
        other.write_bytes(b"\xff")
        self.cli("check", self.root, "当前状态.md")
        for name in (str(self.root / "当前状态.md"), "随手记/../当前状态.md",
                     "随手记/.隐藏.md", "其他/内容.md", "其他.md", "随手记/私密/材料.md",
                     "随手记/12-PRIVATE/材料.md", "随手记/内容.txt", "随手记/不存在.md"):
            with self.subTest(name=name):
                self.cli("check", self.root, name, code=2)
        self.cli("check", self.root, "随手记/不读取.md", code=2)

    def test_check_issues_do_not_echo_file_contents_or_names(self):
        self.cli("setup", self.root, "--apply")
        path = self.root / "随手记" / "sample-name.md"
        for defect in ("缺属性", "", "---\ntype: inbox\ntype: inbox\n---\n",
                       "---\ntype: inbox\nunknown: text\n---\n"):
            path.write_text(defect, encoding="utf-8")
            self.cli("check", self.root, "随手记/sample-name.md", code=1)
        for defect in ("{{title}}", "[[|空]]", "[空]()", "[[私密/材料]]",
                       "[查看](../12-PRIVATE/材料.md)", "[查看](../%E7%A7%81%E5%AF%86/item.md)",
                       "密码" + "：" + "示例占位"):
            with self.subTest(defect=defect):
                body = "---\ntype: inbox\n---\n" + defect + "\nexample-content"
                path.write_text(body, encoding="utf-8")
                output = self.cli("check", self.root, "随手记/sample-name.md", code=1)
                self.assertNotIn(path.name, output)
                self.assertNotIn("example-content", output)
                self.assertNotIn(defect, output)
                self.assertEqual(path.read_text(encoding="utf-8"), body)

    def test_symbolic_and_hard_links_rejected(self):
        self.cli("setup", self.root, "--apply")
        alias = self.work / "alias"
        try:
            alias.symlink_to(self.root, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("当前系统不允许建立符号链接")
        self.cli("setup", alias / "new", "--apply", code=2)
        self.cli("check", alias, "当前状态.md", code=2)
        self.assertFalse((self.root / "new").exists())
        folder = self.root / "随手记"
        (folder / "alias").symlink_to(self.root, target_is_directory=True)
        (folder / "link.md").symlink_to(self.root / "当前状态.md")
        os.link(self.root / "当前状态.md", folder / "hard.md")
        for name in ("随手记/alias/当前状态.md", "随手记/link.md", "随手记/hard.md"):
            self.cli("check", self.root, name, code=2)

    def test_skill_location_and_linked_assets_rejected(self):
        copy = self.work / "connect-me"
        shutil.copytree(SKILL, copy)
        script = copy / "scripts" / "vault.py"
        self.cli("setup", copy / "new", "--apply", code=2, script=script)
        self.assertFalse((copy / "new").exists())
        template = copy / "assets" / "inbox.md"
        original = template.rename(self.work / "original.md")
        os.link(original, template)
        self.cli("setup", self.root, "--apply", code=2, script=script)
        self.assertFalse(self.root.exists())

    def test_symlinked_asset_directory_rejected(self):
        copy = self.work / "connect-me"
        shutil.copytree(SKILL, copy)
        script = copy / "scripts" / "vault.py"
        folder = copy / "assets"
        original = folder.rename(self.work / "original")
        try:
            folder.symlink_to(original, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("当前系统不允许建立符号链接")
        self.cli("setup", self.root, "--apply", code=2, script=script)
        self.assertFalse(self.root.exists())


if __name__ == "__main__":
    unittest.main()
