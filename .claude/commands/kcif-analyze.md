---
description: KCIF 신규 리포트를 감지해 자산 분석글 초안을 만든다
argument-hint: [--pages N] | <rpt_no>
---

국제금융센터(KCIF) 리포트를 읽고 자산 블로그 공개 분석글 초안을 쓴다. 원본은 한글 정본 `_source/ko/asset/`.

인자: `$ARGUMENTS`

## 절차
1. **신규 감지**: `python -m crawlers.kcif.crawler --pages <N|1> --per-page 30` 실행 → 신규 리포트를 `crawlers/kcif/data/<rpt_no>.json`에 저장. 특정 리포트만 원하면 인자로 `<rpt_no>` 지정.
2. 각 신규 리포트의 메타(`data/<rpt_no>.json`)를 읽는다. 제목·분류·발행일·태그·상세 URL·PDF 파일명.
   - 원문 본문/PDF가 필요하면 `view_url`을 WebFetch로 열어 요지를 파악한다. (PDF 직접 다운로드는 아직 미구현)
3. 리포트별로 `_source/ko/asset/<date>-<slug>.md` 초안을 쓴다 (`draft: true`):
   - 프론트매터: `title`, `date`, `lang: ko`, `summary`(3~6불릿), `tags`, `sources`(KCIF 원문 URL 필수)
   - 본문: **원문 전재 금지.** 핵심 요약 + 내 해석·시사점 + 시장 맥락. 저작권 존중, 출처 명시.
4. 작성한 초안 목록과 각 출처 URL을 보고한다.

## 규칙
- KCIF 리포트는 저작권이 있다. 요약·분석·인용(짧게)·출처링크만. 통짜 복사 금지.
- 내 포트폴리오와 연결되는 시사점이 있으면 언급하되, `private/`의 구체 수치는 공개 초안에 넣지 않는다.

## 발행
검수 후 `draft: false` → `python -m engine.publish --section asset`.
