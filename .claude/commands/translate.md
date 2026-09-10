---
description: 한글 정본을 영어로 번역해 _source/en 에 만든다 (Medium용)
argument-hint: <source-path> | --section tech|asset
---

한글 정본(`_source/ko/**`)을 영어로 번역해 `_source/en/**`에 파생본을 만든다. 영어 채널은 Medium(반자동). 번역은 결정적 스크립트가 못 하므로 이 커맨드(Claude)가 담당한다.

인자: `$ARGUMENTS` (파일 경로 하나, 또는 `--section`으로 섹션 전체)

## 절차
1. 대상 한글 원본을 읽는다. `draft: false`(검수 완료)만 번역한다. draft면 건너뛰고 알린다.
2. 영어로 번역해 `_source/en/<원본과 동일 상대경로>`에 쓴다:
   - 프론트매터 유지·번역: `title`(영문), `summary`(영문 불릿), `tags`(영문/매핑), `date`, `lang: en`
   - `translationKey`를 한글 원본과 영어본에 동일하게 부여(예: `<section>-<slug>`)해 상호 연결.
   - 고유명사·연도·수치는 원문과 대조해 그대로 유지한다. 의역보다 정확성.
3. 자연스러운 영어 기술 문체. 기계 번역투 지양.
4. 번역한 파일 목록과 `translationKey`를 보고한다.

## 발행 (Medium 반자동)
`python -m engine.publish --section <sec>` 실행 시 `adapters/medium.py`가 `_source/en`을 붙여넣기용 md + 태그·이미지절대URL로 만들어 `engine/state/medium-queue.json`에 담는다. 사람이 Medium 에디터에 붙여넣어 발행한다.

- 영어 정본이 Medium이면(영어 Jekyll 없음) canonical 이슈 없음 — 붙여넣기 OK.
- 나중에 영어 Jekyll을 두면 Medium "Import Story"에 그 URL을 넣어야 canonical이 자동 설정된다. 단순 붙여넣기 금지.
