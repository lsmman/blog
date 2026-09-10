"""Pure Markdown and date transformations."""

from datetime import date, datetime
import re
from urllib.parse import urlsplit


def as_date(value: date | datetime | str) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return datetime.fromisoformat(value.replace("Z", "+00:00")).date()


def is_stale(date: date | datetime | str, stale_days: int, *, today=None) -> bool:
    """Allow an explicit reference date for deterministic callers and tests."""
    reference = today if today is not None else datetime.now().date()
    return (reference - as_date(date)).days > stale_days


def normalize_body(body: str, image_base: str) -> str:
    def image(match):
        target = match.group("url")
        wrapped = target.startswith("<")
        url = target[1:-1] if wrapped else target
        if not urlsplit(url).scheme and not url.startswith(("//", "#")):
            while url.startswith("./"):
                url = url[2:]
            url = image_base.rstrip("/") + "/" + url.lstrip("/")
        target = f"<{url}>" if wrapped else url
        return match.group("prefix") + target + match.group("suffix")

    # Leave fenced and inline code examples untouched.
    parts = re.split(r"(```[^\n]*\n.*?```|~~~[^\n]*\n.*?~~~|`[^`\n]+`)", body, flags=re.S)
    for index in range(0, len(parts), 2):
        text = re.sub(
            r'(?P<prefix>!\[[^\]\n]*\]\(\s*)(?P<url><[^>\n]+>|[^\s)]+)(?P<suffix>\s*(?:"[^"\n]*"|\x27[^\x27\n]*\x27)?\s*\))',
            image, parts[index],
        )
        # Limit removal to PascalCase components and hyphenated custom elements.
        parts[index] = re.sub(
            r'</?(?:[A-Z][\w.-]*|[a-z][\w.]*-[\w.-]+)(?=[\s/>])(?:[^<>"\x27]|"[^"]*"|\x27[^\x27]*\x27)*?/?>',
            "", text,
        )
    return "".join(parts)
