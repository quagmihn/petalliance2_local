# Workflow routing

Pick the narrowest applicable row. An explicit read-only task takes precedence over implementation and release routes. The optional skill helps with a step. The master continues with the fallback when that skill is unavailable.

| Task | Supporting skill when active | Smallest useful result |
| --- | --- | --- |
| Read-only architecture, packet routing or dependencies | Graphify for graph questions, Ponytail Review only for a requested review or evaluation | Call path and source locations, then verify against code. Use `rg` for one-hop lookups. |
| Bug or regression | Superpowers `systematic-debugging` if the current CLI exposes it, then Ponytail if implementing | Reproduce or identify the failure path. Find the cause and fix the relevant shared code. Run the smallest relevant regression requested by the task or required by project rules. |
| Gameplay, Pet, protocol or catalog implementation | Ponytail for scope. Superpowers `writing-plans` or `test-driven-development` when available and appropriate for a larger or risky change | One working path with acceptance criteria. Check serializer, handler, catalog, persistence and compatibility where they apply. Keep unknown behavior explicit. |
| Database, economy or persistence | Existing QA character, read-only SQL checks and transaction helpers. Superpowers verification if available | Verify transactions and retries on the official launcher and `monster2_db`. Use rollback-safe SQL for write checks. Back up before a risky or destructive change. |
| Waydroid or performance | Existing project harness or applicable discovered specialist | Record the scenario, revision, installed APK and observed behavior. For performance, compare measured before/after conditions. |
| Deployment and release | Project launcher and production rules, with Superpowers verification if available | Confirm scope, tested revision, correct live DB, process and client. Record restart, smoke test, rollback point and exact blockers. Push only when authorized. |
| Documentation, handoff or repository maintenance | Usually direct reads and Git. Skill Creator for skill changes, Ponytail Review for requested review | Tight diff and verified references. Preserve unrelated dirty files. Update handoff only as allowed by the task. |

## Read-only architecture

If an appropriate local `graphify-out/graph.json` exists, query it with a bounded depth or output budget. Verify each significant edge in the source. If a graph is absent, use `rg` for simple lookups. When a graph is useful or requested, use an allowlisted source slice and a scratch output directory. A local AST-only `graphify update` followed by `graphify query --graph …` is sufficient for Python call paths. Exclude credentials, `.env`, dumps, private fixtures, sessions, APKs, generated assets and private evidence. No watcher, hooks, remote exports or semantic services are needed for this path.

## Implementation and verification

Choose one milestone. Trace the concrete request through the caller, serializer, `server/game_socket.py`, handler, persistence and UI where relevant. Reproduce the fault when feasible. Use existing helpers and schema contracts. Select tests by risk, then compare the observed result with the acceptance criteria. Never promote a static scan, completed ACK or backend test to Waydroid acceptance. If Waydroid is blocked, keep the evidence level at backend/QA and record the exact failure.

## Canonical integration and deployment

Work in the canonical checkout. Run `./server/run_all.sh doctor`, then verify the running revision, HTTP discovery, TCP endpoint, database and role, APK hash and real login through the same launcher. Use the existing character or a reversible QA state. Continue Adventure in human playtest mode unless asked to drive the client. Update [the handoff](../../../../AGENTS.md) with packet evidence and actual results. Push verified changes when authorized.

## Routing example

`$monster2-orchestrator Phân tích đường đi request Arena 277 từ dispatch đến handler. Chỉ đọc, dẫn file/dòng và nêu điều kiện cấu hình.`

Select the read-only route. Use the existing graph if applicable, or a direct source lookup for this small trace. Check `server/game_socket.py`, `server/handlers/arena.py` and `server/local_play.py`. Respond with the observed path and applicability of the feature flag. Reserve gameplay edits, database tests, deployment and handoff modifications for a request that authorizes them.
