# 글 올리기와 공개 (lsmman.com)

> ## ⚠️ 먼저 읽기: 초안도 GitHub 에서는 누구나 읽을 수 있다
>
> 이 사이트의 원본 레포 `lsmman/blog` 는 **공개 레포**다. 초안을 올리면 사이트에서는 숨은 주소로만 열리고 목록·RSS·검색에는 안 나오지만, **GitHub 의 `site/content/` 폴더에서는 초안 본문과 숨은 주소 토큰(`preview_token`)을 누구나 읽을 수 있다.** 커밋 기록에도 남아서, 나중에 지워도 예전 커밋에서 볼 수 있다.
>
> 그러니 남이 미리 보면 곤란한 글(발표 전 소식, 확인 안 된 사실, 남의 개인 정보)은 이 흐름으로 올리지 않는다. 숨은 주소는 "목록에 안 나온다"는 뜻이지 "비밀"이 아니다.

감자(글 담당 봇), PM, Theo가 읽는 문서다. 명령은 모두 레포의 `site/` 폴더에서 실행한다(`cd site`). Python 3.10 이상과 Hugo extended 0.160.1 이 필요하다.

## 한눈에 보기

```
1. 초안 올리기      python3 tools/post.py new 초안.md --lang ko --slug my-post --description "..."
                    → 커밋·푸시 → 몇 분 뒤 숨은 주소가 열린다
2. 숨은 주소 받기    명령이 출력한 https://lsmman.com/preview/<토큰>/
3. Theo 확인        숨은 주소를 열어 보고, 링크드인 Post Inspector·X 에 넣어 미리보기도 본다
4. 공개 날짜 정하기  python3 tools/post.py when ko/my-post "2026-12-10 09:00"
                    → 커밋·푸시
5. 자동 공개        그 시각이 지난 뒤 첫 빌드(매시 17분 예약 실행)에서 https://lsmman.com/ko/my-post/ 로 나온다
```

스크립트는 커밋·푸시를 하지 않는다. 부르는 쪽(감자·PM)이 직접 한다.

## 글의 세 상태

상태는 프런트매터의 `publish_at` 하나로 정해진다. 빌드할 때마다 그 순간의 한국 시간과 비교한다.

| 상태 | 조건 | 어디서 보이나 |
|---|---|---|
| 미리보기 | `publish_at` 이 비었거나(미정) 아직 안 온 시각 | 숨은 주소 `https://lsmman.com/preview/<preview_token>/` 에서만. `/ko/`·`/en/` 목록, RSS, sitemap 에 없다. 페이지에 `noindex` 가 붙고, 맨 위에 "미리보기입니다. 공개 예정: <날짜 또는 미정>" 줄이 보인다. 공유 태그(og)는 그대로 나와서 링크드인·X 미리보기를 이 주소로 시험할 수 있다 |
| 공개 | `publish_at` 시각이 지남 | 정식 주소 `https://lsmman.com/ko/<slug>/` (영어는 `/en/<slug>/`). 목록·RSS·sitemap 에 들어간다. **숨은 주소는 정식 주소로 넘어간다**(바로 이동하는 작은 페이지가 남는다. 이미 공유한 미리보기 링크가 깨지지 않게 하려는 것) |
| 올리지 않음 | 레포에 파일이 없음 | 어디에도 없다. 이 흐름의 대상이 아니다 |

## 프런트매터 규칙

```markdown
---
title: "글 제목"
slug: "my-post"
description: "공유 미리보기와 검색 결과에 나오는 한두 문장. 100자 이상이면 링크드인이 경고하지 않는다."
publish_at: "2026-12-10 09:00"
preview_token: "3f9a1c0b7d2e4a6f8b10"
---

본문은 여기부터 Markdown.
```

| 항목 | 필수 | 규칙 |
|---|---|---|
| `title` | 예 | 글 제목. 60자를 넘으면 경고(미리보기에서 잘릴 수 있음) |
| `slug` | 예 | 정식 주소의 마지막 부분. 영문 소문자·숫자·하이픈만. 같은 언어 안에서 겹치면 안 된다 |
| `description` | 예 | 미리보기 설명. 100자 미만이면 경고(배포는 됨) |
| `publish_at` | 예(비워도 됨) | 공개 시각. **형식 `YYYY-MM-DD HH:MM`, 한국 시간(Asia/Seoul, UTC+9), 24시간제.** 비우면(`""`) 미정 = 미리보기로만 남는다 |
| `preview_token` | 예 | 숨은 주소 토큰. 영문 소문자·숫자 12자 이상. `new` 명령이 무작위 20자로 만든다. 다른 글과 겹치면 안 된다. 바꾸면 예전 숨은 주소는 사라진다 |
| `images` | 선택 | 이 글만 다른 미리보기 그림: `images: ["images/파일.png"]` (1200x630 권장) |

쓰지 않는 항목: `date`, `publishDate`, `draft`, `url`, `aliases`, `build`, `sitemap`, `lastmod`, `expiryDate`. 빌드할 때 도구가 채우는 값이라 직접 쓰면 검사에서 막힌다.

### 왜 Hugo 의 publishDate 가 아니라 publish_at 인가

Hugo 의 `publishDate` 는 날짜가 미래인 글을 **아예 만들지 않는다**(`--buildFuture` 를 켜면 반대로 목록과 정식 주소에 그대로 나온다). 우리가 원하는 "미래 글은 숨은 주소에만, 날짜가 지나면 정식 주소와 목록에"는 시각에 따라 글의 주소와 목록 포함 여부가 바뀌어야 하는데, 프런트매터는 고정된 글이라 그걸 적을 수 없다. 그래서 빌드 때마다 `tools/post.py build` 가 `content/` 를 `.stage/` 로 복사하고, 그 시각 기준으로 글마다 Hugo 용 값(`url: /preview/<토큰>/`, `build.list: never`, `sitemap.disable`, `date`)을 덧붙인 뒤 Hugo 가 `.stage/` 를 빌드한다. 원본 파일은 바뀌지 않는다. 이름을 Hugo 의 것과 다르게(`publish_at`) 둔 것은 두 규칙이 섞여 헷갈리지 않게 하려는 것이다.

## 단계별 명령

모두 `site/` 에서 실행한다.

### 1. 초안 올리기

초안은 프런트매터가 없는 그냥 Markdown 이어도 된다. 첫 줄이 `# 제목` 이면 그것을 제목으로 쓰고 본문에서 뺀다.

```sh
python3 tools/post.py new ~/drafts/초안.md --lang ko --slug my-post \
  --description "링크드인·X 미리보기에 나올 설명 한두 문장"
# 영어 글: --lang en (파일은 content/en/blog/<slug>-en.md 로 만들어진다)
# 제목을 따로 주려면 --title "...", 날짜까지 한 번에 정하려면 --publish-at "2026-12-10 09:00"
```

- 파일이 `content/ko/blog/<slug>.md` (영어는 `content/en/blog/<slug>-en.md`)에 생기고, 숨은 주소를 출력한다.
- 이미 같은 파일이 있거나 검사에 걸리면 아무것도 만들지 않고 이유를 말한다.
- 그다음 직접:

```sh
git add content/ko/blog/my-post.md
git commit -m "draft: my-post"
git push origin main
```

푸시하면 GitHub Actions 가 돈다(보통 1~2분). 진행: https://github.com/lsmman/blog/actions/workflows/site.yml

### 2. 숨은 주소 받기

`new` 가 출력한 `https://lsmman.com/preview/<토큰>/` 이다. 잊었으면:

```sh
python3 tools/post.py list
```

모든 글의 상태와 주소를 보여 준다.

### 3. Theo 확인

숨은 주소를 Theo에게 보낸다. 페이지 맨 위 노란 줄("미리보기입니다. 공개 예정: …")로 미리보기임을 알 수 있다. 공유 미리보기는 숨은 주소를 그대로 넣어 본다.

- 링크드인: https://www.linkedin.com/post-inspector/
- X: 글 작성 창에 주소를 붙여 넣으면 카드가 보인다(올리지 않고 지운다)

고칠 것이 있으면 파일을 고쳐 다시 커밋·푸시한다. 숨은 주소는 그대로다.

### 4. 공개 날짜 정하기

```sh
python3 tools/post.py when ko/my-post "2026-12-10 09:00"    # 한국 시간
python3 tools/post.py when ko/my-post now                   # 지금 바로(다음 빌드에서 공개)
python3 tools/post.py when content/en/blog/my-post-en.md "2026-12-10 21:00"   # 파일 경로로 지정해도 된다
```

그다음 커밋·푸시. `now` 로 정하고 푸시하면 그 푸시의 빌드에서 바로 공개된다.

### 5. 자동 공개

워크플로(`.github/workflows/site.yml`)가 **매시 17분(UTC 기준 cron `17 * * * *`, 한국 시간도 매시 17분)** 에 예약 실행된다. 그때 `publish_at` 이 지난 글은 공개 상태로 빌드되어 배포된다. 바뀐 것이 없으면 빌드만 하고 배포는 건너뛴다(빌드 결과의 해시 `public/site-hash.txt` 를 사이트에 올라가 있는 `https://lsmman.com/site-hash.txt` 와 비교한다).

**언제 실제로 나오나:** `publish_at` 이 지난 뒤 첫 예약 실행 + 빌드·배포 1~2분. 예를 들어 `09:00` 으로 정하면 보통 09:17 실행에서 09:19 쯤 나온다. 다만:

- GitHub 은 예약 실행을 **늦게 시작하거나 건너뛸 수 있다**고 문서에 적어 두었다(특히 정각 근처처럼 사람들이 많이 몰리는 시간). 그래서 정각이 아닌 17분에 돌린다. 2026-12-04 시험 실행에서 관찰한 지연은 아래 "관찰 기록"에 있다. 한 번 건너뛰면 다음 시각까지 최대 1시간 더 늦어진다. **공개 시각이 분 단위로 중요하면** 그 시각에 `when ... now` 로 바꿔 푸시하거나, Actions 화면에서 "Run workflow" 로 수동 실행한다.
- 레포에 60일 동안 아무 활동이 없으면 GitHub 이 예약 실행을 자동으로 끈다(공개 레포 규칙). 그러면 Actions 화면에 경고가 뜨고, "Enable workflow" 로 다시 켠다.

## 검사

`build` 는 배포 전에 아래를 검사하고, 오류가 하나라도 있으면 실패해서 배포하지 않는다(사이트는 직전 상태 그대로). 로컬에서도 같은 명령이다.

```sh
python3 tools/post.py check     # 프런트매터 검사만 (빠름)
python3 tools/post.py build     # 검사 + Hugo 빌드 + 링크 검사 (워크플로와 같은 명령)
python3 tools/post.py serve     # 지금 시각 기준으로 로컬 미리보기 (http://localhost:1313/)
python3 tools/post.py build --now "2026-12-10 09:00"   # 그 시각이라면 어떻게 나오는지 시험
```

| 메시지에 나오는 것 | 종류 | 고치는 법 |
|---|---|---|
| 제목(title)이 없습니다 / 설명(description)이 없습니다 | 오류 | 프런트매터에 넣는다 |
| 공개 날짜 '…' 의 형식이 틀렸습니다 | 오류 | `"2026-12-10 09:00"` 형식으로. 미정이면 `""` |
| 'date' 는 … 직접 쓰지 않습니다 | 오류 | 그 줄을 지운다. 날짜는 `publish_at` 하나로 |
| 한국어 글과 영어 글의 파일 이름이 같습니다 | 오류 | 영어 파일 이름을 `<이름>-en.md` 로 바꾼다(`git mv`). Hugo 가 같은 이름을 번역본으로 묶기 때문 |
| slug '…' 를 … 도 씁니다 | 오류 | 한쪽 slug 를 바꾼다 |
| preview_token … 숨은 주소가 겹칩니다 / 비었거나 틀렸습니다 | 오류 | 메시지에 나온 새 값으로 바꾼다 |
| 본문 링크 '…' 가 가리키는 … 가 사이트에 없습니다 | 오류 | 주소를 고친다. 아직 공개 전인 글로 가는 링크라면 그 글이 공개된 뒤 넣는다. 사이트 안 링크는 `/ko/sample/` 처럼 `/` 로 시작하는 주소로 쓴다(`../` 같은 상대 주소는 미리보기 주소에서 다르게 풀린다) |
| hugo 빌드가 실패했습니다 | 오류 | 바로 위 hugo 출력의 `WARN`/`ERROR` 줄에 파일이 나온다. 경고도 실패로 친다(`--panicOnWarning`) |
| 설명이 N자입니다(100자 미만) | 경고 | 배포는 된다. 링크드인이 경고하니 늘리는 것을 권한다 |
| 제목이 N자로 깁니다 | 경고 | 배포는 된다 |

워크플로가 실패하면 Actions 실행 화면의 "Check posts and build" 단계 로그에 위 메시지가 그대로 나온다.

## 공개를 되돌리는 법

| 하고 싶은 것 | 명령 | 결과 |
|---|---|---|
| 공개한 글을 다시 미리보기로 | `python3 tools/post.py when ko/my-post 미정` → 커밋·푸시 | 정식 주소는 404, 목록·RSS 에서 빠지고, 숨은 주소가 다시 미리보기로 열린다 |
| 아예 내리기 | `git rm content/ko/blog/my-post.md` → 커밋·푸시 | 정식·숨은 주소 모두 404 |
| 예약을 미루기 | `python3 tools/post.py when ko/my-post "2026-12-11 09:00"` → 커밋·푸시 | 새 시각까지 미리보기 |

주의: 이미 RSS 로 가져간 구독기나 링크드인·X 에 올린 글, 검색 엔진에 남은 사본은 되돌릴 수 없다. 레포 기록에도 남는다.

## 이미지 넣는 법

1. 그림 파일을 `static/images/` 에 넣는다. 이름은 글 slug 로 시작하게: `static/images/my-post-diagram.png`.
2. 본문에서 `/` 로 시작하는 주소로 부른다:

   ```markdown
   ![그림 설명](/images/my-post-diagram.png)
   ```

3. 이 글만 다른 공유 미리보기 그림을 쓰려면 프런트매터에 `images: ["images/my-post-og.png"]` (1200x630).
4. 이미지도 공개 레포에 올라가고, 글이 미리보기여도 `https://lsmman.com/images/…` 주소로 누구나 열 수 있다.

링크 검사가 이미지 주소도 본다. 파일 이름이 틀리면 빌드가 멈춘다.

## 관찰 기록

2026-12-04 실사이트 시험(시험 글 2편, 시험 뒤 지움):

- 미리보기: 숨은 주소 200, 노란 줄, `noindex`, og 태그 정상. `/ko/`·`/en/` 목록, RSS, sitemap 에 없음. 정식 주소 404.
- 예약 공개: `publish_at "2026-12-04 12:10"` 글이 시각이 지난 뒤 빌드(수동 실행)에서 `/ko/zz-flow-test/` 200, 목록·RSS·sitemap 에 들어가고, 숨은 주소는 정식 주소로 이동.
- 검사 실패: 별도 브랜치에서 일부러 틀린 글로 실행하니 build 실패, deploy 건너뜀, 사이트 그대로.
- **예약 실행(schedule)은 이날 한 번도 돌지 않았다.** 워크플로를 03:01 UTC 에 넣었는데 03:17, 04:17, 05:17 UTC 실행이 모두 없었다(2시간 40분 관찰). GitHub 은 새로 넣은 cron 이 처음 돌기까지 늦을 수 있고 부하가 크면 건너뛴다고 한다. 그래서 **아직 예약 실행으로 공개된 적은 없다.** 확인하려면 Actions 화면에서 이벤트가 `schedule` 인 실행이 생겼는지 본다. 생기지 않으면 공개 시각에 `when … now` 로 푸시하거나 "Run workflow" 로 수동 실행한다.
- 빌드 결과는 기계와 상관없이 같다(로컬과 GitHub 의 site-hash 가 같았다). 그래서 바뀐 것이 없는 예약 실행은 배포를 건너뛴다. 이 건너뛰기도 예약 실행이 돌지 않아 실제로는 아직 못 봤다.

## 고치는 사람용

- 도구: `tools/post.py` (Python 표준 라이브러리만), 테스트: `tools/test_post.py` (`python3 -m pytest tools -q`, 워크플로에서도 빌드 전에 돈다).
- 미리보기 표시: `layouts/_default/single.html`(노란 줄, 날짜 숨김), `layouts/partials/custom_head.html`(`noindex`), `layouts/partials/seo_tags.html`(미리보기에는 `article:published_time` 을 넣지 않음). 모두 `preview_mode` 값으로 켠다.
- 공개된 글의 숨은 주소 이동 페이지는 Hugo `aliases` 가 아니라 `tools/post.py` 가 빌드 뒤 `public/preview/<토큰>/index.html` 로 직접 쓴다. 이 다국어 사이트에서 Hugo alias 는 `/ko/`·`/en/` 이 앞에 붙기 때문이다.
- `.stage/` 는 빌드할 때마다 새로 만드는 작업 폴더다(git 에 안 올라감).
