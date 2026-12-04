# lsmman.com

Theo Lim 의 개인 사이트(사이트 제목 `Theo Lsmman Lim`). 글만 있는 미니멀한 사이트이고, Theo가 쓰는 모든 글의 원본을 여기에 둔다. 한국어 글과 영어 글을 따로 싣는다(번역본이 아니라 서로 다른 글).

Hugo 와 Hugo Bear Blog 테마로 만들고 GitHub Pages 로 `https://lsmman.com` 에 띄운다.

이 사이트는 `lsmman/blog` 레포의 `site/` 폴더다(2026-12-04 에 옛 레포 `lsmman/lsmman.com` 에서 옮겨 옴, [docs/DECISIONS.md](docs/DECISIONS.md) #19). 아래 경로는 모두 `site/` 기준이다. 예: `content/ko/blog/` 는 레포에서 `site/content/ko/blog/`.

- 개발 요청서: [docs/REQUEST.md](docs/REQUEST.md)
- 결정 기록(Theo가 한 말 그대로): [docs/DECISIONS.md](docs/DECISIONS.md)
- 템플릿 조사: [docs/research/template-candidates.md](docs/research/template-candidates.md)
- 글 올리기·공개: [docs/PUBLISHING.md](docs/PUBLISHING.md)
- DNS 설정값: [docs/DNS.md](docs/DNS.md)
- 화면 미리보기(스크린샷): [docs/preview/](docs/preview/)

## 글 올리는 법

**[docs/PUBLISHING.md](docs/PUBLISHING.md) 를 본다.** 초안 올리기 → 숨은 주소에서 확인 → 공개 날짜 정하기 → 자동 공개까지의 순서와 명령, 프런트매터 규칙, 검사, 되돌리기, 이미지가 거기 있다. 요약:

```sh
cd site
python3 tools/post.py new 초안.md --lang ko --slug my-post --description "..."   # 미리보기로 올리기, 숨은 주소 출력
python3 tools/post.py when ko/my-post "2026-12-10 09:00"                          # 공개 날짜(한국 시간)
python3 tools/post.py build                                                       # 워크플로와 같은 검사+빌드
# 커밋·푸시는 직접 한다. main 에 푸시하면 .github/workflows/site.yml 이 배포한다.
```

- 글 파일: 한국어 `content/ko/blog/<slug>.md`, 영어 `content/en/blog/<slug>-en.md`. 공개되면 `https://lsmman.com/ko/<slug>/`, `https://lsmman.com/en/<slug>/`.
- 레포가 공개라 초안도 GitHub 에서는 누구나 읽을 수 있다(PUBLISHING.md 맨 위).
- 워크플로는 `site/` 가 바뀐 푸시, 수동 실행, 매시 17분 예약 실행에 돈다. 진행: https://github.com/lsmman/blog/actions/workflows/site.yml . 배포된 커밋은 https://lsmman.com/build.txt , DNS 는 [docs/DNS.md](docs/DNS.md).

### 로컬에서 미리 보기

Hugo extended 0.160.1 이 필요하다(`brew install hugo`). 테마는 git submodule 이라 처음 받을 때 한 번 받아 둔다.

```sh
git submodule update --init      # 처음 한 번 (레포 루트 어디서든)
cd site                          # 이후 명령은 site/ 에서
python3 tools/post.py serve      # 지금 시각 기준(미리보기 글은 숨은 주소)으로 http://localhost:1313/
```

`hugo server` 를 바로 돌리면 `publish_at` 을 모르는 Hugo 가 모든 글을 공개 글처럼 보여 준다. 실제 사이트와 같게 보려면 `tools/post.py serve` 를 쓴다. `http://localhost:1313/` 는 브라우저 언어에 따라 `/ko/` 또는 `/en/` 으로 넘어간다.

## 구조 메모 (고치는 사람용)

- 테마: `themes/hugo-bearblog` (git submodule, 원본 그대로. 레포 루트 `.gitmodules` 에 `site/themes/hugo-bearblog` 로 등록). 테마 파일은 직접 고치지 않고 같은 이름의 파일을 `layouts/` 에 두어 덮어쓴다.
  - `layouts/partials/header.html`: 맨 위 `한국어 · English` 전환 링크
  - `layouts/partials/custom_head.html`: Pretendard, 한글 줄바꿈(`keep-all`)·글자 크기·폭, 언어 선택 기억 스크립트, `/` 의 자동 이동 스크립트
  - `layouts/partials/seo_tags.html`: OG·트위터 태그(절대 주소, 언어별 `og:locale`)
  - `layouts/_default/single.html`: 글 페이지. 미리보기 글이면 맨 위 노란 줄을 보이고 날짜를 숨긴다
  - `tools/post.py`: 글 올리기·검사·빌드 도구 ([docs/PUBLISHING.md](docs/PUBLISHING.md))
  - `layouts/index.html`: 언어별 첫 화면 = 소개 한 줄 + 글 목록
  - `layouts/_default/root.html` + `content/ko/_root.md`: 사이트 맨 앞 `/` (언어 고르는 페이지)
  - `layouts/index.rss.xml`: 언어별 RSS (`/ko/index.xml`, `/en/index.xml`), 글만 담는다
- 글꼴: `static/fonts/pretendard/` (Pretendard 1.3.9 가변 글꼴 dynamic subset, SIL OFL 1.1, `LICENSE.txt` 동봉). 페이지에 필요한 글자 조각만 내려받는다.
- 사이트 제목: `hugo.toml` 의 `title` 한 곳에서 바꾼다. 머리 제목, 브라우저 탭, `og:site_name`, 기본 `og:title`, RSS 제목, `/` 페이지가 모두 이 값을 읽는다.
- 공유 미리보기 공통 그림: `static/images/og.png` (1200x630, 사이트 제목을 Pretendard Bold 로 그림). 제목을 바꾸면 그림도 다시 그린다: `site/` 에서 `tools/og-image/og.js` 맨 위 주석의 명령을 실행하면 `hugo.toml` 의 제목을 읽어 다시 만든다.
- 첫 화면 소개 한 줄(`content/*/_index.md`)과 소개 페이지(`content/*/about.md`)는 임시 문구다. Theo가 정한 뒤 바꾼다.
