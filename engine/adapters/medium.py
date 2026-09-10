import re

from ..config import IMAGE_BASE_URL
from ..model import Post
from ..normalize import normalize_body


def render(post: Post, site: dict) -> dict:
    tags = []
    for value in post.front.get("tags") or []:
        tag = re.sub(r"[^a-z0-9]", "", str(value).lower())
        if tag and tag not in tags:
            tags.append(tag)
    summary = post.front.get("summary") or []
    return {
        "title": post.front["title"],
        "subtitle": summary[0] if summary else "",
        "tags": tags[:5],
        "body_markdown": normalize_body(post.body, IMAGE_BASE_URL),
        "canonical": post.front.get("canonical") or f"{site['base_url'].rstrip('/')}/{post.slug}/",
        "source_path": str(post.path),
        "status": "pending",
    }
