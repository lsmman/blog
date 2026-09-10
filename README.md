# blog — OSMU 블로그 모노레포

한글 단일 원본을 여러 채널로 발행하는(One Source Multi Use) 블로그 기반.

## 구성

- **기술 블로그 (장인정신 / Craftsmanship)** — 도메인 심층 해설, 다국어.
  한글은 GitHub Jekyll, 영어는 Medium(반자동).
- **자산 블로그** — Jekyll. 사적 포트폴리오(로컬 전용)와 공개 분석글 분리.
  공개 분석 소스: 내 포트폴리오 인사이트 + KCIF 리포트 크롤러.
- **OSMU 엔진** — 원본 → normalize → 채널 어댑터 → 발행/검수 큐 → 이력 기록.

## 레이아웃

```
_source/ko/     원본(정본) markdown        _source/en/  번역 파생
engine/         OSMU 발행 엔진 + 어댑터
sites/          Jekyll 사이트 (tech-ko, asset)
crawlers/kcif/  KCIF 리포트 크롤러
broker-profiles/ 증권사 CSV 컬럼 매핑
private/        ★ 사적 데이터 (gitignore, 배포 금지)
scripts/        증권사 CSV import 등
docs/           설계 문서
```

설계: [docs/superpowers/specs/2026-09-10-blog-monorepo-design.md](docs/superpowers/specs/2026-09-10-blog-monorepo-design.md)
