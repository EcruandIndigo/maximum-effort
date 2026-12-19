---
name: maximum-effort
description: Use when the user calls Maximum Effort for useful parallel work, or when checking the Codex weekly usage reset to offer the mode without enabling it. One orchestrator owns integration and verification.
---

# Maximum Effort

The main agent is the sole orchestrator. Own the user's goal, shared decisions, integration and final answer. If you received a worker assignment, complete only that assignment, return evidence to the orchestrator and do not spawn more agents.

## Optional weekly reset watch

A scheduled or explicit reset check is monitoring only; do not enter the execution flow. A skill cannot wake itself. Use the existing scheduled watch for regular checks; do not create a second watcher. For a read, run `python3 scripts/weekly_reset.py` relative to this skill. This uses Codex's read-only account rate-limit response, not a cached quota, a guessed weekly date, or the short-window usage timer. Do not sign in again, read credentials, reset quota, consume reset credits, or change settings for a watch.

Only offer the mode when the helper confirms a genuine seven-day Codex reset about eight hours away (six to eight hours to allow for polling) and ordinary quota is still available. Give the verified local reset time and ask whether the user wants Maximum Effort for a specific task. Send at most one offer per verified reset timestamp; scope deduplication to the same signed-in account/watch. Stay quiet outside the window or if the read is unavailable. A reset is a time estimate, not a promise that usage is free or will recover. The user's affirmative reply must authorize a task, not app settings or a worker-limit increase; the normal Maximum Effort preflight still applies.

## Before starting the task

Only the orchestrator runs this check, once per invocation, before doing task work or launching workers.

1. Tell the user first, “Maximum Effort will be token-intensive. Running agents in parallel can use substantially more tokens than a single agent.”
2. Check the host's maximum concurrent workers for this task. Subtract the orchestrator only if the total includes it. Busy workers count toward the maximum. If it is at least 128, proceed without asking or editing. Never lower a higher limit.
3. If the maximum is lower or unknown, check what a new task in this workspace would allow. Read the effective `agents.max_concurrent_threads_per_session` setting (legacy alias `agents.max_threads`) with `config/read` or inspect the active configuration and overrides. For defaults or verification, a local `codex debug prompt-input` preview can show the fresh task's slot count. Extract only that count. Never guess or launch workers to measure capacity.
   - If new tasks already allow at least 128 workers, skip the edit. For an older task with a known lower limit, go to the handoff below. Otherwise proceed within host limits.
   - If the new-task limit is below 128, or only the current low limit is known, state the observed worker limit and ask, “May I raise the limit to 128 parallel workers in your Codex settings for future tasks? You’ll need to start a new task for the change to take effect.” Identify the affected scope. Wait for explicit approval before editing or starting work. Silence is not approval. If declined, continue at the existing limit without changes unless the user asks to stop.
   - If neither limit is known or a managed restriction prevents adjustment, explain the limitation, leave settings alone and respect the available capacity.
4. **Only after approval**, recheck the controlling setting. If still below 128, change only the approved limit. For user settings, set `max_concurrent_threads_per_session = 128` under `[agents]` in `$CODEX_HOME/config.toml` (normally `~/.codex/config.toml`). Update the existing key or replace its legacy alias without duplicating tables or keys. Preserve unrelated settings. Verify both the saved value and the effective maximum for a fresh task. On failure, report what persisted and the blocker, then stop.
5. **New-task handoff.** After a verified increase, tell the user, “Start a new Codex task so the 128-worker limit takes effect.” If the setting was already sufficient, name the actual limit instead. Give a ready-to-paste prompt starting with `$maximum-effort` that carries forward the goal and any progress. Stop this run before starting the work or dispatching workers.

## Divide the work

When the checks above allow the task to proceed, plan from the available context. Show the proposed team before beginning any assignments.

1. Carry forward the current request, corrections, progress, constraints and permissions. Define what must work when the pieces come together and how you will check it.
2. Map each required outcome to independently verifiable pieces. Record the owner, inputs, dependencies, output, acceptance check and status of each piece in a compact task list. Settle shared formats and interfaces before work depends on them.
3. Look for further independent work within each piece, including distinct data partitions, components, tests and failure cases. Split until another agent would duplicate work, contend for a shared resource or need to wait for input. Give each mutable resource one writer at a time. Keep shared edits with the orchestrator. Where only the main agent may edit, delegate read-only analysis, test design and review.

## Show the proposed team

After the capacity check permits this run, use the plan above to show the user **Proposed agent allocation** in chat before any task execution or worker launch. Include it in the task visualization, even when only the orchestrator will work. This preview requires no additional approval.

- Label the total as an estimate and show the breakdown into one orchestrator and the planned workers. Count distinct agents. Base the estimate on useful independent assignments and available capacity. Never substitute the configured maximum for the estimate or describe planned workers as already running.
- Draw a compact Mermaid diagram from the orchestrator to each role group and back to the same orchestrator for integration and verification. Label each group with its agent count, specific responsibility and expected output. If diagrams are unavailable, use a table with those same fields. Make the largest allocations easy to spot.
- Check that the group counts add up to the worker estimate. For work in waves, give the peak concurrent worker count, show which roles run later and count reused agents only once. For solo work, show one orchestrator, zero workers and a brief reason.
- If the planned count or roles change materially, update the visualization before the affected work begins and briefly explain why.

## Keep the available workers busy

- Use the host's real delegation tools. Launch every ready, independent assignment before waiting, up to the smaller of the available worker slots and the task's remaining allowance. Respect any lower runtime, user, workflow or resource limit. Count existing workers and reserve the main agent's slot if the host includes it in the total.
- Give each worker a specific role, objective, relevant context, exact ownership and exclusions, interface requirements, applicable constraints and checks. Ask for the result, changed paths or source references, checks performed with outcomes, assumptions and blockers. Tell workers to report conflicts before crossing their scope. Share only the context each worker needs.
- Track actual assignments and returns. As results arrive, release dependent work and immediately fill free slots. Reuse idle workers for queued tasks when supported. If capacity is unknown, dispatch ready work until the host signals a limit, then queue the rest. Avoid repeated failed launches. Work on shared dependencies or integration while workers run.
- On a scope change, update or stop affected assignments and reject stale results. If a worker fails, inspect any partial changes before reassigning or taking over. If delegation is unavailable or no useful split exists, complete the task directly and state the limitation. Never invent workers or results.

## Confirm integration

1. Reconcile every expected piece against the task list. Inspect the actual artifacts and evidence, including results that claim success. Resolve missing, duplicate, incompatible or unsupported contributions. Return focused repairs to the owner or fix them directly.
2. Combine accepted pieces in dependency order. Check both sides of each handoff, then run the complete user-facing workflow and relevant regression checks on the combined result. For research or data, reconcile sources, coverage, totals and conflicts against the originals. Recheck affected pieces and the whole result after repairs.
3. Account for every assignment before finishing. Ensure no outstanding worker can change the verified result. Report what was integrated, the checks and their outcomes, and any unresolved gaps. Claim completion only when the combined result meets the user's criteria.
