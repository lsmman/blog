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

## 파일 (구현 예정)
- `translate.py` — ko 정본 → `_source/en/`. 고유명사·수치 원문 대조.
- `publish.py` — 오케스트레이터. 변경 감지 → normalize → 어댑터 분기 → publish/큐 → 이력 기록.
  - normalize: 커스텀 컴포넌트 제거, 상대 이미지 경로 → 절대 URL, N일 초과 skip.
- `adapters/jekyll.py` — 원본 → `sites/<site>/_posts/` 로 렌더 (Liquid 프론트매터).
- `adapters/medium.py` — 붙여넣기용 md + 제목/부제/태그/이미지절대URL 산출 → `state/medium-queue.json`.

## Medium 주의
붙여넣기 시 canonical 누락. 영어 정본이 Medium이면 이슈 없음(붙여넣기 OK). 나중에 영어 Jekyll을 두면 Medium "Import Story"에 그 URL을 넣어야 canonical 자동 설정.

## 확장
어댑터가 순수 함수라 Dev.to(`canonical_url` REST), Hashnode(`originalArticleURL` GraphQL) 자동 채널은 어댑터 추가만으로 붙는다. 지금은 안 만듦.
