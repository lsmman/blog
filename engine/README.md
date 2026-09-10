# OSMU 발행 엔진

n8n content-distribution 5단계를 로컬 스크립트로 재현.

```
Trigger → Source Fetch → Normalize → Per-Channel Adapter(분기) → Publish/Queue → Log
```

## 원칙
1. 원본(source of truth)과 발행처 분리 — 원본 = `_source/ko/**` markdown + 표준 프론트매터.
2. 채널 어댑터는 순수 함수 — 입력=정규화된 글, 출력=채널 payload 또는 검수 큐 항목.
3. 발행 이력 JSON(`state/published.json`)으로 멱등성 — 중복 발행 방지.
4. 자동 발행보다 검수 큐 — 사람이 확인 후 발행. 자산글은 사적 숫자 유출 확인 필수.

## 실행

Python 3.11 이상과 루트 `requirements.txt`의 PyYAML을 사용한다. 저장소 루트에서 실행한다.

```sh
python -m engine.publish --section tech --dry-run
python -m engine.publish --section all
python -m pytest tests/test_engine.py
```

테스트에는 별도로 pytest가 필요하다. 엔진은 네트워크·LLM 호출을 하지 않는다.
dry-run은 출력과 건수만 보여 주며 파일과 상태를 쓰지 않는다.
30일을 초과한 원본과 마지막 Jekyll 발행 시각 이후 수정되지 않은 원본은 건너뛴다.
`published.json`과 `medium-queue.json`은 `section:slug`를 키로 쓰는 JSON 객체다.
원본 수정 시 Jekyll은 다시 생성하고, 이미 존재하는 Medium 큐 항목은 유지한다.
기본 canonical은 현재 Jekyll permalink에 맞춘 `site.base_url/slug/`이며,
원본의 canonical이 있으면 Medium 큐에서 우선 사용한다.
Medium 태그는 ASCII 영숫자만 남기고 소문자화·중복 제거 후 최대 5개를 사용한다.
한국어만 있는 태그는 변환 결과가 비어 제외된다. 번역은 별도 Claude 커맨드가 담당한다.

## 파일
- `translate.py` — 향후 별도 구현: ko 정본 → `_source/en/`. 고유명사·수치 원문 대조.
- `publish.py` — 오케스트레이터. 변경 감지 → normalize → 어댑터 분기 → publish/큐 → 이력 기록.
  - normalize: 커스텀 컴포넌트 제거, 상대 이미지 경로 → 절대 URL, N일 초과 skip.
- `adapters/jekyll.py` — 원본 → `sites/<site>/_posts/` 로 렌더 (Liquid 프론트매터).
- `adapters/medium.py` — 붙여넣기용 md + 제목/부제/태그/이미지절대URL 산출 → `state/medium-queue.json`.

## Medium 주의
붙여넣기 시 canonical 누락. 영어 정본이 Medium이면 이슈 없음(붙여넣기 OK). 나중에 영어 Jekyll을 두면 Medium "Import Story"에 그 URL을 넣어야 canonical 자동 설정.

## 확장
어댑터가 순수 함수라 Dev.to(`canonical_url` REST), Hashnode(`originalArticleURL` GraphQL) 자동 채널은 어댑터 추가만으로 붙는다. 지금은 안 만듦.
