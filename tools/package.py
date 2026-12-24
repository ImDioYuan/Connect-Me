#!/usr/bin/env python3
"""Build dist/Connect-Me.zip from reviewed text paths only. Requires Python 3.9+."""

import hashlib
from io import BytesIO
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import unicodedata
import zipfile

ROOT = Path(__file__).absolute().parents[1]
SKILL = ROOT / "skills" / "connect-me"
FILES = {
    "START.txt", "SKILL.md", "agents/openai.yaml", "scripts/vault.py",
    "references/start.md", "references/profile.md", "references/tools.md",
    "references/work.md", "assets/concept.md", "assets/course.md",
    "assets/decision.md", "assets/home.md", "assets/inbox.md",
    "assets/journal.md", "assets/project.md", "assets/rules.md",
    "assets/source.md", "assets/state.md", "assets/term.md",
    "assets/topic.md", "assets/week.md",
}
# These checks catch common mistakes. Review all changes before publishing.
PRIVATE = re.compile(
    r"[\w.+-]{1,64}@[\w.-]{1,255}\.[a-z]{2,}|file://|/(?:users|home|root|volumes|mnt)/"
    r"|\b[a-z]:[\\/]|~/(?!\.(?:agents|claude)/skills(?:/|\b))"
    r"|://[^/\s]+@|-----BEGIN [\w ]*PRIVATE KEY-----"
    r"|(?:gh[pousr]_|github_pat_|sk-|xox[baprs]-|AKIA|ASIA)[\w-]{14,}"
    r"|(?:password|passwd|api[_ -]?key|token|secret|密码|密钥)['\" \t]*[:=：]\s*\S"
    r"|\bbearer\s+[\w.-]{8,}|(?<!\d)\d{10,}(?!\d)",
    re.IGNORECASE,
)


def check_path(path, directory=False):
    info = path.lstat()
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("Reparse points are not allowed.")
    if directory:
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError("Expected an ordinary directory.")
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("Expected a regular file with no links.")
    return info


def source(path):
    before = check_path(path)
    if not 0 < before.st_size <= 256 * 1024:
        raise ValueError("Missing or oversized source text.")
    with path.open("rb") as stream:
        if not os.path.samestat(before, os.fstat(stream.fileno())):
            raise ValueError("Input changed while opening.")
        data = stream.read(before.st_size + 1)
    if len(data) != before.st_size:
        raise ValueError("Input changed while reading.")
    text = data.decode("utf-8").replace("\r\n", "\n")
    if not text.strip() or any(c not in "\n\t" and unicodedata.category(c) in {"Cc", "Cf"}
                               for c in text):
        raise ValueError("Invalid text in " + path.name)
    if PRIVATE.search(unicodedata.normalize("NFKC", text)):
        raise ValueError("Potential private data in " + path.name)
    return text.encode("utf-8")


def build():
    for folder in (ROOT, SKILL.parent, SKILL):
        check_path(folder, directory=True)
    # Check directory names before entering them. Never recurse into unknown paths.
    groups = {}
    for name in FILES:
        folder, _, filename = name.rpartition("/")
        groups.setdefault(folder, set()).add(filename)
    groups[""].update(set(groups) - {""})
    for folder in sorted(groups):
        path = SKILL / folder
        check_path(path, directory=True)
        if {item.name for item in path.iterdir()} != groups[folder]:
            raise ValueError("Unexpected or missing entry under skills/connect-me/.")

    files = {name: SKILL / name for name in FILES}
    files["LICENSE"] = ROOT / "LICENSE"
    output = BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for name, path in sorted(files.items()):
            # Store bytes without compression for identical output across zlib versions.
            entry = zipfile.ZipInfo("connect-me/" + name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, source(path))
    return output.getvalue()


def main():
    data = build()
    dist = ROOT / "dist"
    try:
        dist.mkdir()
    except FileExistsError:
        pass
    check_path(dist, directory=True)
    target = dist / "Connect-Me.zip"
    try:
        check_path(target)
    except FileNotFoundError:
        pass
    with tempfile.TemporaryDirectory(dir=dist) as scratch:
        staged = Path(scratch) / target.name
        staged.write_bytes(data)
        os.replace(staged, target)
    print("dist/Connect-Me.zip", "SHA-256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    try:
        main()
    except (OSError, UnicodeError) as error:
        sys.exit("Build stopped. Check file types, permissions and UTF-8 (" +
                 type(error).__name__ + ").")
    except ValueError as error:
        sys.exit("Build stopped. " + str(error))
