#!/usr/bin/env python3
"""Download pinned, read-only pokeemerald-expansion AI source references."""

from __future__ import annotations

import argparse
import re
import subprocess
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "rh-hideout/pokeemerald-expansion"
REFS_DIR = ROOT / "refs" / "pokeemerald-expansion"
GIT_REMOTE = f"https://github.com/{REPOSITORY}.git"
FILES = (
    "src/battle_ai_main.c",
    "src/battle_ai_util.c",
    "src/battle_ai_switch.c",
    "include/constants/battle_ai.h",
    "include/battle_ai_main.h",
    "docs/tutorials/ai_flags.md",
)
LICENSING_NOTE = (
    "Reference files are local, read-only research material. Port behavior and "
    "ideas only; do not copy source lines or assets. No Nintendo-owned assets "
    "are included."
)
START_MARKER = "<!-- POKEEMERALD-EXPANSION-REFERENCE:START -->"
END_MARKER = "<!-- POKEEMERALD-EXPANSION-REFERENCE:END -->"


def fetch(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Pokemon-Unnamed-reference-fetcher/1.0"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def resolve_commit(requested: str | None) -> str:
    if requested:
        commit = requested
    else:
        try:
            result = subprocess.run(
                ["git", "ls-remote", GIT_REMOTE, "refs/heads/master"],
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.CalledProcessError as error:
            raise ValueError(f"Could not resolve master commit: {error}") from error
        commit = result.stdout.split(maxsplit=1)[0] if result.stdout.strip() else None
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-fA-F]{40}", commit):
        raise ValueError("Commit must be a 40-character hexadecimal SHA")
    return commit.lower()


def render_section(commit: str, sizes: dict[str, int]) -> str:
    rows = "\n".join(f"| `{path}` | {sizes[path]} |" for path in FILES)
    references = "\n".join(
        f"- [`{path}`](https://github.com/{REPOSITORY}/blob/{commit}/{path})"
        for path in FILES
    )
    return (
        f"{START_MARKER}\n"
        f"## Pinned AI reference snapshot\n\n"
        f"- Repository: [`{REPOSITORY}`](https://github.com/{REPOSITORY})\n"
        f"- Commit: [`{commit}`](https://github.com/{REPOSITORY}/commit/{commit})\n"
        f"- Licensing: {LICENSING_NOTE}\n\n"
        f"| File | Size (bytes) |\n| --- | ---: |\n{rows}\n\n"
        f"{references}\n"
        f"{END_MARKER}"
    )


def replace_section(path: Path, section: str) -> None:
    content = path.read_text(encoding="utf-8")
    start = content.find(START_MARKER)
    end = content.find(END_MARKER)
    if start >= 0 and end >= start:
        end += len(END_MARKER)
        content = content[:start] + section + content[end:]
    else:
        content = content.rstrip() + "\n\n" + section + "\n"
    path.write_text(content, encoding="utf-8")


def pin_source_links(content: str, commit: str) -> str:
    return re.sub(
        r"(github\.com/rh-hideout/pokeemerald-expansion/blob/)(?:master|[0-9a-fA-F]{40})(?=/)",
        rf"\g<1>{commit}",
        content,
    )


def update_docs(commit: str, sizes: dict[str, int]) -> None:
    decisions = ROOT / "docs" / "DECISIONS.md"
    content = decisions.read_text(encoding="utf-8")
    content = re.sub(
        r"(- \[`rh-hideout/pokeemerald-expansion`\]\(https://github\.com/rh-hideout/pokeemerald-expansion\): \*\*)(?:TBD|[0-9a-fA-F]{40})(\*\*)",
        rf"\g<1>{commit}\g<2>",
        content,
    )
    content = pin_source_links(content, commit)
    decisions.write_text(content, encoding="utf-8")
    section = render_section(commit, sizes)
    replace_section(decisions, section)
    source_map = ROOT / "docs" / "AI_SOURCE_MAP.md"
    source_map.write_text(
        pin_source_links(source_map.read_text(encoding="utf-8"), commit),
        encoding="utf-8",
    )
    replace_section(source_map, section)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--commit",
        help="40-character commit SHA (defaults to the current master commit)",
    )
    args = parser.parse_args()

    try:
        commit = resolve_commit(args.commit)
        sizes: dict[str, int] = {}
        for relative_path in FILES:
            content = fetch(
                f"https://raw.githubusercontent.com/{REPOSITORY}/{commit}/{relative_path}"
            )
            content.decode("utf-8")
            if b"\0" in content:
                raise ValueError(f"{relative_path} is not a text file")
            destination = REFS_DIR / relative_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
            sizes[relative_path] = len(content)
        update_docs(commit, sizes)
    except (OSError, ValueError) as error:
        print(f"AI reference download failed: {error}")
        return 1

    print(f"Downloaded {len(FILES)} AI reference files at commit {commit}.")
    for relative_path in FILES:
        print(f"- {relative_path}: {sizes[relative_path]} bytes")
    print("Updated docs/DECISIONS.md and docs/AI_SOURCE_MAP.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
