# Skill registry

Inventory checked on 2026-12-03 with Codex CLI 0.173.0 on Arch Linux. `ACTIVE` means Codex App Server `skills/list` returned the skill enabled for this checkout. `SOURCE_ONLY` means the files were present and inspected, but the current CLI did not expose them. This is a snapshot. Recheck the actual skill list when changing account, `CODEX_HOME`, project location or plugin version.

Paths below use `$CODEX_HOME` for `/home/quagmihn/.codex`, the default on the checked machine. They identify shared installations. Do not copy these packages into the repository or assume a cache path is portable.

| Status | Skill or bundle | Verified source and version | Actual role and dependencies |
| --- | --- | --- | --- |
| `ACTIVE` | `$graphify` | `$CODEX_HOME/skills/graphify/SKILL.md`. Skill marker and `graphify --version` both `0.9.123`. The `graphify` and `graphify-mcp` executables belong to `uv tool` package `graphifyy`. | AST indexing and graph queries for source relationships. Installed Python environment already has Tree-sitter, NetworkX and PyYAML. The tested AST/query path requires no semantic provider, MCP connection or API key. |
| `ACTIVE` | `$ponytail:ponytail`, `$ponytail:ponytail-review` | `$CODEX_HOME/plugins/cache/ponytail/ponytail/5.3.3/skills/{ponytail,ponytail-review}/SKILL.md`. `ponytail@ponytail` is installed/enabled. Codex manifest and `package.json` report `5.3.3`. | Smallest correct implementation and focused, read-only review respectively. Skill text has no extra runtime dependency. The packaged lifecycle scripts use Node.js, present as `v26.13.1`. The plugin also exposes `ponytail-audit`, `ponytail-debt`, `ponytail-gain` and `ponytail-help` for their specific tasks. |
| `ACTIVE` | `$skill-creator` | `$CODEX_HOME/skills/.system/skill-creator/SKILL.md`. Included with the checked Codex CLI. No separate skill version is declared. | Design, frontmatter, progressive disclosure and validation. Bundled `scripts/quick_validate.py` requires PyYAML. The checked machine has PyYAML `6.0.4` in the existing Graphify Python environment. No dependency needs installing for normal orchestration. |
| `SOURCE_ONLY` | Superpowers | `$CODEX_HOME/.tmp/plugins/plugins/superpowers/`. The source manifest `.codex-plugin/plugin.json` declares `6.3.0`, `skills: ./skills/` and `hooks: {}`. Example instructions and frontmatter verified under `skills/{systematic-debugging,writing-plans,test-driven-development,verification-before-completion}/SKILL.md`. | Debugging, planning, TDD and completion checks. The manifest has a Codex format, but these skills did not appear as an enabled installation for this account. The source cache is only inventory evidence. Workflows which ask for subagents still require the session's permission and capability. |
| `NOT_FOUND` | Separate bundle named Agent Skills | No uniquely identifiable installed bundle or manifest under the inspected roots. | `SKILL.md` is the skill format already used by the active tools. Treat “Agent Skills” as a separate bundle only when its package identity and a compatible installation are available. Its version, hooks and dependencies are unknown. |

## Hooks and account boundaries

- Ponytail's Codex manifest points to `hooks/claude-codex-hooks.json`. `hooks/list` reported `sessionStart`, `userPromptSubmit` and `subagentStart` enabled and trusted in this account before the handoff. The master uses the discovered skill, with no extra hook installation or trust change. Another account may have different hook settings and can still use the skill text if discovered.
- `graphify hook status` found no Graphify Git hooks or merge driver in Monster2. The master uses targeted commands directly, without a watcher, remote graph export, Git hook or automatic rebuild.
- This skill has no lifecycle hooks. Skill Creator has no required hook. Superpowers' inspected Codex source manifest contains an empty hook map, and no Superpowers hook was observed in the active account.
- Inspected the repository `.agents/skills`, readable user skill directories and plugin caches, relevant OpenCode/Claude locations, and installation paths under `/home/quagmihn`, `/opt` and `/usr/local/share`. `/root` was not traversable by this account. Other accounts and other `CODEX_HOME` values require their own read access. Authentication files, environment secrets and session logs are outside discovery scope.

## Recheck on another checkout or account

Use the current Codex skill picker, or App Server `skills/list` with the repository cwd and `forceReload: true`. Use `hooks/list` to distinguish packaged hooks from active/trusted hooks. For CLI plugins, look for an enabled entry in `codex plugin list`; a marketplace listing or a YAML-valid `SKILL.md` alone is insufficient. If an optional skill fails discovery or its executable is absent, use the workflow's built-in fallback. Add a reference only after validating the target path and actual capability.

## Local verification

- Skill Creator's validator passed after removing the leading blank line before the master frontmatter. App Server then returned `monster2-orchestrator` as enabled with repository scope.
- A scratch AST graph built from four Python files produced 77 nodes and 169 edges. The dispatcher to Arena handler call was confirmed by Graphify query and checked against the source checkout.
- A fresh `codex exec --ephemeral --disable hooks --sandbox read-only` run with the literal `$monster2-orchestrator` prompt applied the read-only workflow and opened Graphify and Ponytail Review. It reported Arena 277 → ACK 51 with source locations. Hook compatibility was checked separately via `hooks/list`.
- `scripts/check-env.sh` passed from outside the checkout, rejected invalid arguments and missing test DSN, and passed the optional `doctor test` path on `monster2_test_db`. This verification did not implement or deploy gameplay.
