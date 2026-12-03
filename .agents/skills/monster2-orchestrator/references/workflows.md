# Workflow routing

Pick the narrowest applicable row. An explicit read-only task takes precedence over implementation and release routes. The optional skill helps with a step. The master continues with the fallback when that skill is unavailable.

| Task | Supporting skill when active | Smallest useful result |
| --- | --- | --- |
| Read-only architecture, packet routing or dependencies | Graphify for graph questions, Ponytail Review only for a requested review or evaluation | Call path and source locations, then verify against code. Use `rg` for one-hop lookups. |
| Bug or regression | Superpowers `systematic-debugging` if the current CLI exposes it, then Ponytail if implementing | Reproduce or identify the failure path. Find the cause and fix the relevant shared code. Run the smallest relevant regression requested by the task or required by project rules. |
| Gameplay, Pet, protocol or catalog implementation | Ponytail for scope. Superpowers `writing-plans` or `test-driven-development` when available and appropriate for a larger or risky change | One working path with acceptance criteria. Check serializer, handler, catalog, persistence and compatibility where they apply. Keep unknown behavior explicit. |
| Database, economy or persistence | Existing project QA fixtures and transaction helpers. Superpowers verification if available | Verify target database, atomic updates and repeat requests in `monster2_test_db` when relevant. Back up and verify restore before a risky authorized production migration. |
| Waydroid or performance | Existing project harness or applicable discovered specialist | Record the scenario, revision, installed APK and observed behavior. For performance, compare measured before/after conditions. |
| Deployment and release | Project launcher and production rules, with Superpowers verification if available | Confirm scope, tested revision, correct live DB, process and client. Record restart, smoke test, rollback point and exact blockers. Push only when authorized. |
| Documentation, handoff or repository maintenance | Usually direct reads and Git. Skill Creator for skill changes, Ponytail Review for requested review | Tight diff and verified references. Preserve unrelated dirty files. Update handoff only as allowed by the task. |

## Read-only architecture

If an appropriate local `graphify-out/graph.json` exists, query it with a bounded depth or output budget. Verify each significant edge in the source. If a graph is absent, use `rg` for simple lookups. When a graph is useful or requested, use an allowlisted source slice and a scratch output directory. A local AST-only `graphify update` followed by `graphify query --graph …` is sufficient for Python call paths. Exclude credentials, `.env`, dumps, private fixtures, sessions, APKs, generated assets and private evidence. No watcher, hooks, remote exports or semantic services are needed for this path.

## Implementation and verification

Choose one milestone. Trace the concrete request through the caller, serializer, `server/game_socket.py`, handler, persistence and UI where relevant. Reproduce the fault when feasible. Use existing helpers and schema contracts. Select tests by risk, then compare the observed result with the acceptance criteria. Never promote a static scan, completed ACK or backend test to Waydroid acceptance. If Waydroid is blocked, keep the evidence level at backend/QA and record the exact failure.

## Canonical integration and deployment

For an implementation milestone, bring only scoped verified changes into the canonical checkout, preserving existing work. Check launcher syntax and the profile appropriate to the request. Use `doctor test` with an explicit QA DSN for isolated checks. When deployment is authorized, verify the live process revision, bind, advertised endpoint, DB role and database, and installed APK separately. The normal private play profile is `local`; it targets `monster2_db`, while the explicit `production` profile turns off payment simulation. `doctor` reports the current checkout and configuration, so it cannot by itself establish what an older running process has loaded. Follow the repository's backup, rollout and rollback rules. Update [the handoff](../../../../AGENTS.md) after verified changes in scope.

## Routing example

`$monster2-orchestrator Phân tích đường đi request Arena 277 từ dispatch đến handler. Chỉ đọc, dẫn file/dòng và nêu điều kiện cấu hình.`

Select the read-only route. Use the existing graph if applicable, or a direct source lookup for this small trace. Check `server/game_socket.py`, `server/handlers/arena.py` and `server/local_play.py`. Respond with the observed path and applicability of the feature flag. Reserve gameplay edits, database tests, deployment and handoff modifications for a request that authorizes them.
