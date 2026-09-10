# 블로그 모노레포 — OSMU 발행 기반 설계

- 작성일: 2026-09-10
- 상태: 구현 착수
- 대체: `2026-07-15-craftsmanship-blog-design.md` (Hugo 기반 장인정신 스펙 — 본 문서로 흡수·폐기)

## 0. 결정 요약

- 장인정신 블로그 = 기술 블로그다 (별개 아님).
- 산출물은 **모노레포 1개** 안의 블로그 2개 + 공통 OSMU 엔진.
- 스택은 **전부 Jekyll (GitHub Pages)**. Hugo·PaperMod 폐기.
- 원본은 한글 단일 소스(`_source/ko`). 영어는 AI 번역 파생.
- OSMU 구조는 n8n 콘텐츠 배포 워크플로 패턴을 차용 (source → transform → channel adapter → publish). n8n을 런타임으로 쓰지 않고 로컬 스크립트 + AI 커맨드로 재현한다.
- 구현은 codex 서브에이전트에 위임 (3파일 이상 구현 기준 충족). 단, codex 샌드박스는 네트워크가 없으므로 웹 조사·스크래핑 검증은 메인 스레드가 한다.

## 1. 프로젝트

### A. 기술 블로그 (= 장인정신)
- 하나의 도메인을 역사→현재→미래로 파고드는 다국어 심층 해설.
- 채널: 한글 = GitHub Jekyll(자동 빌드), 영어 = Medium(반자동).
- 사이트명: ko 장인정신 / en Craftsmanship.

### B. 자산 블로그
- Jekyll. 사적 데이터 + 공개 분석글이 물리적으로 분리된다.
- 공개 분석글의 소스 2개:
  1. 내 포트폴리오 인사이트 (숫자는 사적, 인사이트만 공개)
  2. KCIF 리포트 크롤러 → 신규 감지 → 분석 초안 → 검수 → 발행

## 2. 레포 구조

```
blog/                         (repo root = /Users/lsmman/claude/blog)
  _source/
    ko/
      tech/<domain>/NN-*.md   기술블로그 원본 (정본)
      asset/*.md              자산 공개 분석글 원본 (정본)
    en/                       엔진이 생성한 영어 번역 (파생)
  engine/                     OSMU 발행 엔진
    translate.py              ko → en 번역
    adapters/
      jekyll.py               원본 → Jekyll 사이트 _posts/ 로 렌더
      medium.py               원본 → Medium 붙여넣기용 md/html (canonical 포함)
    publish.py                오케스트레이터 (source → transform → adapters)
  sites/
    tech-ko/                  Jekyll 사이트 (기술 한글)
    asset/                    Jekyll 사이트 (자산)
  crawlers/
    kcif/                     KCIF 크롤러 (아래 4장)
  broker-profiles/<name>.yaml 증권사 CSV 컬럼 매핑
  private/                    ★ .gitignore, 로컬 전용, 배포 파이프라인이 절대 안 봄
    imports/                  증권사 거래내역 CSV 원본
    holdings.yaml             import 스크립트가 갱신
    dashboard.html            로컬 file:// 대시보드
  scripts/import.py           증권사 CSV → holdings.yaml
  docs/superpowers/specs/     설계 문서
```

## 3. OSMU 엔진 (n8n 파이프라인 구조 차용)

n8n content-distribution 템플릿들이 수렴하는 5단계를 로컬 스크립트로 재현한다:

```
Trigger → Source Fetch → Normalize/Transform → Per-Channel Adapter(분기) → Publish/Queue → Log/Track
```

원칙 (n8n 리서치 확정):
1. **원본(source of truth)과 발행처 분리.** 원본 = git repo의 markdown + 표준 프론트매터. 각 채널 산출물은 파생.
2. **채널 어댑터는 순수 함수로 격리.** 입력 = 정규화된 글, 출력 = 채널 payload 또는 검수 큐 항목. 채널별 차이가 한 곳에 모인다.
3. **발행 이력 JSON으로 멱등성.** `engine/state/published.json`에 (글 ID, 채널, URL, timestamp) 기록 → 중복 발행 방지 + 검수 게이트.
4. **자동 발행보다 검수 큐.** 사람이 확인 후 발행. 자산 분석글은 사적 숫자 유출 여부 필수 확인.

### 파일
- `translate.py`: ko 정본 → `_source/en/`. 고유명사·수치 원문 대조.
- `normalize`(publish.py 내): 커스텀 컴포넌트 제거, **상대 이미지 경로 → 절대 URL(원본 도메인)**, N일 초과 글 skip.
- `adapters/jekyll.py`, `adapters/medium.py`: 채널별 순수 함수.
- `publish.py`: 오케스트레이터. 변경 감지 → normalize → 어댑터 분기 → publish/큐 → 이력 기록.

### 채널 어댑터 분기 체크리스트 (확정)

| 항목 | Jekyll(원본, 한글) | Medium(영어) |
|---|---|---|
| 포맷 | Markdown + Liquid 프론트매터 | Markdown/HTML |
| canonical | 자기 자신(원본) | 아래 주 참조 |
| 태그 | 프론트매터 자유 | 제한적, 매핑 |
| 이미지 | 상대경로 OK | **절대 URL 필수** |
| 발행 | 빌드/배포(자동) | **반자동(Import Story 큐)** |

**Medium canonical 주의 (핵심):** 에디터에 그냥 붙여넣으면 canonical이 누락된다. 방법 2가지 —
- (a) 영어 정본이 Medium이면(영어 Jekyll 없음) Medium이 원본 → canonical 이슈 없음, 붙여넣기 OK. 한글/영어는 언어가 달라 SEO 중복 아님.
- (b) 나중에 영어 Jekyll을 두면, Medium "Import Story"에 그 URL을 넣어야 canonical 자동 설정. 단순 붙여넣기 금지.
- 현재 설계는 (a). Medium 어댑터는 붙여넣기용 md + 제목/부제/태그/이미지절대URL을 산출하고, 검수 큐(`engine/state/medium-queue.json`)에 담는다.

### 확장 여지
어댑터를 순수 함수로 격리했으므로 Dev.to(`canonical_url` REST API), Hashnode(`originalArticleURL` GraphQL) 자동 발행 채널은 어댑터 추가만으로 붙는다. 지금은 안 만든다.

## 4. KCIF 크롤러 (crawlers/kcif)

조사로 확정된 사실 (2026-09-10):
- 목록: `GET https://www.kcif.or.kr/report/reportList?pg=<page>&pp=<perPage>` — 정적 HTML, 전체 약 850건, 기본 10건/페이지.
- 상세: `GET /annual/reportView?rpt_no=<id>&mn=<category>&pg=&pp=` — `rpt_no`가 리포트 고유 ID.
- 항목 필드: 분류(카테고리 경로/`mn` 코드), 제목+상세링크, 발행일(`YYYY.MM.DD`), 작성자(부서), 조회수, 태그, PDF(상세페이지 내부).
- 로그인 불필요 추정. rate limit은 보수적으로 (요청 간 지연, User-Agent 지정).

설계:
- `state.json`에 이미 처리한 `rpt_no` 집합 + 마지막 실행 시각 저장.
- 실행: 1페이지부터 목록 파싱 → 신규 `rpt_no`만 골라 → 상세 파싱(본문·PDF·메타) → 다운로드.
- 산출: `crawlers/kcif/data/<rpt_no>/`에 메타 JSON + PDF. 여기서 분석 커맨드가 읽어 `_source/ko/asset/` 초안 생성.
- 주기 실행: GitHub Actions cron (또는 로컬 cron). 신규 있으면 초안 PR/커밋.
- 스택: Python + requests + BeautifulSoup(lxml). robots/이용약관 존중, 저작권 있으므로 원문 전재 금지 — 요약·분석·출처링크만 공개.

## 5. 자산 사적 데이터 (private/)

- `private/`는 통째로 `.gitignore`. pre-commit 훅으로 `private/`가 staged면 커밋 거부.
- `scripts/import.py <csv>`: `broker-profiles/<name>.yaml` 컬럼 매핑으로 파싱 → `holdings.yaml` 갱신. 현재가는 무료 시세 API.
- `private/dashboard.html`: single-HTML, `file://`로 열어 `holdings.yaml` 읽고 차트. 백엔드·빌드·배포 없음 = 유출 경로 0.
- 첫 파서 프로필은 사용자가 실제 쓰는 증권사 1개 (미정 — 구현 중 확인).

## 6. 배포

- GitHub Actions: `sites/tech-ko`, `sites/asset` 각각 Jekyll 빌드 → GitHub Pages 배포.
- `private/`, `crawlers/*/data/`, `_site/`는 `.gitignore`.
- 영어(Medium)는 자동 배포 아님 — 엔진이 붙여넣기용 산출물만 만든다.

## 7. 범위 밖 / 나중
- Medium 공식 API 자동 발행 (토큰 발급 중단으로 불가)
- 증권사 API 실시간 연동 (CSV import로 시작)
- ja/zh 등 추가 언어 (ko/en 먼저)
- 다채널 확장(Dev.to, Hashnode 등) — 어댑터 추가로 가능하게 설계하되 지금은 안 만듦
