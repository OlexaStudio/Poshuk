"""Stops a commit that would publish a real family name. Looks for the whole words of surnames.txt (one per line, in the
private control folder named by .poshuk-local.json) in the added lines and names of the staged files.

    git config core.hooksPath tools/hooks     # once per clone"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find(surnames, diff):
    """Surnames found in the added lines of a diff (and in the names of the files), as (file, surname)."""
    if not surnames:
        return []
    words = re.compile(r"(?<!\w)(" + "|".join(map(re.escape, surnames)) + r")(?!\w)", re.I)
    file, out = "", []
    for line in diff.splitlines():
        if line.startswith("+++ "):
            file = line[4:].removeprefix("b/")
            out += [(file, m) for m in words.findall(file)]
        elif line.startswith("+"):
            out += [(file, m) for m in words.findall(line[1:])]
    return sorted(set(out))


def main():
    local = ROOT / ".poshuk-local.json"
    surnames = Path(json.loads(local.read_text(encoding="utf-8"))["control"]) / "surnames.txt" if local.exists() else None
    if not surnames or not surnames.exists():
        print("check_private: skipped, no list of surnames on this computer")
        return 0
    listed = [x.strip() for x in surnames.read_text(encoding="utf-8").splitlines() if x.strip()]
    diff = subprocess.run(["git", "-c", "core.quotepath=off", "diff", "--cached", "--no-color", "-U0"], cwd=ROOT, capture_output=True,
                          encoding="utf-8", check=True).stdout
    found = find(listed, diff)
    for file, _ in found:
        print(f"check_private: a surname from the private list in {file}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
