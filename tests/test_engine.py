from datetime import date, datetime, timedelta, timezone
import os
from pathlib import Path

import pytest
import yaml

from engine import config
from engine.adapters import jekyll, medium
from engine.model import Post, iter_sources, load_source
from engine.normalize import is_stale, normalize_body
from engine.publish import main
from engine.state import load_state, save_state


@pytest.fixture
def post():
    return Post(
        Path("_source/ko/tech/money/03-nixon-shock.md"), "tech",
        {"title": "닉슨 쇼크", "date": date(2026, 9, 10),
         "summary": ["1971년 금태환 정지", "통화 질서의 변화"],
         "tags": ["Python", "AI / ML", "C++", "화폐", "PYTHON", "Web 3", "Money!", "Six"],
         "canonical": ""},
        "![chart](money/nixon.png)\n", "nixon-shock",
    )


@pytest.mark.parametrize("target,expected", [
    ("money/nixon.png", "https://example.com/img/money/nixon.png"),
    ("./x.png", "https://example.com/img/x.png"),
    ("https://other.com/x.png", "https://other.com/x.png"),
    ("http://other.com/x.png", "http://other.com/x.png"),
    ("//other.com/x.png", "//other.com/x.png"),
    ("data:image/png;base64,abc", "data:image/png;base64,abc"),
])
def test_normalize_images(target, expected):
    assert normalize_body(f"![alt]({target})", "https://example.com/img/") == f"![alt]({expected})"


def test_normalize_image_title_and_spaces():
    assert normalize_body('![alt](<./my chart.png> "Chart")', "https://example.com") == (
        '![alt](<https://example.com/my chart.png> "Chart")'
    )


def test_normalize_components_and_code():
    body = '<Callout kind="a > b">keep <b>bold</b></Callout><custom-box>text</custom-box>'
    assert normalize_body(body, "https://example.com") == "keep <b>bold</b>text"
    code = '```md\n![alt](x.png) <Callout>example</Callout>\n```\n`![alt](x.png)`'
    assert normalize_body(code, "https://example.com") == code


def test_normalize_idempotent():
    once = normalize_body("<Box>![alt](./x.png)</Box>", "https://example.com")
    assert normalize_body(once, "https://example.com") == once


def test_jekyll_render(post):
    path, content = jekyll.render(post, config.SITES["tech"])
    assert path == "sites/tech-ko/_posts/2026-09-10-nixon-shock.md"
    _, raw, body = content.split("---", 2)
    front = yaml.safe_load(raw)
    assert front == {
        "layout": "post", "title": "닉슨 쇼크", "date": "2026-09-10",
        "tags": post.front["tags"], "excerpt": "1971년 금태환 정지 통화 질서의 변화",
    }
    assert body.lstrip().startswith("> - 1971년 금태환 정지\n> - 통화 질서의 변화\n\n")
    assert f"![chart]({config.IMAGE_BASE_URL}/money/nixon.png)" in body
    assert post.body == "![chart](money/nixon.png)\n"
    assert "excerpt" not in post.front


def test_medium_render(post):
    payload = medium.render(post, config.SITES["tech"])
    assert payload == {
        "title": "닉슨 쇼크", "subtitle": "1971년 금태환 정지",
        "tags": ["python", "aiml", "c", "web3", "money"],
        "body_markdown": f"![chart]({config.IMAGE_BASE_URL}/money/nixon.png)\n",
        "canonical": "https://lsmman.github.io/tech-ko/nixon-shock/",
        "source_path": str(post.path), "status": "pending",
    }


def test_optional_metadata_and_canonical(post):
    post.front = {"title": "Title", "date": "2026-09-10", "canonical": "https://example.com/original"}
    payload = medium.render(post, config.SITES["asset"])
    assert payload["canonical"] == "https://example.com/original"
    assert payload["subtitle"] == ""
    assert payload["tags"] == []
    path, content = jekyll.render(post, config.SITES["asset"])
    assert path == "sites/asset/_posts/2026-09-10-nixon-shock.md"
    assert "excerpt:" not in content
    assert "> -" not in content


@pytest.mark.parametrize("value,expected", [
    (date(2026, 8, 10), True),
    (date(2026, 8, 11), False),
    ("2026-09-10", False),
    (datetime(2026, 8, 10, 12, tzinfo=timezone.utc), True),
    ("2026-08-10T12:00:00Z", True),
    ("2026-09-11", False),
])
def test_is_stale(value, expected):
    assert is_stale(value, 30, today=date(2026, 9, 10)) is expected


@pytest.fixture
def source(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    path = Path("_source/ko/tech/money/03-nixon-shock.md")
    path.parent.mkdir(parents=True)
    path.write_text(
        f'---\ntitle: "닉슨 쇼크"\ndate: {date.today().isoformat()}\n'
        'summary:\n  - "1971년 금태환 정지"\n---\n![chart](money/nixon.png)\n',
        encoding="utf-8",
    )
    return path


def test_load_and_iter_sources(source):
    post = load_source(source)
    assert post.section == "tech"
    assert post.slug == "nixon-shock"
    assert post.front["title"] == "닉슨 쇼크"
    assert post.body == "![chart](money/nixon.png)\n"
    assert iter_sources("tech") == [post]
    assert iter_sources("asset") == []


def test_missing_front_matter(source):
    source.write_text("body only", encoding="utf-8")
    with pytest.raises(ValueError, match="front matter"):
        load_source(source)


def test_state_round_trip(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert load_state("published") == {}
    data = {"tech:example": {"title": "예시"}}
    save_state("published", data)
    assert load_state("published") == data


def test_dry_run_writes_nothing(source, capsys):
    before = {path: path.read_bytes() for path in Path(".").rglob("*") if path.is_file()}
    main(["--section", "tech", "--dry-run"])
    after = {path: path.read_bytes() for path in Path(".").rglob("*") if path.is_file()}
    assert before == after
    assert "발행 1, skip 0, 큐 1" in capsys.readouterr().out


def test_publish_idempotence_and_source_update(source, capsys):
    main(["--section", "all"])
    assert "발행 1, skip 0, 큐 1" in capsys.readouterr().out
    history = load_state("published")
    output = Path(history["tech:nixon-shock"]["jekyll_path"])
    assert output.exists()
    initial_queue = load_state("medium-queue")
    main(["--section", "tech"])
    assert "발행 0, skip 1, 큐 0" in capsys.readouterr().out
    assert load_state("published") == history
    source.write_text(source.read_text(encoding="utf-8") + "Updated body.\n", encoding="utf-8")
    timestamp = datetime.fromisoformat(history["tech:nixon-shock"]["jekyll_at"]).timestamp() + 1
    os.utime(source, (timestamp, timestamp))
    main(["--section", "tech"])
    assert "발행 1, skip 0, 큐 0" in capsys.readouterr().out
    assert "Updated body." in output.read_text(encoding="utf-8")
    assert load_state("medium-queue") == initial_queue
    assert load_state("published")["tech:nixon-shock"]["medium_queued_at"] == history["tech:nixon-shock"]["medium_queued_at"]


def test_publish_skips_stale_source(source, capsys):
    text = source.read_text(encoding="utf-8")
    source.write_text(text.replace(date.today().isoformat(), (date.today() - timedelta(days=31)).isoformat()), encoding="utf-8")
    main(["--section", "tech"])
    assert "발행 0, skip 1, 큐 0" in capsys.readouterr().out
    assert not Path("engine/state").exists()
    assert not Path("sites").exists()
