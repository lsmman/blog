# KCIF 리포트 크롤러

국제금융센터(KCIF) 리포트 목록에서 신규 리포트를 감지해 메타데이터를 수집한다.
수집물이 자산 분석글 초안의 재료가 된다.

## 조사로 확정된 구조 (2026-09-10)
- 목록: `GET https://www.kcif.or.kr/report/reportList?pg=<page>&pp=<perPage>` — 정적 HTML.
- 항목은 `ul.page_list > li`. 카테고리마다 상세경로가 다르다:
  `/annual/reportView`, `/finance/financeView`, `/economy/economyView`, `/chart/financeView`.
  공통은 `?rpt_no=` 쿼리 → **`rpt_no`가 고유 ID(신규 감지 키)**.
- 필드: 분류(`h5.tit_bar`), 제목/상세링크(`div.tit_box a`), 조회수(`p.views`),
  작성자·발행일(`div.txt_wrap > span`), 태그(`div.tag_wrap`), 첨부(`button.preview` filePreview).

## 사용
```sh
pip install -r requirements.txt

# 신규만 출력 (저장 안 함)
python -m crawlers.kcif.crawler --list-new --pages 1

# 신규 감지 → data/<rpt_no>.json 저장 + state 갱신
python -m crawlers.kcif.crawler --pages 2 --per-page 30
```
저장소 루트에서 실행한다 (`crawlers.kcif.crawler` 패키지 경로).

## 상태·산출
- `state.json` — 처리한 `rpt_no` 집합 + 마지막 실행 시각. (gitignore)
- `data/<rpt_no>.json` — 리포트 메타데이터. (gitignore)

## 미구현 (TODO)
- **PDF 다운로드**: 목록은 `filePreview(암호화키…, 'pdf', 파일명, …)` 만 노출.
  실제 다운로드 엔드포인트는 공통 JS의 `filePreview` 정의를 역설계해야 한다.
  현재는 `pdf_filename`과 `pdf_args`(암호화 파라미터)만 캡처해 둔다.
- 주기 실행(GitHub Actions cron) → 신규 있으면 분석 초안 생성 커맨드 연결.

## 주의
- 리포트 원문은 저작권이 있다. 공개 블로그에는 **원문 전재 금지** — 요약·분석·출처 링크만.
- 요청 간 지연(기본 1s)과 User-Agent 지정으로 서버 부담을 줄인다.
