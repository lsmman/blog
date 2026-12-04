#!/usr/bin/env python3
"""lsmman.com post tool: draft -> hidden preview URL -> scheduled publish.

Run from anywhere (paths are resolved from this file). Python stdlib only.

  python3 tools/post.py new <file.md> --lang ko --slug my-post [--title ..] [--description ..] [--publish-at "YYYY-MM-DD HH:MM"]
  python3 tools/post.py when <post> "YYYY-MM-DD HH:MM"   # set publish time (Asia/Seoul)
  python3 tools/post.py when <post> 미정                  # back to preview only
  python3 tools/post.py list                               # every post, its state and URLs
  python3 tools/post.py check                              # front matter checks only
  python3 tools/post.py build                              # check + stage + hugo + link check
  python3 tools/post.py serve                              # stage + hugo server

How it works: the posts in content/{ko,en}/blog/ keep only what the author
writes (title, slug, description, publish_at, preview_token). `build` copies
content/ into .stage/ and adds, per post and per build time, what Hugo needs:
a preview post gets a hidden `url`, `build.list: never` and no sitemap entry;
a published post gets its date. Hugo then builds from .stage/ (hugo.toml +
.stage/stage.toml). After Hugo, the old preview URL of each published post
becomes a small redirect page to its public URL (write_redirects). Hugo's own
`aliases` are not used: in this multilingual site they get a /ko/ or /en/
prefix, and the preview URL has none.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import secrets
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit

SITE = Path(__file__).resolve().parents[1]
LANGS = ("ko", "en")
KST = timezone(timedelta(hours=9), "KST")  # Korea has no daylight saving time
SITE_URL = "https://lsmman.com"
DATE_FORMAT = "%Y-%m-%d %H:%M"
NO_DATE_WORDS = {"", "미정", "none", "unset"}

# Keys the stage step writes. Authors must not set them by hand.
MANAGED_KEYS = ("date", "publishDate", "expiryDate", "lastmod", "url", "aliases",
                "build", "_build", "sitemap", "draft", "preview_mode", "preview_label")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TOKEN_RE = re.compile(r"^[a-z0-9]{12,}$")
KEY_RE = re.compile(r"^([A-Za-z_][\w-]*):\s*(.*)$")
UNDECIDED_DATE = datetime(2000, 1, 1, tzinfo=KST)
DESC_MIN = 100
TITLE_MAX = 60


class PostError(Exception):
    """A problem the author must fix. The message is shown as is."""


# ---------------------------------------------------------------- front matter

def split_front_matter(text: str, name: str) -> tuple[list[str], str]:
    if not text.startswith("---\n"):
        raise PostError(f"{name}: 맨 첫 줄이 '---' 가 아닙니다. 프런트매터(--- 사이의 머리말)가 필요합니다.")
    end = text.find("\n---\n", 3)
    if end == -1:
        if text.endswith("\n---"):
            end = len(text) - 4
        else:
            raise PostError(f"{name}: 프런트매터를 닫는 '---' 줄이 없습니다.")
    return text[4:end].split("\n") if end > 4 else [], text[end + 5:]


def unquote(raw: str) -> str:
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] == '"':
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw[1:-1]
    if len(raw) >= 2 and raw[0] == raw[-1] == "'":
        return raw[1:-1].replace("''", "'")
    return raw


def parse_keys(fm_lines: list[str]) -> dict[str, str]:
    """Top-level `key: value` pairs. Nested lines are kept in the file but not parsed."""
    keys: dict[str, str] = {}
    for line in fm_lines:
        m = KEY_RE.match(line)
        if m:
            keys[m.group(1)] = unquote(m.group(2))
    return keys


def quote(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def set_key(fm_lines: list[str], key: str, value: str) -> list[str]:
    """Replace a top-level scalar key or append it."""
    out, done = [], False
    for line in fm_lines:
        m = KEY_RE.match(line)
        if m and m.group(1) == key:
            out.append(f"{key}: {quote(value)}")
            done = True
        else:
            out.append(line)
    if not done:
        out.append(f"{key}: {quote(value)}")
    return out


# ------------------------------------------------------------------- the posts

@dataclass
class Post:
    path: Path
    lang: str
    fm_lines: list[str]
    body: str
    keys: dict[str, str] = field(default_factory=dict)

    @property
    def name(self) -> str:
        try:
            return str(self.path.relative_to(SITE))
        except ValueError:
            return str(self.path)

    @property
    def slug(self) -> str:
        return self.keys.get("slug", "")

    @property
    def token(self) -> str:
        return self.keys.get("preview_token", "")

    @property
    def preview_path(self) -> str:
        return f"/preview/{self.token}/"

    @property
    def public_path(self) -> str:
        return f"/{self.lang}/{self.slug}/"

    def publish_at(self) -> datetime | None:
        """None when the date is empty (미정). Raises PostError on a bad format."""
        return parse_when(self.keys.get("publish_at", ""), self.name)

    def is_public(self, now: datetime) -> bool:
        when = self.publish_at()
        return when is not None and when <= now

    def path_at(self, now: datetime) -> str:
        return self.public_path if self.is_public(now) else self.preview_path


def parse_when(raw: str, name: str = "publish_at") -> datetime | None:
    raw = (raw or "").strip()
    if raw.lower() in NO_DATE_WORDS:
        return None
    try:
        return datetime.strptime(raw, DATE_FORMAT).replace(tzinfo=KST)
    except ValueError:
        raise PostError(
            f"{name}: 공개 날짜 '{raw}' 의 형식이 틀렸습니다. "
            f"'2026-12-10 09:00' 처럼 'YYYY-MM-DD HH:MM'(한국 시간, 24시간제)으로 쓰거나, 미정이면 비워 둡니다.")


def read_post(path: Path, lang: str) -> Post:
    fm, body = split_front_matter(path.read_text(encoding="utf-8"), str(path))
    return Post(path, lang, fm, body, parse_keys(fm))


def post_files(content: Path) -> list[tuple[Path, str]]:
    files = []
    for lang in LANGS:
        folder = content / lang / "blog"
        for p in sorted(folder.glob("*.md")) if folder.is_dir() else []:
            if not p.name.startswith("_"):
                files.append((p, lang))
    return files


def load_posts(content: Path) -> tuple[list[Post], list[str]]:
    posts, errors = [], []
    for path, lang in post_files(content):
        try:
            posts.append(read_post(path, lang))
        except PostError as e:
            errors.append(str(e))
    return posts, errors


def now_kst() -> datetime:
    return datetime.now(KST).replace(second=0, microsecond=0)


# ---------------------------------------------------------------------- checks

def check_posts(posts: list[Post]) -> tuple[list[str], list[str]]:
    """Front matter checks. Returns (errors, warnings) as Korean messages."""
    errors: list[str] = []
    warnings: list[str] = []
    for p in posts:
        k = p.keys
        if not k.get("title", "").strip():
            errors.append(f"{p.name}: 제목(title)이 없습니다. 프런트매터에 title: \"글 제목\" 을 넣으세요.")
        elif len(k["title"]) > TITLE_MAX:
            warnings.append(f"{p.name}: 제목이 {len(k['title'])}자로 깁니다. 링크드인·X 미리보기에서 {TITLE_MAX}자 넘는 부분은 잘릴 수 있습니다.")
        desc = k.get("description", "").strip()
        if not desc:
            errors.append(f"{p.name}: 설명(description)이 없습니다. 공유 미리보기에 나올 한두 문장을 description: \"...\" 로 넣으세요.")
        elif len(desc) < DESC_MIN:
            warnings.append(f"{p.name}: 설명이 {len(desc)}자입니다. {DESC_MIN}자 미만이면 링크드인 Post Inspector 가 경고합니다(배포는 됩니다).")
        if not SLUG_RE.match(p.slug):
            errors.append(f"{p.name}: 주소 이름(slug) '{p.slug}' 이 비었거나 틀렸습니다. 영문 소문자·숫자·하이픈만 씁니다. 예: slug: \"my-first-post\"")
        if not TOKEN_RE.match(p.token):
            errors.append(f"{p.name}: 숨은 주소 토큰(preview_token)이 비었거나 틀렸습니다. 영문 소문자·숫자 12자 이상입니다. "
                          f"새 값을 쓰려면: preview_token: \"{new_token()}\"")
        try:
            p.publish_at()
        except PostError as e:
            errors.append(str(e))
        for key in MANAGED_KEYS:
            if key in k:
                hint = " 공개 날짜는 publish_at 하나로 적습니다." if key in ("date", "publishDate", "draft") else ""
                errors.append(f"{p.name}: '{key}' 는 빌드할 때 자동으로 채우는 항목이라 직접 쓰지 않습니다. 이 줄을 지우세요.{hint}")

    by_file: dict[str, list[Post]] = {}
    for p in posts:
        by_file.setdefault(p.path.name, []).append(p)
    for fname, group in by_file.items():
        if len({p.lang for p in group}) > 1:
            errors.append(f"{' 와 '.join(p.name for p in group)}: 한국어 글과 영어 글의 파일 이름이 같습니다('{fname}'). "
                          f"Hugo 가 둘을 번역본으로 묶습니다. 영어 글 파일 이름을 '{Path(fname).stem}-en.md' 처럼 바꾸세요.")

    seen_slug: dict[tuple[str, str], Post] = {}
    seen_token: dict[str, Post] = {}
    for p in posts:
        if p.slug:
            other = seen_slug.setdefault((p.lang, p.slug), p)
            if other is not p:
                errors.append(f"{p.name}: slug '{p.slug}' 를 {other.name} 도 씁니다. 같은 언어 안에서 slug 는 하나씩만 씁니다.")
        if p.token:
            other = seen_token.setdefault(p.token, p)
            if other is not p:
                errors.append(f"{p.name}: preview_token '{p.token}' 을 {other.name} 도 씁니다. 숨은 주소가 겹칩니다. "
                              f"새 값으로 바꾸세요: preview_token: \"{new_token()}\"")
    return errors, warnings


LINK_RE = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)|(?:href|src)\s*=\s*[\"']([^\"']+)[\"']")


def internal_links(body: str) -> list[str]:
    return [a or b for a, b in LINK_RE.findall(body)]


def check_links(pages: list[tuple[str, str, str]], public: Path) -> list[str]:
    """pages: (name, page URL path, markdown body). Checks links against the built site."""
    errors = []
    for name, page_path, body in pages:
        for link in internal_links(body):
            url = link
            if url.startswith(SITE_URL):
                url = url[len(SITE_URL):] or "/"
            parts = urlsplit(url)
            if parts.scheme or parts.netloc or url.startswith(("#", "mailto:", "tel:")):
                continue
            path = urljoin(page_path, parts.path) if parts.path else page_path
            if not built_exists(public, path):
                errors.append(f"{name}: 본문 링크 '{link}' 가 가리키는 {path} 가 사이트에 없습니다. "
                              f"주소를 고치거나, 아직 공개 전인 글이라면 그 글이 공개된 뒤에 링크하세요.")
    return errors


def built_exists(public: Path, path: str) -> bool:
    rel = path.lstrip("/")
    target = public / rel
    if path.endswith("/"):
        return (target / "index.html").is_file()
    return target.is_file() or (target / "index.html").is_file()


# ----------------------------------------------------------------------- stage

def stage_post(p: Post, now: datetime) -> str:
    """The post file as Hugo should see it at time `now`."""
    when = p.publish_at()
    extra: list[str]
    if when is not None and when <= now:
        extra = [f"date: {when.isoformat()}"]
    else:
        label = f"{when.strftime(DATE_FORMAT)} (한국 시간)" if when else "미정"
        extra = [
            # A fixed date when undecided, so hourly rebuilds stay byte-identical.
            f"date: {(when or UNDECIDED_DATE).isoformat()}",
            f"url: {quote(p.preview_path)}",
            "build:",
            "  list: never",
            "sitemap:",
            "  disable: true",
            "preview_mode: true",
            f"preview_label: {quote(label)}",
        ]
    fm = "\n".join(p.fm_lines + extra)
    return f"---\n{fm}\n---\n{p.body}"


def stage(now: datetime, stage_dir: Path | None = None) -> tuple[Path, list[Post]]:
    stage_dir = stage_dir or SITE / ".stage"
    content = stage_dir / "content"
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    shutil.copytree(SITE / "content", content)
    posts, errors = load_posts(content)
    if errors:
        raise PostError("\n".join(errors))
    for p in posts:
        p.path.write_text(stage_post(p, now), encoding="utf-8")
    config = stage_dir / "stage.toml"
    config.write_text("".join(
        f'[languages.{lang}]\ncontentDir = "{(content / lang).as_posix()}"\n' for lang in LANGS), encoding="utf-8")
    return config, posts


REDIRECT_HTML = """<!doctype html>
<html><head><meta charset="utf-8"><title>{url}</title>
<link rel="canonical" href="{url}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={url}">
</head><body><a href="{url}">{url}</a></body></html>
"""


def write_redirects(posts: list[Post], now: datetime, public: Path) -> None:
    """A published post's preview URL sends visitors to its public URL."""
    for p in posts:
        if p.is_public(now):
            page = public / p.preview_path.strip("/") / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(REDIRECT_HTML.format(url=SITE_URL + p.public_path), encoding="utf-8")


def site_hash(public: Path) -> str:
    """Hash of the built site, without the files that change on every build."""
    h = hashlib.sha256()
    for f in sorted(public.rglob("*")):
        rel = f.relative_to(public).as_posix()
        if f.is_file() and rel not in ("build.txt", "site-hash.txt"):
            h.update(rel.encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


# -------------------------------------------------------------------- commands

def report(errors: list[str], warnings: list[str]) -> None:
    for w in warnings:
        print(f"[경고] {w}")
    for e in errors:
        print(f"[오류] {e}", file=sys.stderr)


def cmd_check(args) -> int:
    posts, errors = load_posts(SITE / "content")
    errs, warns = check_posts(posts)
    report(errors + errs, warns)
    if errors or errs:
        print(f"검사 실패: 오류 {len(errors + errs)}개. 위 [오류] 를 고친 뒤 다시 돌리세요.", file=sys.stderr)
        return 1
    print(f"검사 통과: 글 {len(posts)}편, 경고 {len(warns)}개.")
    return 0


def other_pages(content: Path) -> list[tuple[str, str, str]]:
    """Non-post pages (About etc.) for the link check: (name, URL path, body)."""
    pages = []
    for lang in LANGS:
        for f in sorted((content / lang).glob("*.md")):
            if f.name.startswith("_"):
                continue
            _, body = split_front_matter(f.read_text(encoding="utf-8"), str(f))
            pages.append((str(f.relative_to(SITE)), f"/{lang}/{f.stem}/", body))
    return pages


def cmd_build(args) -> int:
    now = parse_now(args.now)
    if cmd_check(args):
        return 1
    config, staged = stage(now)
    public = SITE / "public"
    print(f"기준 시각 {now.strftime(DATE_FORMAT)} (한국 시간). Hugo 빌드 중 (--panicOnWarning)...")
    proc = subprocess.run(["hugo", "--config", f"hugo.toml,{config.relative_to(SITE).as_posix()}",
                           # --buildFuture: the stage step already decided what is
                           # public; a preview with a future date must still render.
                           "--buildFuture", "--panicOnWarning", "--gc", "--cleanDestinationDir",
                           "-d", str(public)], cwd=SITE)
    if proc.returncode:
        print("[오류] hugo 빌드가 실패했습니다(경고도 실패로 칩니다). 바로 위 hugo 출력의 WARN/ERROR 줄에 원인 파일이 나옵니다.",
              file=sys.stderr)
        return 1
    posts, _ = load_posts(SITE / "content")
    write_redirects(posts, now, public)
    pages = [(p.name, p.path_at(now), p.body) for p in posts] + other_pages(SITE / "content")
    link_errors = check_links(pages, public)
    if link_errors:
        report(link_errors, [])
        print(f"검사 실패: 깨진 링크 {len(link_errors)}개.", file=sys.stderr)
        return 1
    digest = site_hash(public)
    (public / "site-hash.txt").write_text(digest + "\n", encoding="utf-8")
    print_posts(posts, now)
    print(f"빌드 완료: public/ (site-hash {digest[:12]})")
    return 0


def cmd_serve(args) -> int:
    now = parse_now(args.now)
    if cmd_check(args):
        return 1
    config, _ = stage(now)
    return subprocess.call(["hugo", "server", "--buildFuture", "--config",
                            f"hugo.toml,{config.relative_to(SITE).as_posix()}"], cwd=SITE)


def print_posts(posts: list[Post], now: datetime) -> None:
    for p in posts:
        when = p.publish_at()
        if p.is_public(now):
            state = f"공개      {SITE_URL}{p.public_path}"
        else:
            state = f"미리보기  {SITE_URL}{p.preview_path}  (공개 예정: {when.strftime(DATE_FORMAT) if when else '미정'})"
        print(f"  {p.name}: {state}")


def cmd_list(args) -> int:
    posts, errors = load_posts(SITE / "content")
    report(errors, [])
    try:
        print_posts(posts, parse_now(args.now))
    except PostError as e:
        report([str(e)], [])
        return 1
    return 1 if errors else 0


def new_token() -> str:
    return secrets.token_hex(10)  # 20 chars, 80 bits


def find_post(ref: str) -> Path:
    """A post by path (relative to cwd or site/) or by '<lang>/<slug>'."""
    for cand in (Path(ref), SITE / ref):
        if cand.is_file():
            return cand.resolve()
    m = re.match(r"^(ko|en)/([a-z0-9-]+)$", ref)
    if m:
        for path, lang in post_files(SITE / "content"):
            if lang == m.group(1) and read_post(path, lang).slug == m.group(2):
                return path
    raise PostError(f"글 '{ref}' 을 찾지 못했습니다. 파일 경로(content/ko/blog/x.md)나 'ko/<slug>' 로 적으세요.")


def lang_of(path: Path) -> str:
    rel = path.resolve().relative_to((SITE / "content").resolve())
    return rel.parts[0]


def cmd_when(args) -> int:
    path = find_post(args.post)
    when = parse_when("" if args.when == "미정" else args.when if args.when != "now" else now_kst().strftime(DATE_FORMAT))
    text = path.read_text(encoding="utf-8")
    fm, body = split_front_matter(text, str(path))
    fm = set_key(fm, "publish_at", when.strftime(DATE_FORMAT) if when else "")
    path.write_text("---\n" + "\n".join(fm) + "\n---\n" + body, encoding="utf-8")
    post = read_post(path, lang_of(path))
    if when is None:
        print(f"{post.name}: 공개 날짜를 비웠습니다(미정). 다음 배포부터 미리보기로만 보입니다: {SITE_URL}{post.preview_path}")
    else:
        print(f"{post.name}: 공개 예정 {when.strftime(DATE_FORMAT)} (한국 시간).")
        print(f"  그 시각 뒤 첫 빌드(매시 17분 예약 실행 또는 다음 푸시)에서 {SITE_URL}{post.public_path} 로 공개됩니다.")
    print("커밋하고 main 에 푸시해야 반영됩니다.")
    return 0


def cmd_new(args) -> int:
    src = Path(args.file)
    if not src.is_file():
        raise PostError(f"{src}: 파일이 없습니다.")
    text = src.read_text(encoding="utf-8")
    if text.startswith("---\n"):
        fm, body = split_front_matter(text, str(src))
    else:
        fm, body = [], text
    keys = parse_keys(fm)
    title = args.title or keys.get("title", "")
    if not title:
        m = re.match(r"\s*#\s+(.+?)\s*\n", body)
        if m:
            title, body = m.group(1), body[m.end():]
    slug = args.slug or keys.get("slug", "")
    description = args.description or keys.get("description", "")
    publish = args.publish_at if args.publish_at is not None else keys.get("publish_at", "")
    when = parse_when(publish)
    rest = [line for line in fm if not (KEY_RE.match(line) and KEY_RE.match(line).group(1)
                                        in ("title", "slug", "description", "publish_at", "preview_token"))]
    # Keep author lines such as `images:` that belong to keys we do not manage;
    # managed keys (date, url, ...) are left in so the check below names them.
    head = [f"title: {quote(title)}", f"slug: {quote(slug)}", f"description: {quote(description)}",
            f"publish_at: {quote(when.strftime(DATE_FORMAT) if when else '')}",
            f"preview_token: {quote(new_token())}"]
    fname = f"{slug}.md" if args.lang == "ko" else f"{slug}-en.md"
    dest = SITE / "content" / args.lang / "blog" / fname
    if not SLUG_RE.match(slug):
        raise PostError(f"주소 이름(slug) '{slug}' 이 비었거나 틀렸습니다. --slug my-post 처럼 영문 소문자·숫자·하이픈으로 주세요.")
    if dest.exists():
        raise PostError(f"{dest.relative_to(SITE)}: 이미 있습니다. 다른 --slug 를 쓰거나, 기존 글을 고치세요.")
    post = Post(dest, args.lang, head + rest, body.lstrip("\n"))
    post.keys = parse_keys(post.fm_lines)
    others, _ = load_posts(SITE / "content")
    errs, warns = check_posts(others + [post])
    errs = [e for e in errs if post.name in e]
    report(errs, [w for w in warns if post.name in w])
    if errs:
        print("올리지 않았습니다. 위 [오류] 를 고친 뒤 다시 돌리세요.", file=sys.stderr)
        return 1
    dest.write_text("---\n" + "\n".join(post.fm_lines) + "\n---\n\n" + post.body, encoding="utf-8")
    print(f"만들었습니다: {post.name}")
    print(f"숨은 주소(미리보기): {SITE_URL}{post.preview_path}")
    if when:
        print(f"공개 예정: {when.strftime(DATE_FORMAT)} (한국 시간) → {SITE_URL}{post.public_path}")
    else:
        print(f"공개 날짜: 미정. 정하려면: python3 tools/post.py when {post.name} \"YYYY-MM-DD HH:MM\"")
    print("커밋하고 main 에 푸시하면 몇 분 뒤 숨은 주소가 열립니다.")
    return 0


def parse_now(raw: str | None) -> datetime:
    return parse_when(raw, "--now") if raw else now_kst()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools/post.py", description="lsmman.com 글 올리기·공개 도구")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new", help="초안을 미리보기 글로 올린다(파일을 content/<lang>/blog/ 에 만든다)")
    n.add_argument("file")
    n.add_argument("--lang", required=True, choices=LANGS)
    n.add_argument("--slug")
    n.add_argument("--title")
    n.add_argument("--description")
    n.add_argument("--publish-at", help='"YYYY-MM-DD HH:MM" (한국 시간). 없으면 미정')
    w = sub.add_parser("when", help="공개 날짜를 정하거나(미정이면 비운다) 바꾼다")
    w.add_argument("post", help="content/ko/blog/x.md 또는 ko/<slug>")
    w.add_argument("when", help='"YYYY-MM-DD HH:MM" (한국 시간), now, 또는 미정')
    for name, fn in (("list", cmd_list), ("check", cmd_check), ("build", cmd_build), ("serve", cmd_serve)):
        s = sub.add_parser(name)
        s.add_argument("--now", help='기준 시각을 바꿔 시험할 때 "YYYY-MM-DD HH:MM"')
        s.set_defaults(fn=fn)
    n.set_defaults(fn=cmd_new)
    w.set_defaults(fn=cmd_when)
    args = ap.parse_args(argv)
    try:
        return args.fn(args)
    except PostError as e:
        report([str(e)], [])
        return 1


if __name__ == "__main__":
    sys.exit(main())
