# AGENTS.md — lsmman/blog

> **lsmman.com 에 글을 올리거나 공개할 때는 반드시 [site/docs/PUBLISHING.md](site/docs/PUBLISHING.md) 를 먼저 읽고, 그 순서대로 한다.**
> 사람, 감자(글 담당 봇), PM, 다른 에이전트 모두 같다.

이 레포는 Theo(lsmman)의 글 모노레포다. `site/` 는 개인 사이트 https://lsmman.com (Hugo, 한국어·영어)이고, 이 레포의 GitHub Pages 는 이 사이트만 배포한다. 그 밖에 OSMU 발행 엔진(`engine/`), KCIF 크롤러(`crawlers/`), 원본 글(`_source/`), 배포가 꺼진 Jekyll 사이트(`sites/`)가 있다. 자세한 구성은 [README.md](README.md).

## 글 올리기 규칙 (lsmman.com)

- **공개 레포다.** 초안을 올리면 사이트에서는 숨은 주소로만 열려도, GitHub 에서는 본문과 숨은 주소 토큰을 누구나 읽을 수 있고 커밋 기록에 남는다.
- **Theo가 아직 확인하지 않은 초안(예: 산업혁명 글 `blog-who-got-rich`)은 Theo가 올리라고 한 뒤에만 올린다.**
- **공개 시각(`publish_at`)은 Theo가 정한다.** Theo가 정하지 않았으면 비워 둔다(미정 = 숨은 주소의 미리보기로만 남는다).
- 도구는 `site/tools/post.py` 다(`new`, `when`, `list`, `check`, `build`). **스크립트는 커밋·푸시를 하지 않는다.** 부르는 쪽이 `git add` → `git commit` → `git push origin main` 을 직접 한다.
- 푸시 전에 `cd site && python3 tools/post.py build` 가 통과해야 한다(워크플로도 같은 검사를 하고, 실패하면 배포하지 않는다).
