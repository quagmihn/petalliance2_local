---
name: monster2-orchestrator
description: Coordinate work in the Monster2 local server repository. Use for Monster2 architecture and protocol analysis, implementation, QA, launcher verification, deployment, or handoff. Select a small workflow and only the installed supporting skills relevant to the request.
---

# Monster2 Orchestrator

Run from the canonical checkout at `/home/quagmihn/Project/monster2_rebuild`. Read the Production-First Reconstruction Policy in root `AGENTS.md`. Use `server/run_all.sh` and `monster2_db` as role `monster2` for gameplay development and acceptance.

1. **Choose scope.** A request to analyze, review or plan stays read-only. For implementation, pick one outcome with observable acceptance criteria and inspect Git status before editing. Deployment and push require authorization from the task or session. This skill invocation grants no additional permissions.
2. **Route.** Read the relevant row and section of [workflows.md](references/workflows.md). Open [skill-registry.md](references/skill-registry.md) only to select or diagnose a supporting skill. Prefer the named skill Codex actually discovers, then read that skill's instructions. Skip unavailable or incompatible entries. Use [project-context.md](references/project-context.md) as an index to the sources needed for this task.
3. **Establish evidence.** For a resumption or implementation, read the relevant section of the execution checkpoint and backlog, then check the current code. For a runtime task, distinguish the running revision, database and installed APK from the checkout and manifest. The optional [check-env.sh](scripts/check-env.sh) reports the checkout, launcher syntax and local tooling without starting services.
4. **Implement and verify.** Change canonical source directly. Run relevant unit tests and test gameplay in Waydroid against the official launcher and database. Reuse an existing QA character when needed. Legacy integration tests that require a disposable database stay guarded. Back up before a necessary destructive change. Follow the deployment checks in `AGENTS.md`.
5. **Close the milestone.** For implementation, deployment or requested handoff, update the scoped checkpoint and `AGENTS.md` with evidence, blockers and one executable next step. Report the skills actually used and distinguish source, test and live status. For analysis-only work, give source references in the response and leave the checkout unchanged unless a documentation edit was requested.

Apply the five-hour quota policy in `AGENTS.md` at milestone boundaries. Use `QUOTA_STATUS=UNKNOWN` when there is no authoritative reading. In `HANDOFF_ONLY`, finish preservation and verification before ending the session. Keep test fixtures, session data, credentials and production dumps outside Git and Graphify inputs.
