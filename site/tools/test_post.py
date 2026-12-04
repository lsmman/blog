"""Tests for tools/post.py. Run: python3 -m pytest site/tools -q"""
import shutil
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import post  # noqa: E402

KST = post.KST
GOOD_DESC = "가" * 120


def write(root: Path, lang: str, name: str, **keys) -> Path:
    body = keys.pop("body", "본문\n")
    lines = [f"{k}: {post.quote(v)}" if isinstance(v, str) else f"{k}: {v}" for k, v in keys.items()]
    path = root / "content" / lang / "blog" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\n" + "\n".join(lines) + "\n---\n" + body, encoding="utf-8")
    return path


def good(**over):
    keys = dict(title="제목", slug="a-post", description=GOOD_DESC, publish_at="", preview_token="abcdef123456")
    keys.update(over)
    return keys


def check(tmp_path):
    posts, load_errors = post.load_posts(tmp_path / "content")
    errors, warnings = post.check_posts(posts)
    return load_errors + errors, warnings


def test_good_post_passes(tmp_path):
    write(tmp_path, "ko", "a.md", **good())
    assert check(tmp_path) == ([], [])


@pytest.mark.parametrize("key,needle", [("title", "제목(title)"), ("description", "설명(description)")])
def test_missing_title_or_description_fails(tmp_path, key, needle):
    write(tmp_path, "ko", "a.md", **good(**{key: ""}))
    errors, _ = check(tmp_path)
    assert any(needle in e and "content/ko/blog/a.md" in e for e in errors)


@pytest.mark.parametrize("value", ["2026/12/05", "2026-12-05", "2026-13-01 09:00", "내일"])
def test_bad_date_fails(tmp_path, value):
    write(tmp_path, "ko", "a.md", **good(publish_at=value))
    errors, _ = check(tmp_path)
    assert any("형식이 틀렸습니다" in e for e in errors)


def test_hugo_date_key_is_rejected(tmp_path):
    write(tmp_path, "ko", "a.md", **good(date="2026-12-05"))
    errors, _ = check(tmp_path)
    assert any("'date'" in e and "publish_at" in e for e in errors)


def test_same_file_name_across_languages_fails(tmp_path):
    write(tmp_path, "ko", "a.md", **good())
    write(tmp_path, "en", "a.md", **good(slug="b-post", preview_token="zzzzzz999999"))
    errors, _ = check(tmp_path)
    assert any("파일 이름이 같습니다" in e for e in errors)


def test_duplicate_slug_in_one_language_fails(tmp_path):
    write(tmp_path, "ko", "a.md", **good())
    write(tmp_path, "ko", "b.md", **good(preview_token="zzzzzz999999"))
    errors, _ = check(tmp_path)
    assert any("slug 'a-post'" in e for e in errors)


def test_same_slug_in_two_languages_is_fine(tmp_path):
    write(tmp_path, "ko", "a.md", **good())
    write(tmp_path, "en", "a-en.md", **good(preview_token="zzzzzz999999"))
    assert check(tmp_path)[0] == []


def test_duplicate_token_fails(tmp_path):
    write(tmp_path, "ko", "a.md", **good())
    write(tmp_path, "en", "b-en.md", **good(slug="b-post"))
    errors, _ = check(tmp_path)
    assert any("숨은 주소가 겹칩니다" in e for e in errors)


@pytest.mark.parametrize("token", ["", "short", "UPPERCASE12345"])
def test_bad_token_fails(tmp_path, token):
    write(tmp_path, "ko", "a.md", **good(preview_token=token))
    errors, _ = check(tmp_path)
    assert any("preview_token" in e for e in errors)


def test_warnings_for_short_description_and_long_title(tmp_path):
    write(tmp_path, "ko", "a.md", **good(description="짧은 설명", title="긴" * 61))
    errors, warnings = check(tmp_path)
    assert errors == []
    assert any("100자 미만" in w for w in warnings)
    assert any("제목이 61자" in w for w in warnings)


def test_missing_front_matter_is_reported(tmp_path):
    path = tmp_path / "content" / "ko" / "blog" / "x.md"
    path.parent.mkdir(parents=True)
    path.write_text("본문만 있음\n", encoding="utf-8")
    errors, _ = check(tmp_path)
    assert any("프런트매터" in e for e in errors)


def test_stage_preview_and_public(tmp_path):
    write(tmp_path, "ko", "a.md", **good(publish_at="2026-12-05 09:00"))
    (p,), _ = post.load_posts(tmp_path / "content")
    before = post.stage_post(p, datetime(2026, 12, 5, 8, 59, tzinfo=KST))
    assert 'url: "/preview/abcdef123456/"' in before
    assert "list: never" in before and "disable: true" in before
    assert "preview_mode: true" in before
    assert "2026-12-05 09:00 (한국 시간)" in before
    after = post.stage_post(p, datetime(2026, 12, 5, 9, 0, tzinfo=KST))
    assert "url:" not in after and "preview_mode" not in after
    assert "date: 2026-12-05T09:00:00+09:00" in after
    assert p.path_at(datetime(2026, 12, 5, 9, 0, tzinfo=KST)) == "/ko/a-post/"


def test_undecided_preview_has_a_fixed_date(tmp_path):
    write(tmp_path, "ko", "a.md", **good())
    (p,), _ = post.load_posts(tmp_path / "content")
    a = post.stage_post(p, datetime(2026, 12, 5, 9, 0, tzinfo=KST))
    b = post.stage_post(p, datetime(2026, 12, 6, 9, 0, tzinfo=KST))
    assert a == b and 'preview_label: "미정"' in a


def test_set_key_replaces_or_appends():
    assert post.set_key(['title: "a"', 'publish_at: ""'], "publish_at", "2026-12-05 09:00") == \
        ['title: "a"', 'publish_at: "2026-12-05 09:00"']
    assert post.set_key(['title: "a"'], "publish_at", "") == ['title: "a"', 'publish_at: ""']


def test_link_check(tmp_path):
    (tmp_path / "ko" / "sample").mkdir(parents=True)
    (tmp_path / "ko" / "sample" / "index.html").write_text("x")
    (tmp_path / "images").mkdir()
    (tmp_path / "images" / "a.png").write_text("x")
    body = ("[ok](/ko/sample/) [ok2](https://lsmman.com/ko/sample/#h) ![img](/images/a.png) "
            "[ext](https://example.com/x) [anchor](#top) <a href=\"/ko/nope/\">x</a> [rel](../sample/)")
    errors = post.check_links([("content/ko/blog/a.md", "/ko/a-post/", body)], tmp_path)
    assert len(errors) == 1 and "/ko/nope/" in errors[0]


@pytest.mark.skipif(shutil.which("hugo") is None, reason="hugo not installed")
def test_full_build(tmp_path, monkeypatch):
    """Build a copy of the site: a future post is hidden, then public."""
    site = tmp_path / "site"
    site.mkdir()
    for name in ("hugo.toml", "layouts", "static", "themes"):
        (site / name).symlink_to(post.SITE / name)
    shutil.copytree(post.SITE / "content", site / "content")
    monkeypatch.setattr(post, "SITE", site)
    write(site, "ko", "flow.md", **good(slug="flow", publish_at="2026-12-05 09:00"))

    assert post.main(["build", "--now", "2026-12-05 08:59"]) == 0
    public = site / "public"
    preview = (public / "preview" / "abcdef123456" / "index.html").read_text(encoding="utf-8")
    assert "미리보기입니다. 공개 예정: 2026-12-05 09:00 (한국 시간)" in preview
    assert 'name="robots" content="noindex' in preview
    assert 'og:url" content="https://lsmman.com/preview/abcdef123456/"' in preview
    assert not (public / "ko" / "flow").exists()
    for f in ("ko/index.html", "ko/index.xml", "ko/sitemap.xml"):
        text = (public / f).read_text(encoding="utf-8")
        assert "/ko/flow/" not in text and "abcdef123456" not in text, f
    assert (public / "ko" / "sample" / "index.html").is_file()
    first = (public / "site-hash.txt").read_text()
    assert post.main(["build", "--now", "2026-12-05 08:59"]) == 0
    assert (public / "site-hash.txt").read_text() == first

    assert post.main(["build", "--now", "2026-12-05 09:00"]) == 0
    assert (public / "ko" / "flow" / "index.html").is_file()
    assert "/ko/flow/" in (public / "ko" / "index.html").read_text(encoding="utf-8")
    assert "https://lsmman.com/ko/flow/" in (public / "ko" / "index.xml").read_text(encoding="utf-8")
    assert "url=https://lsmman.com/ko/flow/" in (public / "preview" / "abcdef123456" / "index.html").read_text()
    assert (public / "site-hash.txt").read_text() != first


@pytest.mark.skipif(shutil.which("hugo") is None, reason="hugo not installed")
def test_build_fails_on_broken_link(tmp_path, monkeypatch):
    site = tmp_path / "site"
    site.mkdir()
    for name in ("hugo.toml", "layouts", "static", "themes"):
        (site / name).symlink_to(post.SITE / name)
    shutil.copytree(post.SITE / "content", site / "content")
    monkeypatch.setattr(post, "SITE", site)
    write(site, "ko", "flow.md", **good(slug="flow", body="[x](/ko/nope/)\n"))
    assert post.main(["build"]) == 1
