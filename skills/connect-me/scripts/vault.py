#!/usr/bin/env python3
"""Preview and create a new Connect-Me vault, or check named Markdown files."""
import argparse
from contextlib import contextmanager
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata
from urllib.parse import quote, unquote

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
LANGUAGES = ("en", "zh-CN")
MAX_RECIPE = 256 * 1024
KEYS = set("type date updated review_on status course term kind written iso_week week".split())
FIELDS = {
    "concept": ['course: ""', "week:"],
    "course": ["status: active", 'term: ""'],
    "decision": ["status: open", "review_on:"],
    "project": ["status: active"],
    "semester": ['term: ""'],
    "source": ['kind: ""', 'written: ""'],
    "weekly": ['iso_week: ""'],
}
CREDENTIAL_PATTERN = re.compile(
    r"(?i)(?:password|passwd|api[_ -]?key|token|secret|密码|密钥)['\" \t]*[:=：]\s*\S"
    r"|-----BEGIN [\w ]*PRIVATE KEY-----|\bbearer\s+[\w.-]{8,}"
    r"|(?:gh[pousr]_|github_pat_|sk-|xox[baprs]-|AKIA|ASIA)[\w-]{14,}"
)


def require(condition, message="Invalid recipe. Review the fields in references/tools.md."):
    if not condition:
        raise ValueError(message)


def normalized(text):
    return unicodedata.normalize("NFKC", text).casefold()


def private_name(part):
    return bool(re.match(r"^(?:\d+[\s._-]*)?(?:private|私密|私人|隐私)", normalized(part).strip()))


def clean(text):
    require(isinstance(text, str) and text.strip() == text and 0 < len(text) <= 640)
    require(all(unicodedata.category(c) not in {"Cc", "Cf", "Cs", "Zl", "Zp"} for c in text))
    return normalized(text)


def check_name(part):
    name = clean(part)
    require(not name.startswith(".") and not name.endswith((" ", ".")) and
            not private_name(part) and not re.search(r'[\\/:*?"<>|`%#\[\]{}]', name) and
            not re.match(r"^(?:con|prn|aux|nul|com[0-9]|lpt[0-9]) *(?:\.|$)", name) and
            len(part.encode("utf-8")) <= 255,
            "Choose a visible, local, portable name outside private locations.")


def plain(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x402:
        raise ValueError("Links, hidden items and reparse points are not allowed.")
    return info


def local_path(value, purpose):
    """Validate every existing component before entering it. Never scan a parent."""
    require(value.strip() and not value.startswith(("//", "\\")), "Choose a local path.")
    path = Path(value)
    require(not path.drive or path.is_absolute(), "Use an absolute drive path.")
    require(path.parts and not path.parts[0].startswith("~"), "Use a full path instead of ~.")
    if not path.is_absolute():
        path = Path.cwd() / path
    require(path.name and not path.anchor.startswith("\\\\"), "Choose a local child path.")
    cur = Path(path.anchor)
    skill = SKILL.stat()
    for i, part in enumerate(path.parts[1:], 1):
        # macOS puts local temporary directories under these system paths.
        if not (i == 1 and (path.parts[:3] == ("/", "private", "tmp") or
                            path.parts[:4] == ("/", "private", "var", "folders"))):
            check_name(part)
        cur = cur / part
        last = i == len(path.parts) - 1
        try:
            info = plain(cur)
        except FileNotFoundError:
            if last and purpose == "new":
                return cur
            raise ValueError("Check the location. The parent must already exist.") from None
        require(not os.path.samestat(info, skill), "Use a location outside the skill.")
        if last and purpose == "recipe":
            require(cur.suffix == ".json", "Name a JSON recipe explicitly.")
        else:
            require(stat.S_ISDIR(info.st_mode), "Expected an ordinary directory.")
    require(purpose != "new", "Destination exists. Choose an unused directory.")
    return cur


@contextmanager
def parent_handle(path, expected=None):
    """On POSIX, pin each ancestor without following links during the open."""
    if os.name != "posix":
        parent = plain(path.parent)
        require(expected is None or os.path.samestat(parent, expected), "Directory changed.")
        yield path, None
        return
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(path.anchor, flags)
    try:
        for part in path.parts[1:-1]:
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        require(expected is None or os.path.samestat(os.fstat(fd), expected), "Directory changed.")
        yield path.name, fd
    finally:
        os.close(fd)


def regular(info):
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "Expected a standalone regular file.")


def read_plain(path, limit=None):
    before = plain(path)
    regular(before)
    with parent_handle(path) as (name, fd):
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
        source = os.open(name, flags, dir_fd=fd)
    with os.fdopen(source, "rb") as stream:
        actual = os.fstat(stream.fileno())
        regular(actual)
        require(os.path.samestat(before, actual), "File changed during open.")
        data = stream.read(limit + 1 if limit else -1)
    require(not limit or len(data) <= limit, "Recipe exceeds 256 KiB.")
    return data.decode("utf-8-sig").replace("\r\n", "\n")


def unique_pairs(pairs):
    result = dict(pairs)
    require(len(pairs) == len(result), "Duplicate JSON keys.")
    return result


def parse(data):
    try:
        return json.loads(data, object_pairs_hook=unique_pairs)
    except (json.JSONDecodeError, RecursionError):
        raise ValueError("Expected a complete UTF-8 JSON recipe.") from None


def pack(language):
    plain(ASSETS)
    data = parse(read_plain(ASSETS / (language + ".json"), MAX_RECIPE))
    fields(data, "language home templates agreement styles intro example usage limits properties safety modules")
    fields(data["styles"], "brief ask compare")
    require(data["language"] == language and isinstance(data["modules"], dict))
    return data


def read_recipe(value):
    if value == "-":
        data = sys.stdin.buffer.read(MAX_RECIPE + 1)
        require(len(data) <= MAX_RECIPE, "Recipe exceeds 256 KiB.")
        return parse(data.decode("utf-8-sig"))
    return parse(read_plain(local_path(value, "recipe"), MAX_RECIPE))


def recipe(args):
    if args.recipe is not None:
        require(not (args.lang or args.module or args.style), "Use a recipe or built-in options.")
        return read_recipe(args.recipe)
    plan = pack(args.lang or "en")
    plan["style"] = plan.pop("styles")[args.style or "brief"]
    selected = set(args.module)
    require(selected.issubset(plan["modules"]), "Unknown module. See references/tools.md.")
    plan["modules"] = {k: v for k, v in plan["modules"].items() if k in selected}
    return plan


def fields(obj, required, optional=""):
    keys = set(required.split())
    require(isinstance(obj, dict) and keys <= obj.keys() <= keys.union(optional.split()))


def items(value, minimum=1, maximum=40):
    require(isinstance(value, list) and minimum <= len(value) <= maximum)
    return value


def line(text):
    folded = clean(text)
    require(not re.search(r"[`<>\[\]{}|@\\]|://|www\.", folded) and not CREDENTIAL_PATTERN.search(folded),
            "Use short, plain labels and instructions. Exclude links, credentials and markup.")
    return text


def title(value):
    check_name(line(value))
    require(not normalized(value).endswith(".md"), "Enter titles without the .md suffix.")
    return value


def section(entry):
    if isinstance(entry, str):
        return "## " + line(entry)
    heading, *columns = [line(value) for value in items(entry, 2, 12)]
    return ("## " + heading + "\n\n| " + " | ".join(columns) + " |\n|" +
            "---|" * len(columns) + "\n|" + "  |" * len(columns))


def note(name, blocks, kind="reference", template=False, updated=False):
    props = ["type: " + kind]
    if template:
        props.append('date: "{{date:YYYY-MM-DD}}"')
        props.extend(FIELDS.get(kind, []))
    if updated:
        props.append("updated: " + date.today().isoformat())
    return "---\n" + "\n".join(props) + "\n---\n\n# " + name + "\n\n" + "\n\n".join(blocks) + "\n"


def link(name):
    return "[" + name + "](" + quote(name + ".md") + ")"


def design(plan):
    fields(plan, "language home templates agreement style intro example usage limits properties safety modules")
    language = line(plan["language"])
    require(re.fullmatch(r"[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*", language), "Use a language tag.")
    safety = [line(item) for item in items(plan["safety"], 5, 5)]
    standard = pack(language if language in LANGUAGES else "en")["safety"]
    if language in LANGUAGES:
        require(safety == standard, "Keep the built-in safeguards unchanged.")
    else:
        # A translation cannot silently remove the original permission boundaries.
        safety.extend(standard)
    home, templates = title(plan["home"]), title(plan["templates"])
    agreement = line(plan["agreement"])
    start = [line(plan[key]) for key in ("intro", "example", "limits")]
    start.append("[" + agreement + "](AGENTS.md)")
    rules = ["# " + agreement, line(plan["style"]), link(home)]
    rules.extend("- " + item for item in safety)
    rules.append(line(plan["properties"]))
    dirs, files, routes = [], {}, {}
    occupied = set()
    usage = line(plan["usage"])

    def reserve(path, folder=False):
        key = normalized(path)
        require(key not in occupied, "Names collide. Choose distinct names for files and folders.")
        occupied.add(key)
        if folder:
            dirs.append(path)

    def add_file(path, body):
        check_name(path.split("/")[-1])
        reserve(path)
        files[path] = body

    def add_folder(path):
        parts = path.split("/")
        require(len(parts) <= 8, "Use at most eight folder levels.")
        for index, part in enumerate(parts, 1):
            title(part)
            current = "/".join(parts[:index])
            if current in dirs and index < len(parts):
                continue
            reserve(current, True)

    add_file("AGENTS.md", "")
    add_file("CLAUDE.md", "@AGENTS.md\n")
    add_file(home + ".md", "")
    modules = plan["modules"]
    require(isinstance(modules, dict) and len(modules) <= 48)
    for key, module in modules.items():
        require(re.fullmatch(r"[a-z][a-z0-9_]{0,39}", key), "Use short lowercase module IDs.")
        fields(module, "name folders prompt steps templates", "page")
        heading = line(module["name"])
        require(normalized(heading) not in routes, "Use distinct module names.")
        destinations = []
        for folder in items(module["folders"], 0, 20):
            line(folder)
            require(normalized(folder.split("/")[0]) != normalized(templates),
                    "Keep the template folder separate from notes.")
            add_folder(folder)
            destinations.append("`" + folder + "`")
        if "page" in module:
            page = module["page"]
            fields(page, "title sections")
            name = title(page["title"])
            blocks = [section(s) for s in items(page["sections"])]
            add_file(name + ".md", note(name, blocks + [link(home)], updated=True))
            destinations.append(link(name))
        require(destinations, "A module needs a folder or a page.")
        for spec in items(module["templates"], 0, 20):
            if templates not in dirs:
                add_folder(templates)
                start.insert(4, usage)
            fields(spec, "title type sections")
            kind = line(spec["type"])
            require(re.fullmatch(r"[a-z][a-z_]{0,39}", kind), "Use a lowercase note type.")
            name = title(spec["title"])
            blocks = [section(s) for s in items(spec["sections"])]
            add_file(templates + "/" + name + ".md", note("{{title}}", blocks, kind, template=True))
            destinations.append("`" + templates + "/" + name + ".md`")
        routes[normalized(heading)] = "- " + heading + " → " + " · ".join(destinations)
        start.extend(["## " + heading, " · ".join(destinations), "> " + line(module["prompt"])])
        start.append("\n".join(str(i) + ". " + line(step) for i, step in enumerate(items(module["steps"]), 1)))
    if routes:
        rules.extend(["## " + home, "\n".join(routes.values())])
    files["AGENTS.md"] = "\n\n".join(rules) + "\n"
    files[home + ".md"] = note(home, start)
    require(len(dirs) + len(files) <= 256, "Reduce the number of planned items.")
    return dirs, files


def inspect_note(rel, body, template=False):
    if not body.strip():
        yield "Empty file"
        return
    if rel == "CLAUDE.md":
        if body != "@AGENTS.md\n":
            yield "Unexpected entry pointer"
        return
    if rel != "AGENTS.md":
        head = re.match(r"\A---\n(.*?)\n---(?:\n|$)", body, flags=re.S)
        if not head or not re.search(r"^type:[ \t]*[a-z][a-z_]*[ \t]*$", head[1], re.M):
            yield "Missing front matter or invalid type"
        if head:
            seen = set()
            for row in head[1].splitlines():
                if not row.strip():
                    continue
                key = row.partition(":")[0]
                if key not in KEYS or key in seen or ":" not in row:
                    yield "Unknown, repeated or malformed property"
                    break
                seen.add(key)
    content = body.replace("{{title}}", "").replace("{{date:YYYY-MM-DD}}", "") if template else body
    if re.search(r"\{\{[^{}\n]+\}\}|@(STYLE|ENABLED|ROUTES|PROMPTS|DATE)@", content):
        yield "Unexpected template variable"
    if re.search(r"\[\[\s*(?:\||\]\])|\]\(\s*\)", body):
        yield "Empty link"
    for wiki, markdown in re.findall(r"\[\[([^\]\n|]+)|\]\(([^)\n]+)\)", body):
        target = normalized(unquote(wiki or markdown)).strip(" <>").split("#")[0]
        if any(private_name(part) for part in re.split(r"[/\\]", target)):
            yield "Possible link to a private location"
            break
    if CREDENTIAL_PATTERN.search(normalized(body)):
        yield "Possible credential"


def safe_file(root, rel, pages, folders):
    parts = rel.split("/")
    require(rel.lower().endswith(".md") and
            (rel in pages or any(rel.startswith(folder + "/") for folder in folders)),
            "Name a Markdown file in an approved Connect-Me location.")
    full = root
    for part in parts:
        check_name(part)
        full = full / part
        info = plain(full)
    regular(info)
    return full


def check(root, names, plans, expected=None):
    pages, folders, templates = set(), set(), set()
    for plan in plans:
        _, files = design(plan)
        pages.update(name for name in files if "/" not in name)
        for module in plan["modules"].values():
            folders.update(module["folders"])
            if module["templates"]:
                templates.add(plan["templates"])
    paths = [(rel, safe_file(root, rel, pages, folders | templates)) for rel in names]
    issues = 0
    for index, (rel, path) in enumerate(paths, 1):
        body = read_plain(path)
        if expected is not None:
            require(body == expected[rel], "Read-back mismatch. Inspect the new vault.")
        for message in inspect_note(rel, body, rel.split("/")[0] in templates):
            print("File", index, "—", message)
            issues += 1
    print("Checked", len(paths), "named files.", issues, "issues. No vault scan.")
    return int(bool(issues))


def create(root, parent, dirs, files):
    # Create each item exclusively. Never merge, replace or clean up partial output.
    identities = {root.parent: parent}
    for path in [root] + [root / name for name in dirs]:
        with parent_handle(path, identities[path.parent]) as (name, fd):
            os.mkdir(name, mode=0o700, dir_fd=fd)
            identities[path] = plain(path)
    for rel, body in files.items():
        path = root / rel
        with parent_handle(path, identities[path.parent]) as (name, fd):
            flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0)
            dest = os.open(name, flags, 0o600, dir_fd=fd)
        with os.fdopen(dest, "wb") as out:
            regular(os.fstat(out.fileno()))
            out.write(body.encode("utf-8"))


def setup(args):
    root = local_path(args.vault, "new")
    parent = plain(root.parent)
    plan = recipe(args)
    dirs, files = design(plan)
    for rel, body in files.items():
        require(not any(inspect_note(rel, body, "/" in rel)), "Generated notes failed preflight.")
    review = [str(root), parent.st_dev, parent.st_ino, plan, dirs, files]
    digest = hashlib.sha256(json.dumps(review, ensure_ascii=False).encode("utf-8")).hexdigest()
    if args.apply is None:
        print("Destination", root)
        print("Language", plan["language"])
        print("Style", plan["style"])
        for key, module in plan["modules"].items():
            print("Module", key, "—", module["name"])
        for folder in dirs:
            print("Directory", folder)
        for rel in files:
            print("File", rel)
        for rel, body in files.items():
            print("\n---", rel, "---\n" + body)
        print("Preview only. No files written.")
        print("Review ID", digest)
        return 0
    require(args.apply == digest, "Review ID mismatch. Preview again and get fresh approval.")
    create(root, parent, dirs, files)
    print("Created", len(files), "files. Verifying contents.")
    return check(root, list(files), [plan], expected=files)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="action", required=True)
    make = commands.add_parser("setup", allow_abbrev=False, help="preview a new vault")
    make.add_argument("vault")
    make.add_argument("--apply", metavar="REVIEW_ID", help="create the reviewed vault after approval")
    export = commands.add_parser("recipe", allow_abbrev=False, help="print an editable blank recipe")
    export.set_defaults(recipe=None)
    for command in (make, export):
        command.add_argument("--lang", choices=LANGUAGES, help="built-in language (default en)")
        command.add_argument("--module", action="append", default=[], help="one module ID, repeat as needed")
        command.add_argument("--style", choices=("brief", "ask", "compare"))
    verify = commands.add_parser("check", allow_abbrev=False, help="check only named Markdown files")
    verify.add_argument("vault")
    verify.add_argument("files", nargs="+")
    for command in (make, verify):
        command.add_argument("--recipe", help="approved local JSON recipe, or - for standard input")
    args = parser.parse_args()
    if args.action == "setup":
        return setup(args)
    if args.action == "recipe":
        plan = recipe(args)
        design(plan)
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0
    if args.recipe is not None:
        plans = [read_recipe(args.recipe)]
    else:
        plans = []
        for language in LANGUAGES:
            plan = pack(language)
            plan["style"] = plan.pop("styles")["brief"]
            plans.append(plan)
    return check(local_path(args.vault, "check"), args.files, plans)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, UnicodeError) as exc:
        print("Check local paths, permissions and UTF-8. Inspect any partial output before retrying.",
              type(exc).__name__, file=sys.stderr)
        sys.exit(2)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
