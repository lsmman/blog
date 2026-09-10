"""Read canonical Markdown sources."""

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Literal

import yaml

from . import config


@dataclass
class Post:
    path: Path
    section: Literal["tech", "asset"]
    front: dict
    body: str
    slug: str


def load_source(path: str | Path) -> Post:
    path = Path(path)
    relative = path.resolve().relative_to(Path(config.SOURCE_ROOT).resolve())
    section = relative.parts[0]
    if section not in config.SITES:
        raise ValueError(f"Unknown section: {section}")
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", text, re.M | re.S)
    if not match:
        raise ValueError(f"Missing YAML front matter: {path}")
    front = yaml.safe_load(match.group(1))
    if not isinstance(front, dict) or not front.get("title") or not front.get("date"):
        raise ValueError(f"Front matter requires title and date: {path}")
    slug = re.sub(r"^\d{2}-", "", path.stem)
    return Post(path, section, front, text[match.end():], slug)


def iter_sources(section: str) -> list[Post]:
    if section not in config.SITES:
        raise ValueError(f"Unknown section: {section}")
    return [load_source(path) for path in sorted((Path(config.SOURCE_ROOT) / section).rglob("*.md"))]
