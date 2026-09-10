# 사적 데이터 커밋 방지 훅

저장소 루트에서 다음 명령으로 활성화합니다. 새로 clone한 환경마다 한 번씩 실행하세요.

```bash
git config core.hooksPath .githooks
```

`.githooks/pre-commit`은 실행권한이 부여되어 있습니다. 권한이 사라진 경우 다음 명령으로 복구합니다.

```bash
chmod +x .githooks/pre-commit
```

훅은 Git과 Bash만 사용하며, staged 파일 경로에 `private/` 디렉토리가 있으면 빨간 오류와 해당 파일 목록을 출력하고 종료 코드 `1`로 커밋을 거부합니다. 공백·줄바꿈 등 특수문자가 있는 파일명은 Bash 이스케이프 형식으로 표시합니다. `.gitignore`를 우회하여 `git add -f`한 파일도 검사합니다.

차단된 파일을 staging에서 제외하려면 `git restore --staged -- private/파일명`을 사용하세요. 최초 커밋 전이라면 `git rm --cached -- private/파일명`을 사용합니다. 두 명령 모두 작업 파일은 유지합니다.

검사를 직접 실행할 수도 있습니다.

```bash
.githooks/pre-commit
```

로컬 훅은 활성화한 환경에서만 실행되며, `git commit --no-verify`로 우회할 수 있습니다.
