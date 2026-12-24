"""Exercise the public commands using only isolated, synthetic vaults."""
import copy
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote


SKILL = Path(__file__).resolve().parents[1] / "skills" / "connect-me"
SCRIPT = SKILL / "scripts" / "vault.py"
MODULES = {
    "inbox": ("Inbox", "Inbox"), "journal": ("Journal", "Journal"),
    "project": ("Projects", "Project"), "study": ("Study", "Course", "Concept", "Term"),
    "review": ("Reviews", "Weekly review"), "archive": ("Archive",),
    "profile": ("Profile", "Topic"), "interviews": ("Interviews", "Interview"),
    "import": ("Sources", "Source"), "thinking": ("Thinking", "Observation"),
    "decisions": ("Decisions", "Decision"), "voice": ("Voice", "Writing voice"),
    "custom": ("Practice", "Practice"), "continuity": (None, "Handoff"),
    "collaboration": (None, "Preferences"), "privacy": (None, "Scope"),
}
CORE = {"AGENTS.md", "CLAUDE.md", "Start here.md"}


def flags(modules):
    return [arg for key in modules for arg in ("--module", key)]


class VaultTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name).resolve()
        self.root = self.work / "New notes 测试"

    def cli(self, *args, code=0, script=SCRIPT, data=None):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(script), *map(str, args)],
            cwd=self.work, capture_output=True, encoding="utf-8", timeout=15, input=data,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, code, output)
        self.assertNotIn("Traceback", output)
        return output

    def preview(self, *args, **kwargs):
        output = self.cli("setup", *args, **kwargs)
        digest = re.search(r"^Review ID ([0-9a-f]{64})$", output, re.M)
        self.assertIsNotNone(digest, output)
        self.assertFalse(Path(args[0]).exists())
        return digest[1], output

    def create(self, *args, **kwargs):
        digest, output = self.preview(*args, **kwargs)
        self.cli("setup", *args, "--apply", digest, **kwargs)
        root = Path(args[0])
        expected = {line[5:] for line in output.splitlines() if line.startswith("File ")}
        files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
        self.assertEqual(files, expected)
        self.assertEqual((root / "CLAUDE.md").read_bytes(), b"@AGENTS.md\n")
        for file in files:
            body = (root / file).read_bytes().decode("utf-8")
            self.assertIn("--- " + file + " ---\n" + body, output)
            self.assertNotRegex(body, r"@[A-Z]+@")
            if "/" not in file:
                self.assertNotIn("{{", body)
                for target in re.findall(r"\]\(([^)]+)\)", body):
                    self.assertIn(unquote(target), files)
        return files

    def test_minimal_vault_and_each_module_alone(self):
        for key in [None, *MODULES]:
            with self.subTest(module=key):
                root = self.work / ("only " + (key or "basic"))
                expected = set(CORE)
                folders = set()
                if key:
                    folder, *titles = MODULES[key]
                    if folder:
                        folders.add(folder)
                        if titles:
                            folders.add("Templates")
                    for title in titles:
                        expected.add(("Templates/" if folder else "") + title + ".md")
                actual = self.create(root, *flags([key] if key else []))
                self.assertEqual(actual, expected)
                self.assertEqual({p.name for p in root.iterdir() if p.is_dir()}, folders)
                rules = (root / "AGENTS.md").read_text(encoding="utf-8")
                self.assertIn("Never scan the vault", rules)
                self.assertIn("Wait for individual approval", rules)

    def test_full_english_and_chinese_vaults(self):
        for lang in ("en", "zh-CN"):
            root = self.work / lang
            files = self.create(root, "--lang", lang, *flags(MODULES))
            self.assertEqual(len(files), 20)
            self.cli("check", root, *sorted(files))
            rules = (root / "AGENTS.md").read_text(encoding="utf-8")
            if lang == "en":
                self.assertTrue({"Preferences.md", "Handoff.md", "Scope.md"} <= files)
                self.assertIn("Templates/Decision.md", rules)
            else:
                self.assertTrue({"从这里开始.md", "当前状态.md", "协作偏好.md", "授权范围.md",
                                 "模板/课程.md", "模板/访谈.md", "模板/决定.md", "模板/来源.md"} <= files)
                self.assertIn("禁止全库搜索", rules)
                self.assertIn("完成标准", (root / "模板/项目.md").read_text(encoding="utf-8"))
                self.assertNotIn("Working agreement", rules)
                self.assertFalse(CORE.intersection(files) - {"AGENTS.md", "CLAUDE.md"})

    def test_styles_and_duplicate_modules(self):
        policies = set()
        for style in ("brief", "ask", "compare"):
            root = self.work / style
            self.create(root, "--module", "journal", "--module", "journal", "--style", style)
            policies.add((root / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertEqual(len(policies), 3)

    def test_requires_unchanged_reviewed_plan(self):
        args = ["--module", "project"]
        digest, _ = self.preview(self.root, *args)
        for change in (["--lang", "zh-CN"], ["--style", "ask"], ["--module", "journal"]):
            self.cli("setup", self.root, *args, *change, "--apply", digest, code=2)
        self.cli("setup", self.work / "Different", *args, "--apply", digest, code=2)
        self.cli("setup", self.root, *args, "--apply", code=2)
        self.cli("setup", self.root, *args, "--apply", digest[:-1], code=2)
        self.assertEqual(list(self.work.iterdir()), [])

    def test_existing_targets_unchanged(self):
        digest, _ = self.preview(self.root)
        self.root.mkdir()
        self.cli("setup", self.root, "--apply", digest, code=2)
        self.assertEqual(list(self.root.iterdir()), [])
        original = self.root / "AGENTS.md"
        original.write_bytes(b"original")
        self.cli("setup", self.root, code=2)
        self.cli("setup", self.root, "--apply", digest, code=2)
        self.cli("setup", original, "--apply", digest, code=2)
        self.assertEqual(list(self.root.iterdir()), [original])
        self.assertEqual(original.read_bytes(), b"original")

    def test_invalid_targets_and_flags_never_create_files(self):
        for target in ("", "   ", ".hidden", "私密", "99-PRIVATE", "１－Ｐｒｉｖａｔｅ",
                       "missing/new", "../escape", "bad.", "bad:name", "CON", "Lpt1.md",
                       "invisible\u200b", "a\nb", "//remote/notes", "bad\\path"):
            with self.subTest(target=target):
                self.cli("setup", target, code=2)
        for options in (["--app"], ["--module", "bad"], ["--style", "bad"], ["--lang", "xx"]):
            self.cli("setup", self.root, *options, code=2)
        self.assertEqual(list(self.work.iterdir()), [])

    def test_check_reads_only_listed_files_and_rejects_escape(self):
        self.create(self.root, "--lang", "zh-CN", "--module", "inbox", "--module", "continuity")
        other = self.root / "随手记" / "不读取.md"
        other.write_bytes(b"\xff")
        self.cli("check", self.root, "当前状态.md")
        for name in (str(self.root / "当前状态.md"), "随手记/../当前状态.md", "随手记/./不读取.md",
                     "随手记/.隐藏.md", "其他/内容.md", "其他.md", "随手记/私密/材料.md",
                     "随手记/12-PRIVATE/材料.md", "随手记/内容.txt", "随手记/不存在.md"):
            with self.subTest(name=name):
                self.cli("check", self.root, name, code=2)
        self.cli("check", self.root, "随手记/不读取.md", code=2)

    def test_check_issues_do_not_echo_file_contents_or_names(self):
        self.create(self.root, "--module", "inbox")
        path = self.root / "Inbox" / "sample-name.md"
        for defect in ("缺属性", "", "---\ntype: inbox\ntype: inbox\n---\n",
                       "---\ntype: inbox\nunknown: text\n---\n"):
            path.write_text(defect, encoding="utf-8")
            self.cli("check", self.root, "Inbox/sample-name.md", code=1)
        for defect in ("{{title}}", "[[|空]]", "[空]()", "[[私密/材料]]",
                       "[查看](../12-PRIVATE/材料.md)", "[查看](../%E7%A7%81%E5%AF%86/item.md)",
                       "密码" + "：" + "示例占位"):
            with self.subTest(defect=defect):
                body = "---\ntype: inbox\n---\n" + defect + "\nexample-content"
                path.write_text(body, encoding="utf-8")
                output = self.cli("check", self.root, "Inbox/sample-name.md", code=1)
                self.assertNotIn(path.name, output)
                self.assertNotIn("example-content", output)
                self.assertNotIn(defect, output)
                self.assertEqual(path.read_text(encoding="utf-8"), body)

    def test_symbolic_and_hard_links_rejected(self):
        self.create(self.root, "--module", "inbox")
        alias = self.work / "alias"
        try:
            alias.symlink_to(self.root, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symbolic links unavailable")
        self.cli("setup", alias / "new", code=2)
        self.cli("check", alias, "Start here.md", code=2)
        self.assertFalse((self.root / "new").exists())
        folder = self.root / "Inbox"
        (folder / "alias").symlink_to(self.root, target_is_directory=True)
        (folder / "link.md").symlink_to(self.root / "Start here.md")
        os.link(self.root / "Start here.md", folder / "hard.md")
        for name in ("Inbox/alias/Start here.md", "Inbox/link.md", "Inbox/hard.md"):
            self.cli("check", self.root, name, code=2)

    def test_skill_location_and_linked_assets_rejected(self):
        skill = self.work / "connect-me"
        shutil.copytree(SKILL, skill)
        script = skill / "scripts" / "vault.py"
        self.cli("setup", skill / "new", code=2, script=script)
        self.assertFalse((skill / "new").exists())
        template = skill / "assets" / "en.json"
        original = template.rename(self.work / "original.json")
        os.link(original, template)
        self.cli("setup", self.root, code=2, script=script)
        self.assertFalse(self.root.exists())

    def test_changed_assets_invalidate_review_and_missing_fields_fail_closed(self):
        skill = self.work / "connect-me"
        shutil.copytree(SKILL, skill)
        script = skill / "scripts" / "vault.py"
        digest, _ = self.preview(self.root, script=script)
        path = skill / "assets/en.json"
        pack = json.loads(path.read_text(encoding="utf-8"))
        pack["intro"] = "A different first line."
        path.write_text(json.dumps(pack), encoding="utf-8")
        self.cli("setup", self.root, "--apply", digest, script=script, code=2)
        del pack["styles"]
        path.write_text(json.dumps(pack), encoding="utf-8")
        self.cli("setup", self.root, script=script, code=2)
        self.assertFalse(self.root.exists())

    def test_symlinked_asset_directory_rejected(self):
        skill = self.work / "connect-me"
        shutil.copytree(SKILL, skill)
        script = skill / "scripts" / "vault.py"
        folder = skill / "assets"
        original = folder.rename(self.work / "original")
        try:
            folder.symlink_to(original, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symbolic links unavailable")
        self.cli("setup", self.root, code=2, script=script)
        self.assertFalse(self.root.exists())

    def test_multiple_custom_topics_and_nested_folders(self):
        plan = json.loads(self.cli("recipe", "--module", "custom", "--module", "review"))
        self.assertFalse(list(self.work.iterdir()))
        plan["modules"]["garden"] = {
            "name": "Garden", "folders": ["Garden/Seeds", "Garden/Harvest"],
            "prompt": "Which seeds sprouted this week?",
            "steps": ["Pick a bed.", "Record the result."],
            "templates": [{"title": "Seed log", "type": "seeds",
                           "sections": ["Conditions", ["Counts", "Planted", "Sprouted"]]}],
        }
        plan["modules"]["running"] = {
            "name": "Running", "folders": ["Sport/Running"],
            "prompt": "Help me plan a run.", "steps": ["Choose a route.", "Check the weather."],
            "templates": [{"title": "Route", "type": "route", "sections": ["Length", "Terrain"]}],
        }
        recipe = self.work / "plan.json"
        recipe.write_text(json.dumps(plan), encoding="utf-8")
        args = (self.root, "--recipe", recipe)
        digest, _ = self.preview(*args)
        plan["modules"]["running"]["steps"][0] = "Choose a flat route."
        recipe.write_text(json.dumps(plan), encoding="utf-8")
        self.cli("setup", *args, "--apply", digest, code=2)
        files = self.create(*args)
        self.assertTrue({"Templates/Seed log.md", "Templates/Route.md", "Templates/Weekly review.md"} <= files)
        self.assertTrue((self.root / "Garden/Harvest").is_dir())
        self.assertIn("Choose a flat route.", (self.root / "Start here.md").read_text(encoding="utf-8"))
        self.assertIn("| Planted | Sprouted |", (self.root / "Templates/Seed log.md").read_text(encoding="utf-8"))
        (self.root / "Garden/Seeds/Example.md").write_text("---\ntype: seeds\n---\n", encoding="utf-8")
        self.cli("check", self.root, "Garden/Seeds/Example.md", code=2)
        self.cli("check", self.root, "Garden/Seeds/Example.md", "--recipe", recipe)
        (self.root / "Garden/Other.md").write_text("---\ntype: seeds\n---\n", encoding="utf-8")
        self.cli("check", self.root, "Garden/Other.md", "--recipe", recipe, code=2)

    def test_complete_localized_recipe_from_standard_input(self):
        guide = (SKILL / "references/tools.md").read_text(encoding="utf-8")
        samples = re.findall(r"```json\n(.*?)\n```", guide, re.S)
        garden, data = samples
        example = json.loads(self.cli("recipe", "--module", "custom", "--module", "review"))
        example["modules"].pop("custom")
        example["modules"].update(json.loads(garden))
        self.preview(self.work / "Garden", "--recipe", "-", data=json.dumps(example))
        files = self.create(self.root, "--recipe", "-", data=data)
        self.assertEqual(files, {"はじめに.md", "進捗.md", "ひな形/観察.md", "AGENTS.md", "CLAUDE.md"})
        self.assertTrue((self.root / "庭/観察").is_dir())
        rules = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("原文と属性を保ち", rules)
        self.assertIn("Never scan the vault", rules)
        self.cli("check", self.root, *sorted(files), "--recipe", "-", data=data)

    def test_untrusted_recipes_and_collisions(self):
        base = json.loads(self.cli("recipe", "--module", "custom", "--module", "continuity"))
        for value in ("../escape", "Items/..", "Items//Other", "/absolute", "A\\B",
                      "A/．hidden", "99-PRIVATE", "私密", "Templates", "templates",
                      "NUL", "A\u202eB", "a\nb", "Bad%2Fname", "a:bc", "a.", "a "):
            with self.subTest(folder=value):
                bad = copy.deepcopy(base)
                bad["modules"]["custom"]["folders"] = [value]
                self.cli("setup", self.root, "--recipe", "-", data=json.dumps(bad), code=2)
        for key, value in (("safety", []), ("home", "aGeNtS"), ("style", "[unsafe](path)"),
                           ("extra", "unknown"), ("intro", "密码" + "：" + "示例占位"),
                           ("templates", "Practice"), ("language", "bad/lang")):
            bad = dict(base)
            bad[key] = value
            self.cli("setup", self.root, "--recipe", "-", data=json.dumps(bad), code=2)
        for payload in ("not-json", '{"a":1,"a":2}', "[]" * 140000, "[]", "null"):
            self.cli("setup", self.root, "--recipe", "-", data=payload, code=2)
        self.cli("setup", self.root, "--recipe", "-", "--lang", "en", data=json.dumps(base), code=2)
        self.assertFalse(list(self.work.iterdir()))

    def test_recipe_paths_are_explicit_and_not_links(self):
        original = self.work / "valid.json"
        original.write_text(self.cli("recipe"), encoding="utf-8")
        hidden = self.work / ".hidden.json"
        hidden.write_bytes(original.read_bytes())
        self.cli("setup", self.root, "--recipe", hidden, code=2)
        alias = self.work / "other.json"
        os.link(original, alias)
        self.cli("setup", self.root, "--recipe", alias, code=2)
        self.assertFalse(self.root.exists())


if __name__ == "__main__":
    unittest.main()
