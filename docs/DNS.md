# lsmman.com DNS 설정값 (요청서 7절 5단계용)

Theo가 Cloudflare 대시보드에 직접 넣을 값이다. 워커는 Cloudflare 에 들어가지 않는다.
**이 값은 4단계(레포 생성·Pages 설정)가 끝나고 GitHub Pages 설정에 `lsmman.com` 을 넣은 뒤에 넣는다.** 순서는 아래 "순서" 절을 따른다.

## 확인한 출처 (2026-12-04 에 직접 열어 확인)

| 문서 | 주소 |
|---|---|
| Managing a custom domain for your GitHub Pages site | https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site |
| Securing your GitHub Pages site with HTTPS | https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https |
| Verifying your custom domain for GitHub Pages | https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages |
| Troubleshooting custom domains and GitHub Pages | https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/troubleshooting-custom-domains-and-github-pages |
| (프록시 설명) Cloudflare DNS — Proxy status | https://developers.cloudflare.com/dns/proxy-status/ |

아래 IP 와 레코드 형식은 위 GitHub 문서의 "DNS records for your custom domain" 표에 있는 값을 그대로 옮겼다. 기억으로 쓴 값은 없다.

## 넣을 레코드

| # | 종류 | 이름 | 값 | 프록시 | TTL |
|---|---|---|---|---|---|
| 1 | A | `@` (lsmman.com) | `185.199.108.153` | DNS only (회색 구름) | Auto |
| 2 | A | `@` | `185.199.109.153` | DNS only | Auto |
| 3 | A | `@` | `185.199.110.153` | DNS only | Auto |
| 4 | A | `@` | `185.199.111.153` | DNS only | Auto |
| 5 | AAAA | `@` | `2606:50c0:8000::153` | DNS only | Auto |
| 6 | AAAA | `@` | `2606:50c0:8001::153` | DNS only | Auto |
| 7 | AAAA | `@` | `2606:50c0:8002::153` | DNS only | Auto |
| 8 | AAAA | `@` | `2606:50c0:8003::153` | DNS only | Auto |
| 9 | CNAME | `www` | `lsmman.github.io` | DNS only | Auto |
| 10 | TXT | `_github-pages-challenge-lsmman` | GitHub 이 보여 주는 값 (도메인 인증용, 아래 1단계) | (TXT 는 프록시 없음) | Auto |

- AAAA(5~8)는 IPv6 용이고 GitHub 문서상 선택이다. 문서는 IPv6 를 넣을 때 A 레코드도 함께 두라고 권한다. 넣는 것을 기본안으로 적었다.
- `www` 의 CNAME 값에는 레포 이름을 붙이지 않는다(`lsmman.github.io/lsmman.com` 아님). 문서: "The CNAME record should always point to `<user>.github.io` ... excluding the repository name."
- 와일드카드(`*.lsmman.com`) 레코드는 만들지 않는다. 문서가 도메인 탈취 위험 때문에 강하게 말린다.
- `@` 에 위 값 말고 다른 A/AAAA/ALIAS 레코드가 있으면 지운다. 문서: 추가 레코드가 있으면 HTTPS 인증서가 만들어지지 않을 수 있다. Cloudflare 가 도메인을 등록할 때 넣어 둔 기본 레코드가 있는지 먼저 본다.
- CAA 레코드를 쓰고 있다면 값이 `letsencrypt.org` 인 CAA 가 하나는 있어야 한다(문서: HTTPS errors 절). CAA 가 하나도 없으면 손대지 않는다.

## www 는 어느 쪽으로 모이나

GitHub Pages 의 사용자 도메인을 `lsmman.com` 으로 넣고 `www` CNAME 도 위처럼 두면, GitHub 이 `www.lsmman.com` → `lsmman.com` 으로 자동 이동시킨다(문서: "If you instead configure example.com as the custom domain, then www.example.com will redirect to example.com."). DECISIONS.md 의 PM 기본안(`lsmman.com` 으로 모은다)과 같다. Theo가 반대로 원하면 Pages 사용자 도메인만 `www.lsmman.com` 으로 바꾸면 된다.

## 프록시(주황 구름)는 끈다 — 이유

- 켜면 `lsmman.com` 을 조회했을 때 GitHub IP 가 아니라 Cloudflare IP 가 나온다(Cloudflare 문서: 프록시된 레코드는 "Cloudflare anycast IP addresses" 로 답한다).
- GitHub 은 사용자 도메인을 저장할 때 DNS 가 GitHub 을 가리키는지 검사하고, 통과해야 Let's Encrypt 인증서를 받는다(GitHub HTTPS 문서: "This check determines if your DNS settings are configured to allow GitHub to obtain a certificate automatically", 그리고 "records not pointing to the IP addresses for GitHub Pages" 면 인증서가 안 만들어질 수 있다).
- 그래서 프록시를 켜면 GitHub 쪽 인증서와 Enforce HTTPS 가 막힐 가능성이 높다. 이 문장은 위 두 문서를 이어 붙인 워커의 추론이다. GitHub 문서에 Cloudflare 프록시를 직접 다룬 문장은 없다.
- 주의: Cloudflare 는 대시보드에서 레코드를 만들 때 프록시가 기본으로 켜져 있다(Cloudflare 문서: "Proxying is on by default when you onboard a domain via the dashboard"). 레코드마다 회색 구름(DNS only)으로 바꿔서 저장한다.

## 순서 (HTTPS 인증서가 붙는 순서)

1. **도메인 인증(권장, 먼저).** GitHub 프로필 Settings → Pages → Add a domain → `lsmman.com`. GitHub 이 보여 주는 TXT 레코드(#10)를 Cloudflare 에 넣고 Verify. 문서는 레포에 도메인을 넣기 전에 인증하라고 권한다(탈취 방지). TXT 레코드는 인증 뒤에도 지우지 않는다.
2. **레포 Pages 설정에 사용자 도메인 입력.** `lsmman/lsmman.com` → Settings → Pages → Custom domain 에 `lsmman.com` 저장(4단계에서 워커가 한다). 문서는 DNS 보다 레포 설정을 먼저 하라고 한다.
3. **Cloudflare 에 #1~#9 입력**, 모두 DNS only.
4. **확인.** DNS 전파는 최대 24시간. 아래 명령 결과가 표의 값과 같아야 한다.
   ```sh
   dig lsmman.com +noall +answer -t A
   dig lsmman.com +noall +answer -t AAAA
   dig www.lsmman.com +nostats +nocomments +nocmd
   dig _github-pages-challenge-lsmman.lsmman.com +nostats +nocomments +nocmd TXT
   ```
5. **인증서.** DNS 검사가 통과하면 GitHub 이 Let's Encrypt 인증서를 받아 붙이고 도메인 옆에 체크 표시가 뜬다. 문서상 HTTPS 가 되기까지 최대 1시간, Enforce HTTPS 옵션이 켜지기까지 최대 24시간. 몇 분이 지나도 진행이 없으면 Custom domain 을 Remove 했다가 다시 Save 하면 처음부터 다시 시도한다.
6. **Enforce HTTPS 켜기.** Settings → Pages → Enforce HTTPS.

## 4단계 작업자가 알아야 할 것

- 요청서 7절 4단계는 `static/CNAME` 을 두라고 했지만, GitHub 문서에 따르면 **GitHub Actions 로 배포할 때는 CNAME 파일이 무시되고 필요하지 않다**("If you are publishing from a custom GitHub Actions workflow, no CNAME file is created, and any existing CNAME file is ignored and is not required."). 사용자 도메인은 레포 Settings → Pages 에서 넣어야 한다. `static/CNAME` 은 두어도 해는 없지만 그것만으로는 설정되지 않는다.
- `lsmman.github.io`(옛 Jekyll 블로그, 사용자 사이트)는 그대로 둔다. `www` CNAME 값이 `lsmman.github.io` 인 것은 GitHub 문서가 정한 형식이다(사용자 도메인을 쓰는 모든 Pages 사이트가 `<user>.github.io` 를 가리킨다). 어느 레포 사이트가 열리는지는 레포 Pages 설정의 사용자 도메인이 정한다. 6단계에서 `https://www.lsmman.com` 이 옛 블로그가 아니라 새 사이트로 가는지 꼭 본다.
