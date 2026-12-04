# lsmman.com DNS 설정 (요청서 7절 5단계)

Theo가 Cloudflare 대시보드에 직접 넣는다. 워커는 Cloudflare 에 들어가지 않는다.

## 레포 이전 (2026-12-04)

사이트를 `lsmman/blog` 의 `site/` 로 옮기면서 Pages 사용자 도메인 `lsmman.com` 도 `lsmman/lsmman.com` 레포에서 `lsmman/blog` 레포로 옮겼다. Cloudflare DNS 레코드는 하나도 바꾸지 않았다(A·AAAA·`www` CNAME 은 레포가 아니라 계정 `lsmman.github.io` 를 가리키므로 그대로 쓴다). 지금 Pages 설정은 `gh api repos/lsmman/blog/pages` 로 본다. 워크플로는 `.github/workflows/site.yml`.

전환 기록(2026-12-04, UTC): 02:47:22 옛 레포 `cname` 제거(`PUT /repos/lsmman/lsmman.com/pages cname=null`) → 02:47:24 이 레포에 `cname=lsmman.com` 저장 → 인증서는 바로 `approved`(lsmman.com, www.lsmman.com, 만료 2027-03-04), `https_enforced: true` → 02:47:28 `https://lsmman.com/build.txt` 가 `lsmman/blog e322aa2…` 로 응답. 끊김은 길어야 6초. 옛 레포 Pages 는 켜져 있지만 사용자 도메인이 없다.

아래 "옮기기 전 상태" 표와 순서는 처음 도메인을 붙일 때(옛 레포 `lsmman/lsmman.com`) 기록이다.

## 옮기기 전 상태 (2026-12-04 10:05 KST, GitHub API 로 확인)

| 항목 | 값 |
|---|---|
| 레포 | https://github.com/lsmman/lsmman.com (공개) |
| Pages 소스 | GitHub Actions (`build_type: workflow`, `.github/workflows/pages.yml`) |
| 사용자 도메인 | `lsmman.com` (레포 Settings → Pages 에 저장됨. API `cname: "lsmman.com"`) |
| 인증서 | 아직 없음. Enforce HTTPS 를 켜려 하면 API 가 `The certificate does not exist yet` 로 거절한다. DNS 가 붙은 뒤 GitHub 이 받는다 |
| Enforce HTTPS | 꺼짐(`https_enforced: false`). 인증서가 붙은 뒤에만 켤 수 있다 |
| GitHub DNS 검사(`/pages/health`) | `lsmman.com`: `Domain does not resolve to the GitHub Pages server (NotServedByPagesError)`. `www.lsmman.com`: `InvalidDNSError`. 레코드를 아직 넣지 않았으니 정상 |
| 지금 Cloudflare 에 있는 레코드 | `dig` 결과 `lsmman.com` A, AAAA, `www`, CAA 모두 없음. 네임서버 `amir/bailey.ns.cloudflare.com` |
| 임시 주소 | `https://lsmman.github.io/lsmman.com/` 는 200 으로 열린다(링크·글꼴은 `/ko/` 처럼 루트 기준이라 이 주소에서는 깨져 보인다. 사용자 도메인에서는 맞다). `http://lsmman.github.io/lsmman.com/` 는 `301 → http://lsmman.com/` |

## 출처 (2026-12-04 에 직접 열어 확인)

| 문서 | 주소 |
|---|---|
| Managing a custom domain for your GitHub Pages site | https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site |
| Securing your GitHub Pages site with HTTPS | https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https |
| Verifying your custom domain for GitHub Pages | https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages |
| Troubleshooting custom domains and GitHub Pages | https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/troubleshooting-custom-domains-and-github-pages |
| (프록시 설명) Cloudflare DNS — Proxy status | https://developers.cloudflare.com/dns/proxy-status/ |

IP 와 레코드 형식은 GitHub 문서 "DNS records for your custom domain" 표의 값을 그대로 옮겼다. 레포 설정 값은 GitHub API(`GET /repos/lsmman/lsmman.com/pages`, `/pages/health`)가 돌려준 값이다.

## Theo가 넣을 레코드

모두 **프록시 끔(DNS only, 회색 구름)**, TTL Auto.

| # | 이름 | 종류 | 값 | 프록시 |
|---|---|---|---|---|
| 1 | `@` (lsmman.com) | A | `185.199.108.153` | 끔 |
| 2 | `@` | A | `185.199.109.153` | 끔 |
| 3 | `@` | A | `185.199.110.153` | 끔 |
| 4 | `@` | A | `185.199.111.153` | 끔 |
| 5 | `@` | AAAA | `2606:50c0:8000::153` | 끔 |
| 6 | `@` | AAAA | `2606:50c0:8001::153` | 끔 |
| 7 | `@` | AAAA | `2606:50c0:8002::153` | 끔 |
| 8 | `@` | AAAA | `2606:50c0:8003::153` | 끔 |
| 9 | `www` | CNAME | `lsmman.github.io` | 끔 |
| 10 | `_github-pages-challenge-lsmman` | TXT | GitHub 이 보여 주는 값 (선택, 아래 "도메인 확인") | (TXT 는 프록시 없음) |

- AAAA(5~8)는 IPv6 용이고 문서상 선택이다. 문서는 넣을 때 A 도 함께 두라고 한다. 넣는 것을 기본안으로 적었다.
- `www` 의 값에 레포 이름을 붙이지 않는다(`lsmman.github.io/lsmman.com` 아님). 문서: "The CNAME record should always point to `<user>.github.io` ... excluding the repository name."
- 와일드카드(`*.lsmman.com`) 레코드는 만들지 않는다(문서: 도메인 탈취 위험).
- `@` 에 위 값 말고 다른 A/AAAA/ALIAS 레코드가 있으면 지운다(문서: 추가 레코드가 있으면 인증서가 안 만들어질 수 있다). 2026-12-04 `dig` 로는 없었다.
- CAA 를 나중에 만들면 값 `letsencrypt.org` 인 CAA 가 하나는 있어야 한다(문서 HTTPS errors 절). 지금은 CAA 가 없으니 손대지 않는다.

## www 는 어느 쪽으로 모이나

레포의 사용자 도메인이 `lsmman.com` 이므로, `www` CNAME 까지 넣으면 GitHub 이 `www.lsmman.com` → `lsmman.com` 으로 자동 이동시킨다(문서: "If you instead configure example.com as the custom domain, then www.example.com will redirect to example.com."). DECISIONS.md 의 PM 기본안과 같다.

## 프록시(주황 구름)를 끄는 이유

- 켜면 `lsmman.com` 을 조회했을 때 GitHub IP 대신 Cloudflare IP 가 나온다(Cloudflare 문서: 프록시된 레코드는 "Cloudflare anycast IP addresses" 로 답한다).
- GitHub 은 DNS 가 GitHub 을 가리키는지 검사한 뒤에야 Let's Encrypt 인증서를 받는다(GitHub HTTPS 문서: "This check determines if your DNS settings are configured to allow GitHub to obtain a certificate automatically"). GitHub 의 `/pages/health` 응답에도 `is_proxied`, `is_cloudflare_ip` 항목이 따로 있다.
- 그래서 켜면 인증서와 Enforce HTTPS 가 막힐 가능성이 높다. 이 문장은 위 문서들을 이어 붙인 워커의 추론이다. GitHub 문서에 Cloudflare 프록시를 직접 다룬 문장은 없다.
- 주의: Cloudflare 는 대시보드에서 레코드를 만들 때 프록시가 기본으로 켜져 있다(Cloudflare 문서: "Proxying is on by default when you onboard a domain via the dashboard"). 레코드마다 회색 구름으로 바꿔서 저장한다.

## 넣는 순서

1. (끝남) 레포 Pages 에 사용자 도메인 `lsmman.com` 저장. 문서는 DNS 보다 레포 설정을 먼저 하라고 한다(남이 먼저 도메인을 가져가는 것 방지).
2. Cloudflare 에 #1~#9 입력. 모두 DNS only.
3. 확인 명령(아래)으로 값이 보이는지 본다. 문서상 전파는 최대 24시간.
4. 인증서: DNS 검사가 통과하면 GitHub 이 Let's Encrypt 인증서를 받아 붙인다. 문서상 HTTPS 가 되기까지 최대 1시간, Enforce HTTPS 옵션은 최대 24시간. 오래 걸리면 레포 Settings → Pages 에서 Custom domain 을 Remove 했다가 다시 `lsmman.com` 으로 Save 하면 처음부터 다시 시도한다(문서: "you may need to remove and re-add your custom domain ... to trigger the process of enabling HTTPS").
5. 인증서가 붙으면 Settings → Pages → **Enforce HTTPS** 를 켠다. 지금은 인증서가 없어 켤 수 없다(API 가 `The certificate does not exist yet` 로 거절). 워커가 6단계에서 켜도 된다.

## 도메인 확인 (TXT, 권장·선택)

- 문서는 도메인을 계정에 "확인(verify)"해 두라고 권한다. 확인하면 다른 GitHub 사용자가 `lsmman.com` 과 바로 아래 서브도메인을 쓰지 못한다(탈취 방지). 사이트가 열리는 데에는 필요 없다.
- 이건 **계정 수준 설정**이라 워커는 하지 않았다. Theo가 한다.
- TXT 값이 나오는 곳: GitHub 오른쪽 위 프로필 사진 → **Settings**(레포 설정 아님) → 왼쪽 "Code, planning, and automation" 의 **Pages** → **Add a domain** → `lsmman.com` 입력 → "Add a DNS TXT record" 아래에 이름(`_github-pages-challenge-lsmman`)과 값이 나온다. 그 값을 Cloudflare 에 TXT(#10)로 넣고, 반영되면 같은 화면에서 **Verify**. 확인 뒤에도 TXT 는 지우지 않는다.

## 넣은 뒤 확인하는 명령

```sh
dig lsmman.com +noall +answer -t A        # 185.199.108~111.153 네 개
dig lsmman.com +noall +answer -t AAAA     # 2606:50c0:800x::153 네 개
dig www.lsmman.com +nostats +nocomments +nocmd   # CNAME lsmman.github.io.
dig _github-pages-challenge-lsmman.lsmman.com +nostats +nocomments +nocmd TXT   # 도메인 확인을 했을 때
gh api repos/lsmman/blog/pages/health      # "is_valid": true, "is_proxied": false 가 나와야 한다
gh api repos/lsmman/blog/pages --jq '{cname, https_enforced, https_certificate}'
curl -sI https://lsmman.com/ | head -1           # 인증서가 붙은 뒤 200
curl -sI http://www.lsmman.com/ | grep -i location   # lsmman.com 으로 이동
```

## 배포 방식 메모

- GitHub Actions 로 배포하므로 CNAME 파일은 쓰지 않는다. 문서: "If you are publishing from a custom GitHub Actions workflow, no CNAME file is created, and any existing CNAME file is ignored and is not required." 사용자 도메인은 레포 Pages 설정에만 있다.
- `lsmman.github.io`(옛 Jekyll 사용자 사이트)는 그대로다. API 로 보면 그 사이트에는 사용자 도메인이 없다(`cname: null`). `www` CNAME 값이 `lsmman.github.io` 인 것은 GitHub 문서가 정한 형식이다. 어느 레포 사이트가 열리는지는 레포 Pages 설정의 사용자 도메인이 정한다. 6단계에서 `https://www.lsmman.com` 이 옛 블로그가 아니라 새 사이트로 가는지 꼭 본다.
