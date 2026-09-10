---
description: 기술 블로그 도메인 심층 시리즈를 리서치·집필한다 (outline → write)
argument-hint: outline <주제> | write <slug>
---

기술 블로그(장인정신)의 도메인 심층 해설을 만든다. 하나의 도메인을 역사→현재→미래로 파고드는 다국어 시리즈. 원본은 한글 정본 `_source/ko/tech/<slug>/`.

인자: `$ARGUMENTS`

## `outline <주제>`
1. `deep-research` 스킬 또는 WebSearch/WebFetch로 주제를 리서치한다. 출처를 교차 검증한다.
2. `_source/ko/tech/<slug>/_index.md`를 생성한다 (`draft: true`):
   - 프론트매터: `title`, `domain: <slug>`, `date`, `summary`(도메인 전체 3~6불릿), `tags`
   - 본문: 도메인 전체 요약 + **챕터 구성안**(각 챕터 제목·한 줄 요지) + 수집한 출처 목록
3. **여기서 멈춘다.** 사람이 챕터 구성을 승인/수정하도록 보고한다.

아웃라인이 글 품질의 대부분을 결정하므로 게이트를 둔다.

## `write <slug>`
1. `_source/ko/tech/<slug>/_index.md`의 승인된 챕터 목록을 읽는다.
2. 챕터별로 `NN-<chapter-slug>.md`를 쓴다. 병렬로 나눠도 된다. 각 챕터:
   - 프론트매터: `title`, `domain`, `date`, `weight: NN`, `lang: ko`, `summary`(3~6불릿), `tags`, `sources`
   - `draft: true` — 검수 전 배포 금지
   - 본문: 정확한 연도·수치. 주장에는 출처를 매칭한다.
3. 사실 검증 패스: 연도·수치·인명에 출처가 없으면 플래그해 보고한다.

## 발행
검수 후 사람이 `draft: false`로 바꾼다. 그다음 `python -m engine.publish --section tech` 로 Jekyll `_posts/`에 렌더하고, `translate` 커맨드로 영어본을 만든다.
