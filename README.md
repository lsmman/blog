# blog — OSMU 블로그 모노레포

한글 단일 원본을 여러 채널로 발행하는(One Source Multi Use) 블로그 기반.

## 구성

- **기술 블로그 (장인정신 / Craftsmanship)** — 도메인 심층 해설, 다국어.
  한글은 GitHub Jekyll, 영어는 Medium(반자동).
- **자산 블로그** — Jekyll. 사적 포트폴리오(로컬 전용)와 공개 분석글 분리.
  공개 분석 소스: 내 포트폴리오 인사이트 + KCIF 리포트 크롤러.
- **OSMU 엔진** — 원본 → normalize → 채널 어댑터 → 발행/검수 큐 → 이력 기록.

## lsmman.com (site/)

`site/` 는 Theo 개인 사이트 https://lsmman.com 이다(Hugo + Bear Blog, 한국어·영어). 이 레포의 GitHub Pages 는 이 사이트 하나만 배포한다: `.github/workflows/site.yml`. **글 올리기·공개 절차: [site/docs/PUBLISHING.md](site/docs/PUBLISHING.md)** (에이전트용 요약은 [AGENTS.md](AGENTS.md)). 사이트 구조는 [site/README.md](site/README.md).

**기존 Jekyll 배포는 꺼져 있다 (2026-12-04).** Pages 는 레포당 하나라 lsmman.com 에 자리를 넘겼다. `.github/workflows/pages.yml`(sites/tech-ko, sites/asset 빌드·배포)에서 push 트리거를 지우고 배포 job 에 `if: false` 를 넣었다. 수동 실행(workflow_dispatch)해도 job 은 건너뛴다. `sites/` 파일은 그대로 있다. 다시 켜면 lsmman.com 이 Jekyll 사이트로 덮이므로, 살리려면 다른 레포의 Pages 로 옮겨야 한다.

## 레이아웃

```
_source/ko/     원본(정본) markdown        _source/en/  번역 파생
engine/         OSMU 발행 엔진 + 어댑터
site/           lsmman.com (Hugo) — GitHub Pages 배포 대상
sites/          Jekyll 사이트 (tech-ko, asset) — Pages 배포 꺼짐
crawlers/kcif/  KCIF 리포트 크롤러
broker-profiles/ 증권사 CSV 컬럼 매핑
private/        ★ 사적 데이터 (gitignore, 배포 금지)
scripts/        증권사 CSV import 등
docs/           설계 문서
```

설계: [docs/superpowers/specs/2026-09-10-blog-monorepo-design.md](docs/superpowers/specs/2026-09-10-blog-monorepo-design.md)
