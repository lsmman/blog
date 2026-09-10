"""Publish local Jekyll files and prepare a manual Medium queue."""

import argparse
from datetime import datetime, timezone
from pathlib import Path

from . import config
from .adapters import jekyll, medium
from .model import iter_sources
from .normalize import is_stale
from .state import load_state, save_state


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--section", choices=["tech", "asset", "all"], default="all")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    published = load_state("published")
    queue = load_state("medium-queue")
    sections = list(config.SITES) if args.section == "all" else [args.section]
    count = skipped = queued = 0
    for section in sections:
        for post in iter_sources(section):
            key = f"{section}:{post.slug}"
            previous = published.get(key, {})
            recorded = previous.get("jekyll_at")
            unchanged = recorded and post.path.stat().st_mtime <= datetime.fromisoformat(recorded).timestamp()
            if is_stale(post.front["date"], config.STALE_DAYS) or unchanged:
                skipped += 1
                continue
            timestamp = datetime.now(timezone.utc).isoformat()
            path, content = jekyll.render(post, config.SITES[section])
            if not args.dry_run:
                target = Path(path)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
            queued_at = previous.get("medium_queued_at")
            if key not in queue:
                queue[key] = medium.render(post, config.SITES[section])
                queued_at = timestamp
                queued += 1
            published[key] = {
                "jekyll_path": path, "jekyll_at": timestamp,
                "medium_queued_at": queued_at,
            }
            count += 1
            print(f"{'[dry-run] ' if args.dry_run else ''}{key} -> {path}")
    if not args.dry_run and count:
        save_state("medium-queue", queue)
        save_state("published", published)
    print(f"{'[dry-run] ' if args.dry_run else ''}발행 {count}, skip {skipped}, 큐 {queued}")


if __name__ == "__main__":
    main()
