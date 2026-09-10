from pathlib import Path

import yaml

from ..config import IMAGE_BASE_URL
from ..model import Post
from ..normalize import as_date, normalize_body


def render(post: Post, site: dict) -> tuple[str, str]:
    date = as_date(post.front["date"]).isoformat()
    front = {
        "layout": "post", "title": post.front["title"],
        "date": date, "tags": post.front.get("tags") or [],
    }
    summary = post.front.get("summary") or []
    if summary:
        front["excerpt"] = " ".join(summary)
    body = normalize_body(post.body, IMAGE_BASE_URL)
    if summary:
        box = "\n".join("> - " + item.replace("\n", "\n>   ") for item in summary)
        body = box + "\n\n" + body.lstrip("\n")
    content = "---\n" + yaml.safe_dump(front, allow_unicode=True, sort_keys=False) + "---\n\n" + body
    path = Path(site["path"]) / "_posts" / f"{date}-{post.slug}.md"
    return str(path), content
