# 결정 기록: Theo가 한 말과 그 해석

2026-12-03, orca PM 과 Theo 의 인터뷰(ouroboros `interview_20261203_071515`, 모호도 0.14 로 종료)와 그 앞뒤 대화에서 나온 결정이다.
왼쪽은 Theo가 쓴 말 그대로이고, 오른쪽은 PM이 그렇게 읽은 것이다. 해석이 틀렸다고 보이면 Theo에게 다시 묻는다. `docs/REQUEST.md` 와 어긋나면 이 표의 Theo 원문이 우선이다.

| # | 물은 것 | Theo 원문 | 해석(요청서 반영) |
|---|---|---|---|
| 0 | 처음 정한 방향(감자가 전달) | "Karpathy나 Sam Altman 사이트처럼 미니멀한 개인 사이트. 모든 글의 원본을 여기에 둔다." "한국어 글과 영어 글을 둘 다 올린다 … 번역본이 아니라 서로 다른 글" "한국어 글은 링크드인으로, 영어 글은 X로 알린다. 공유 미리보기(OG 태그)가 잘 나와야 한다." "자동화는 나중에 한다. 공개 게시는 Theo가 다 확인한 뒤 직접 한다." | 감자가 옮긴 말이다. 글 내용·톤은 감자, 개발은 PM 쪽 |
| 1 | 템플릿 후보 3개(AstroPaper, Hugo Bear Blog, Astro Micro) 중 | "2번으로 선택하고" | Hugo Bear Blog. PM 추천(AstroPaper)과 다르게 생김새를 고른 것이므로 미니멀한 모양을 지킨다 |
| 2 | 레포 공개 여부 | "레포는공개지" | 공개 레포 |
| 3 | 기존 blog 프로젝트의 발행 엔진·원본과의 관계 | "이건 별개야.기존 프로젝트랑 . 따로" | 기존 `lsmman/blog` 와 무관한 새 프로젝트. 기존 엔진·Jekyll·Medium 큐는 건드리지 않는다 |
| 4 | 새 공개 레포 + GitHub Pages / 기존 레포 site/ + Vercel / 새 레포 + Vercel | "1" | 새 공개 레포, GitHub Pages. Vercel 안 씀 |
| 5 | 주소(하위 경로 / 루트 / 도메인 먼저) | "Url 구매해보고 싶어" → "lsmman.com 좋은데" → "샀어" | 도메인 `lsmman.com` 을 Theo가 Cloudflare Registrar 에서 직접 구매(whois: 2026-12-03 등록, 네임서버 Cloudflare) |
| 6 | 앱과 같이 쓰기 | "lsmman.com/ainote 나 ainote.lsmman.com 이런 식으로 내 앱을 붙이면서도 블로그도 할 수 있나?" | 블로그는 루트, 앱은 나중에 서브도메인. 이번 범위 밖 |
| 7 | 첫 버전 완료 기준 | "1" | `https://lsmman.com` 에서 한국어·영어 목록과 샘플 글, 링크드인·X 미리보기를 Theo가 확인한 시점 |
| 8 | 공유 미리보기 그림 | "질문 5 . 1" | 사이트 공통 그림 1장을 워커가 만든다 |
| 9 | 사이트 제목과 레포 이름 | "6 . 1" | 제목 `Theo Lim`, 레포 `lsmman/lsmman.com` (**12-04 변경됨**: 제목은 #17) |
| 10 | 첫 화면 | "첫화면은 사용자의 크롬이나 위치 나와있는 걸 바탕ㅇ로 알아서 한국어나 영어버전으로 나오게 해야지" | 방문자에 맞춰 한국어판·영어판 자동 선택. PM이 낸 세 선택지에 없던 Theo 자신의 요구다. 가볍게 넘기지 않는다 |
| 11 | 자동 판단 방식(브라우저 언어만 / 위치까지 / 기억 안 함) | "8.1" | 브라우저 언어만 본다. 전환 링크를 두고 선택을 기억한다. 자동 이동은 `/` 에만 |
| 12 | 한글 글꼴(기본 / Pretendard / 명조) | "9.2" | Pretendard |
| 13 | 첫 버전 페이지 | "10.1" | About 1개와 RSS. About 내용은 임시 문구 |
| 14 | 누가 올리나 | "11.1" | 워커가 로컬에서 완성 → 스크린샷을 Theo가 봄 → OK 뒤 워커가 레포 생성·푸시·Pages 설정. DNS 는 Theo가 넣음 |
| 15 | 샘플 글 | "12.1" | 한국어 1편, 영어 1편을 워커가 짧게 쓰고 "샘플" 표시. 산업혁명 글 초안은 넣지 않음 |
| 16 | 예전 블로그 `lsmman.github.io` | "13.1" | 그대로 둔다. 링크도 안 건다 |
| 17 | 사이트 제목 변경 (2026-12-04, 첫 로컬 스크린샷을 보고) | "Theo lsmman lim 으로 해줘" | 제목 `Theo lsmman Lim`. 대소문자(Theo·Lim 대문자, lsmman 소문자)는 PM 해석이고 Theo에게 확인 중. `hugo.toml` 의 `title` 한 곳과 `static/images/og.png` 만 바꾸면 되게 해 두었다. 레포 이름은 그대로 (**12-04 변경됨**: 대소문자는 #18) |
| 18 | 제목 대소문자 (2026-12-04, l/I 비교 그림을 보고) | 3번 선택 | 제목 `Theo Lsmman Lim`. Pretendard 에서 소문자 l 이 대문자 I 처럼 보여("Theo Ismman Lim") 첫 글자를 대문자 L 로 바꿔 푼다. 글꼴 설정 cv05(꼬리 달린 l)는 쓰지 않는다. 도메인과 레포 이름 `lsmman.com` 은 소문자 그대로 |
| 19 | 레포 합치기 (2026-12-04, PM Home 채팅) | "lsmman.com 프로젝트는 별도로 만들었네..? 이거 blog로 합쳐주고 lsmman.com 프로젝트는 삭제해" → 범위를 묻자 "전부: 사이트를 lsmman/blog 레포의 site/ 로 옮기고 거기서 lsmman.com 서비스, 옛 레포·폴더는 삭제" | #3·#4 를 바꾼다. 사이트는 `lsmman/blog` 의 `site/` 에 두고, 그 레포의 GitHub Pages 로 `lsmman.com` 을 띄운다. Pages 는 레포당 하나라 `blog` 의 기존 Jekyll 배포(`.github/workflows/pages.yml`)는 끈다(파일은 남김). 옛 레포·폴더 삭제는 PM 이 이전 결과를 확인한 뒤에 한다 |

## 아직 안 정해진 것 (만들면서 정하지 말 것)

- 첫 화면 소개 한 줄과 About 내용: Theo가 감자와 나중에 정한다.
- 첫 독자가 누구인지.
- 글마다 다른 미리보기 그림, 자동 발행, 서브도메인 앱 연결.
- `www.lsmman.com` 을 어느 쪽으로 모을지는 Theo가 말한 적 없다. PM 기본안: `lsmman.com` 으로 모은다.

## PM이 확인한 사실 (2026-12-03)

- `lsmman.com`: Registrar Cloudflare, 생성 2026-12-03T08:26:24Z, 만료 2027-12-03, 네임서버 amir/bailey.ns.cloudflare.com.
- `lsmman/lsmman.github.io` 레포는 공개이고 `https://lsmman.github.io/` 가 200 으로 열린다(옛 Jekyll 블로그).
- `lsmman/lsmman.com` 레포가 이미 있는지는 확인하지 않았다. 4단계에서 만들기 전에 확인한다.
- Hugo 다국어와 Hugo Bear Blog 조합, 한글 렌더링은 아무도 실제로 돌려 보지 않았다.

## 출처: 옛 레포에서 옮겨 온 기록 (2026-12-04)

`lsmman/blog` 의 `site/` 는 `lsmman/lsmman.com` 의 `main`(891376c)을 `git subtree add --prefix=site` 로 가져온 것이다. 아래 6개 커밋은 해시 그대로 `lsmman/blog` 기록에 남아 있다(`git log -- site/` 로 보인다).

| 커밋 | 내용 |
|---|---|
| 3e41bb6 | docs: add README and initial planning doc |
| 6b404e8 | feat: first local version of lsmman.com on Hugo Bear Blog |
| 2240754 | feat: rename site title to "Theo lsmman Lim" |
| 9c97805 | feat: use "Theo Lsmman Lim" as site title |
| fb7fca2 | ci: deploy to GitHub Pages with Hugo; add root 404 page |
| 891376c | docs: update DNS guide and README for the live Pages setup |

옮기면서 바뀐 것: 테마 submodule 은 레포 루트 `.gitmodules` 의 `site/themes/hugo-bearblog`(같은 커밋 9538d34)로, 배포 워크플로는 `.github/workflows/site.yml` 로 옮겼다. 위 표 안의 "레포" 는 옮기기 전 `lsmman/lsmman.com` 을 뜻한다.
