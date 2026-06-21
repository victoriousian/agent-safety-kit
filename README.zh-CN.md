# Agent Safety Kit

[English](README.md) · [한국어](README.ko.md) · [中文](README.zh-CN.md)

面向本地 AI 代理、编程代理和自治工作流操作者的安全工具。

Agent Safety Kit 用来捕捉那些看起来很无聊、但会真正破坏代理系统的故障：不安全的文件修改、未经审查的社区技能、缺失的交接上下文，以及操作报告中的疑似密钥内容。

它适合在给代理更多工具、更高自治权限或更多访问权限之前，先建立本地优先的安全护栏。

Public core 有意保持本地优先：

- 默认不发送外部消息
- 报告中不记录密钥值
- 除非命令明确执行本地文件操作，否则不修改运行时状态
- 输出适合 CI、cron 和人工审查的 JSON 报告

## 为什么需要它

本地代理已经足够有用：它们可以编辑文件、运行脚本、检查仓库、协调较长任务。风险不只是模型质量，更是操作漂移。

- 工具在没有回滚路径的情况下删除或覆盖文件
- 社区技能请求的权限超出预期
- 长任务中断后，下一个会话无法恢复状态
- 日志意外包含密钥或私有数据

Agent Safety Kit 会在这些失败变得昂贵之前让它们变得可见。

## 免费 Core CLI

### File Guardian Lite

用 action log、snapshot、managed trash 和 rollback metadata 包装高风险文件操作。

```bash
askit file write ./scratch/example.txt "hello" --reason "demo"
askit file delete ./scratch/example.txt --reason "demo delete"
askit file rollback ACTION_ID --reason "undo demo"
```

### Skill Intake Gate

在安装社区代理技能或授予访问权限之前进行风险分类。

```bash
askit skill-intake examples/skills.json --out reports/skill-intake.json
```

分类：

- `safe-to-review`
- `needs-approval`
- `audit-before-use`
- `blocked`

### Session Watchdog

在长任务、模型上下文压力或交接之前创建紧凑 checkpoint。

```bash
askit checkpoint --config examples/session-watchdog.json --out reports/checkpoint.json
```

## Sponsor Pro

Sponsor Pro 是私有仓库，适合需要更深入安全检查、但不想暴露私有代理系统的团队和高级用户。

- Context Pulse Lite
- TaskFlow Audit
- Memory Hygiene Probe
- dashboard templates
- CI examples
- adapter templates

详情见 [docs/pricing.md](docs/pricing.md)、[docs/sponsor-tiers.md](docs/sponsor-tiers.md)、[pro/README.md](pro/README.md)。

## Agent Safety Audit

如果你需要一次性审查代理仓库、工作流或工具配置，可以使用 launch audit。它会检查 unsafe skill metadata、secret-like report content、destructive file actions、missing checkpoint 和 unclear autonomy boundary。

详情见 [docs/audit-offer.md](docs/audit-offer.md)。

## 安装

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
askit --help
```

## 测试

```bash
python -m unittest discover -s tests
```

## Safety Defaults

- 除非用户接入额外 integration，否则只使用本地文件
- 默认不发送外部消息
- 报告中不记录密钥值
- 不修改账号、认证或权限
- 生成的 reports 默认被 git ignore

## Launch Status

本仓库处于 early public-core 阶段。Public CLI 会保持小而可审计，Pro 模块会放在独立私有仓库中。

## License

Public core 使用 Apache-2.0。Pro modules、templates 和 private adapters 使用单独的商业许可。

