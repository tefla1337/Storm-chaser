"""The whole update procedure as one text: SCAN.md, then each of its parts in scan/. For the checks and tests that look a rule up:
which file a section sits in is not theirs to know, so links between the files read as links inside one."""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent


def files():
    return [HERE / "SCAN.md", *sorted((HERE / "scan").glob("*.md"))]


def scan_text():
    names = "|".join(re.escape(p.name) for p in files())
    return "\n".join(re.sub(rf"\]\((?:\.\./|scan/)?(?:{names})#", "](#", p.read_text(encoding="utf-8")) for p in files())
