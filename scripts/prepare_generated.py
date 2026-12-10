"""Validate isite output before making it part of the public Hugo site."""

import argparse
import json
from pathlib import Path
import re
import tomllib


def prepare(site: Path, owner: str, repo: str) -> None:
    posts = site / "content" / "posts"
    changes = []
    about_count = 0
    for path in sorted(posts.glob("issue-*.md")):
        match = re.fullmatch(r"issue-(\d+)\.md", path.name)
        if not match:
            raise ValueError(f"Unexpected generated filename: {path.name}")
        number = match.group(1)
        raw = path.read_text(encoding="utf-8")
        pieces = raw.split("+++\n", 2)
        if len(pieces) != 3 or pieces[0]:
            raise ValueError(f"Invalid front matter: {path.name}")
        metadata = tomllib.loads(pieces[1])
        expected_url = f"https://github.com/{owner}/{repo}/issues/{number}"
        if str(metadata.get("author", "")).casefold() != owner.casefold():
            raise ValueError(f"Issue {number} is not authored by the repository owner")
        if str(metadata.get("issueURL", "")).casefold() != expected_url.casefold():
            raise ValueError(f"Issue {number} has an unexpected URL")
        labels = metadata.get("tags", [])
        if not isinstance(labels, list) or "published" not in labels:
            raise ValueError(f"Issue {number} lacks the published label")
        key = f"issue-{number}"
        params = metadata.get("params", {})
        if params.get("contentKey") != key or params.get("commentsKey") != key:
            raise ValueError(f"Issue {number} has unexpected data keys")
        for data_dir in ("posts", "comments"):
            if not (site / "data" / data_dir / f"{key}.json").is_file():
                raise ValueError(f"Issue {number} is missing {data_dir} data")
        is_about = "about" in labels
        about_count += int(is_about)
        public_labels = [label for label in labels if label not in {"published", "about"}]
        lines = []
        for line in pieces[1].splitlines():
            if line.startswith("canonicalURL = "):
                continue
            if line.startswith("author = "):
                line = 'author = "吴天 · Cy Wu"'
            if line.startswith("tags = "):
                line = "tags = " + json.dumps(public_labels, ensure_ascii=False)
            if is_about and line.startswith("showToc = "):
                line = "showToc = false"
            if is_about and line == "[params]":
                lines.extend(['url = "/about/"', "hideMeta = true", "disableShare = true", ""])
            lines.append(line)
        changes.append((path, "+++\n" + "\n".join(lines) + "\n+++\n" + pieces[2], is_about))
    if about_count > 1:
        raise ValueError("Only one published Issue may have the about label")
    for path, normalized, is_about in changes:
        if is_about:
            destination = site / "content" / "about.md"
            destination.write_text(normalized, encoding="utf-8")
            path.unlink()
        else:
            path.write_text(normalized, encoding="utf-8")
    print(f"Validated {len(changes)} published Issues ({about_count} about page).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--repo", required=True)
    args = parser.parse_args()
    prepare(args.site, args.owner, args.repo)
