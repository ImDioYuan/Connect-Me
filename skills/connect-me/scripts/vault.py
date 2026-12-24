#!/usr/bin/env python3
"""在新目录建空库，或仅检查明确指定的 Markdown 文件。只用 Python 标准库。"""
import argparse
import os
from datetime import date
from pathlib import Path
import re
import stat
import sys
import unicodedata
from urllib.parse import unquote

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
STYLES = {"brief": "给简短清单和一个下一步。", "ask": "一次问一个问题，等我回答。",
          "compare": "按同一标准列出取舍和依据，让我选。"}
# label, directories, template stems, example request
GROUPS = {
    "base": ("随手记和周回顾", ["随手记", "回顾", "归档", "模板"],
             {"inbox": "随手记", "week": "周回顾"},
             ["帮我把一句想法记到随手记里，先给我看草稿。", "只用我选的材料做周回顾，把没完成的事链接回原处。"]),
    "daily": ("日记", ["日记"], {"journal": "日记"},
              ["今天想留两句话。请先听我说，保留原话，不替我写反思。"]),
    "project": ("项目", ["项目"], {"project": "项目"},
                ["建一个项目。先问我怎样才算完成，再一起找出第一步。"]),
    "study": ("学习", ["学习"], {"course": "课程", "concept": "概念", "term": "学期"},
              ["我有一门新课，先帮我分清作业截止日期和还没核实的事。"]),
    "profile": ("个人档案（逐项确认）", ["档案/主题", "档案/来源", "档案/决定"],
                {"source": "来源", "topic": "主题", "decision": "决定"},
                ["练习时先等我说完。想请你下次也这样做，先给我看准备记下的那句话。"]),
}
CORE = ("AGENTS.md", "CLAUDE.md", "从这里开始.md", "当前状态.md")
KEYS = set("type date updated review_on status course term kind written iso_week week".split())


def private_name(part):
    name = unicodedata.normalize("NFKC", part).casefold().strip()
    return bool(re.match(r"^(?:\d+[\s._-]*)?(?:private|私密|私人|隐私)", name))


def check_name(part):
    normalized = unicodedata.normalize("NFKC", part).casefold()
    if (not normalized or normalized.strip().startswith(".") or
            normalized.endswith((" ", ".")) or private_name(part) or
            re.search(r'[\\/:*?"<>|\x00-\x1f]', normalized)):
        raise ValueError("路径含保留名称、隐藏项或不允许的字符，已停止。")


def plain(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise ValueError("路径含符号链接或重解析点，已停止。")
    return info


def root_path(value, new):
    if not value.strip() or value.startswith(('//', '\\\\')):
        raise ValueError("请明确指定笔记库路径。")
    path = Path(value)
    if path.parts and path.parts[0].startswith("~") and path.parts[0] != "~":
        raise ValueError("请提供本机路径，不使用其他账户的主目录缩写。")
    path = path.expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    if not path.name or path.anchor.startswith("\\\\"):
        raise ValueError("请选一个本机子目录。")
    skill_stat = SKILL.stat()
    skill_id = (skill_stat.st_dev, skill_stat.st_ino)
    cur = Path(path.anchor)
    for i, part in enumerate(path.parts[1:], 1):
        # macOS 的系统临时目录常用 /private/tmp。
        if not (i == 1 and (path.parts[:3] == ("/", "private", "tmp") or
                            path.parts[:4] == ("/", "private", "var", "folders"))):
            check_name(part)
        cur = cur / part
        try:
            info = plain(cur)
        except FileNotFoundError:
            if new and i == len(path.parts) - 1:
                return cur
            raise ValueError("请核实库的位置。新库的上一级目录应已存在。") from None
        if (info.st_dev, info.st_ino) == skill_id:
            raise ValueError("请将笔记库放在技能文件夹以外。")
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError("目标路径中已有同名文件，已停止。")
    if new:
        raise ValueError("目标已经存在，不会覆盖或合并。请选择一个全新文件夹。")
    return cur


def read_plain(path):
    before = plain(path)
    if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
        raise ValueError("只允许独立的普通文件。")
    with path.open(encoding="utf-8-sig") as stream:
        actual = os.fstat(stream.fileno())
        if not os.path.samestat(before, actual) or actual.st_nlink != 1:
            raise ValueError("文件在打开时发生了变化，已停止。")
        return stream.read()


def read_asset(name):
    plain(ASSETS)
    return read_plain(ASSETS / (name + ".md"))


def design(modules, style):
    labels, dirs, routes, prompts, templates = [], [], [], [], {}
    for key, (label, folders, stems, examples) in GROUPS.items():
        if key != "base" and key not in modules:
            continue
        labels.append(label)
        dirs.extend(folders)
        routes.append("- " + label + " → " + "、".join("`" + p + "`" for p in folders))
        prompts.extend("- " + msg for msg in examples)
        for stem, title in stems.items():
            templates["模板/" + title + ".md"] = read_asset(stem)
    rules = read_asset("rules").replace("@STYLE@", STYLES[style]).replace(
        "@ENABLED@", "、".join(labels)).replace("@ROUTES@", "\n".join(routes))
    files = {
        CORE[0]: rules,
        CORE[1]: "@AGENTS.md\n",
        CORE[2]: read_asset("home").replace("@PROMPTS@", "\n".join(prompts)),
        CORE[3]: read_asset("state").replace("@DATE@", date.today().isoformat()),
        **templates,
    }
    return dirs, files


def setup(args):
    root = root_path(args.vault, True)
    dirs, files = design(args.module, args.style)
    for item, body in files.items():
        if any(inspect_note(Path(item), body)):
            raise ValueError("模板未通过预检，未创建文件。")
    print("目标", root)
    print("交流", STYLES[args.style])
    for item in dirs:
        print("目录", item)
    for item in files:
        print("文件", item)
    if not args.apply:
        print("仅预览，未写入。")
        return
    root.mkdir(mode=0o700)
    for folder in dirs:
        (root / folder).mkdir(parents=True, exist_ok=False)
    for rel, body in files.items():
        with (root / rel).open("x", encoding="utf-8", newline="\n") as out:
            out.write(body)
    for rel, body in files.items():
        if read_plain(safe_file(root, rel)) != body:
            raise ValueError("回读与计划不符，请检查新库。")
    print("已新建并回读", len(files), "个文件。")
    return check(root, list(files))


def safe_file(root, rel):
    p = Path(rel)
    if p.anchor or not p.parts or p.suffix.lower() != ".md":
        raise ValueError("只接受库内 Markdown 相对路径。")
    if len(p.parts) == 1:
        if p.name not in CORE:
            raise ValueError("根目录只检查本技能的四个入口文件。")
    elif p.parts[0] not in {d.split("/")[0] for group in GROUPS.values() for d in group[1]}:
        raise ValueError("该路径不在本技能的新库目录内。")
    for part in p.parts:
        check_name(part)
    full = root
    for part in p.parts:
        full = full / part
        info = plain(full)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("只允许独立的普通文件。")
    return full


def inspect_note(p, body):
    if not body.strip():
        yield "文件为空"
        return
    if p.name == "CLAUDE.md" and len(p.parts) == 1:
        if body.strip() != "@AGENTS.md":
            yield "请核对入口指向"
        return
    template = p.parts[0] == "模板"
    if p.as_posix() != "AGENTS.md":
        head = re.match(r"\A---\n(.*?)\n---(?:\n|$)", body, flags=re.S)
        if not head or not re.search(r"^type:[ \t]*[a-z][a-z_]*[ \t]*$", head[1], re.M):
            yield "缺少有效的 type 属性或属性区"
        if head:
            seen = set()
            for line in head[1].splitlines():
                if not line.strip():
                    continue
                key = line.partition(":")[0]
                if key not in KEYS or key in seen or ":" not in line:
                    yield "有未知、重复或格式错误的属性，按入口核对"
                    break
                seen.add(key)
    if not template and re.search(r"\{\{[^{}\n]+\}\}|@(STYLE|ENABLED|ROUTES|PROMPTS|DATE)@", body):
        yield "仍有未替换的模板变量"
    if re.search(r"\[\[\s*(?:\||\]\])", body):
        yield "存在空的笔记链接"
    if re.search(r"\]\(\s*\)", body):
        yield "存在空的 Markdown 链接"
    targets = re.findall(r"\[\[([^\]\n|]+)|\]\(([^)\n]+)\)", body)
    for wiki, markdown in targets:
        target = unquote(wiki or markdown).strip(" <>").split("#")[0]
        if any(private_name(part) for part in re.split(r"[/\\]", target)):
            yield "疑似指向私密区的链接"
            break
    if re.search(r"(?im)^\s*(?:password|api[_ -]?key|token|密码|密钥)\s*[:=：]\s*\S+", body):
        yield "疑似凭据，请本人核实并处理"


def check(root, files):
    failures = 0
    paths = [(rel, safe_file(root, rel)) for rel in files]
    for idx, (rel, full) in enumerate(paths, 1):
        body = read_plain(full)
        for msg in inspect_note(Path(rel), body):
            print("第", idx, "个文件", msg)
            failures += 1
    print("已检查", len(files), "个指定文件，发现", failures, "项问题。未遍历库。")
    return int(bool(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="action", required=True)
    make = commands.add_parser("setup", allow_abbrev=False, help="预览新库，加 --apply 才写入")
    make.add_argument("vault")
    make.add_argument("--module", action="append", choices=list(GROUPS)[1:], default=[])
    make.add_argument("--style", choices=list(STYLES), default="brief")
    make.add_argument("--apply", action="store_true")
    verify = commands.add_parser("check", allow_abbrev=False, help="按明确提供的文件列表做基础检查")
    verify.add_argument("vault")
    verify.add_argument("files", nargs="+")
    args = parser.parse_args()
    if args.action == "setup":
        return setup(args)
    return check(root_path(args.vault, False), args.files)


if __name__ == "__main__":
    try:
        sys.exit(main() or 0)
    except (OSError, UnicodeError) as exc:
        print("读写失败，请核对位置、权限与编码。若已部分创建，请先检查，不要覆盖。", type(exc).__name__, file=sys.stderr)
        sys.exit(2)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
