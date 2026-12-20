# Maximum Effort

Plan an agent swarm in OpenAI Codex. Review the proposed team before work begins. One lead coordinates the subagents, combines their findings and checks the final result.

**Parallel runs can consume substantially more tokens.** You need a Codex environment with child-agent support.

## Install in a Codex project

From the project root, use Node.js and the [skills CLI](https://github.com/vercel-labs/skills). The first command lists the available skill. The second installs it in this project.

```sh
npx skills add EcruandIndigo/maximum-effort --list
npx skills add EcruandIndigo/maximum-effort -a codex --skill maximum-effort
```

Prefer a manual install? [Download the v1.0.0 ZIP](https://github.com/EcruandIndigo/maximum-effort/releases/download/v1.0.0/maximum-effort-v1.0.0.zip), extract it and place the `maximum-effort` folder in `.agents/skills/`. For all projects, use `~/.agents/skills/` instead. Choose one location and back up an existing copy before replacing it.

Start a new Codex session in your project.

## Try a migration review

> $maximum-effort Take this database migration and swarm it. Have parallel agents check schema compatibility, data integrity and rollback without editing files. Show me the team before dispatch and keep the current worker limit.

A possible split for that request is shown below.

| Assignment | What the lead should get back |
|---|---|
| Schema compatibility | Queries that rely on the old column |
| Data integrity | Rows that fail the new constraint |
| Rollback | A test that restores the previous schema |

The lead checks disagreements against the migration and reports any unverified assumptions. For a change that needs an independent second pass, follow with [Gauntlet Loop](https://github.com/EcruandIndigo/gauntlet-loop).

## Worker limits and weekly reset

The skill checks host capacity. It can ask to raise a lower worker limit to 128 for future tasks. Actual concurrency depends on the host and available workers. You can decline and keep your current limit.

Installing the skill leaves your settings and schedule unchanged. The optional Python helper checks the weekly reset window. A reset estimate does not guarantee additional quota.

## Verify a checkout

```sh
python3 -B -m unittest discover -s .agents/skills/maximum-effort/tests
```

The tests use simulated responses. [Read the orchestration rules](.agents/skills/maximum-effort/SKILL.md).

---

**Related tools** · [Banks Optimizer](https://github.com/EcruandIndigo/banks-optimizer) · [Codex Usage Widget](https://github.com/EcruandIndigo/codex-usage-widget) · [All six projects](https://github.com/EcruandIndigo#readme)
