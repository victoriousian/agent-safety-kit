# Agent Safety Kit

[English](README.md) · [한국어](README.ko.md) · [中文](README.zh-CN.md)

로컬 AI 에이전트, 코딩 에이전트, 자율 워크플로를 운영하는 사람들을 위한 안전장치입니다.

Agent Safety Kit은 실제 에이전트 운영을 망가뜨리는 지루하지만 비싼 실패를 잡아냅니다. 예를 들면 안전하지 않은 파일 변경, 검토되지 않은 커뮤니티 스킬, 누락된 핸드오프 맥락, 운영 리포트 안의 secret-like 값 같은 것들입니다.

이 도구는 에이전트에게 더 많은 도구, 자율성, 접근 권한을 주기 전에 로컬 우선 guardrail을 세우고 싶은 운영자를 위해 만들어졌습니다.

Public core는 의도적으로 로컬 우선입니다.

- 기본적으로 외부 전송 없음
- 리포트에 secret 값 기록 없음
- 명시적인 로컬 파일 작업 외에는 런타임 변경 없음
- CI, cron, 수동 검토에 쓰기 쉬운 JSON 리포트

## 왜 필요한가

로컬 에이전트는 이제 파일을 수정하고, 스크립트를 실행하고, repo를 검사하고, 긴 작업을 이어갈 만큼 유용해졌습니다. 문제는 모델 품질만이 아닙니다. 실제 리스크는 운영 드리프트입니다.

- 도구가 롤백 경로 없이 파일을 삭제하거나 덮어씀
- 커뮤니티 스킬이 예상보다 큰 권한을 요구함
- 긴 작업이 끊긴 뒤 다음 세션이 상태를 복구하지 못함
- 로그나 리포트에 secret 또는 private data가 섞임

Agent Safety Kit은 이런 실패가 비싸지기 전에 보이게 만듭니다.

## 무료 Core CLI

### File Guardian Lite

위험한 파일 작업을 action log, snapshot, managed trash, rollback metadata와 함께 감쌉니다.

```bash
askit file write ./scratch/example.txt "hello" --reason "demo"
askit file delete ./scratch/example.txt --reason "demo delete"
askit file rollback ACTION_ID --reason "undo demo"
```

### Skill Intake Gate

커뮤니티 에이전트 스킬을 설치하거나 접근 권한을 주기 전에 분류합니다.

```bash
askit skill-intake examples/skills.json --out reports/skill-intake.json
```

분류:

- `safe-to-review`
- `needs-approval`
- `audit-before-use`
- `blocked`

### Session Watchdog

긴 작업, 모델 컨텍스트 압박, 핸드오프 전에 작은 checkpoint를 만듭니다.

```bash
askit checkpoint --config examples/session-watchdog.json --out reports/checkpoint.json
```

## Sponsor Pro

Sponsor Pro는 private repo입니다. private agent system을 노출하지 않으면서 더 깊은 safety check가 필요한 팀과 power user를 위한 패키지입니다.

- Context Pulse Lite
- TaskFlow Audit
- Memory Hygiene Probe
- dashboard templates
- CI examples
- adapter templates

자세한 내용은 [docs/pricing.md](docs/pricing.md), [docs/sponsor-tiers.md](docs/sponsor-tiers.md), [pro/README.md](pro/README.md)를 보세요.

## Agent Safety Audit

에이전트 repo, workflow, tool setup을 한 번 점검해야 한다면 launch audit을 사용할 수 있습니다. unsafe skill metadata, secret-like report content, destructive file actions, missing checkpoint, unclear autonomy boundary를 확인합니다.

자세한 내용은 [docs/audit-offer.md](docs/audit-offer.md)를 보세요.

## 설치

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
askit --help
```

## 테스트

```bash
python -m unittest discover -s tests
```

## Safety Defaults

- 별도 integration을 연결하지 않는 한 로컬 파일만 사용
- 기본적으로 외부 전송 없음
- 리포트에 secret 값 기록 없음
- 계정, 인증, 권한 변경 없음
- 생성 리포트는 기본적으로 git ignore

## Launch Status

이 repo는 early public-core 단계입니다. Public CLI는 작고 감사 가능하게 유지하고, Pro module은 별도 private repo에 둡니다.

## License

Public core는 Apache-2.0입니다. Pro module, template, private adapter는 별도 commercial license로 배포됩니다.
