# Monster2 project context

The entries below link to the canonical checkout from this reference directory. Read the root instructions first. Dates, versions and runtime claims in historical reports must be matched to the current revision and environment before reuse.

| Need | Open only the relevant files |
| --- | --- |
| Repository rules and handoff | [AGENTS.md](../../../../AGENTS.md), [README.md](../../../../README.md), [execution checkpoint](../../../../docs/reconstruction/EXECUTION_CHECKPOINT.md), [backlog](../../../../docs/reconstruction/IMPLEMENTATION_BACKLOG.md) |
| Launcher and runtime identity | [run_all.sh](../../../../server/run_all.sh), [preflight](../../../../server/launcher_preflight.py), [play instructions](../../../../server/PLAY.md), [launcher parity](../../../../docs/reconstruction/LAUNCHER_PARITY_REPORT.md), [APK manifest](../../../../server/config/runtime_client.json) |
| Wire contract | [protocol registry](../../../../docs/reconstruction/PROTOCOL_REGISTRY.md), [TCP dispatcher](../../../../server/game_socket.py), [wire primitives](../../../../server/protocol.py), [Lua serializers and decoders](../../../../decoded_lua/assets/src/Net/Proto/) |
| Catalog and persistence | [catalog parser](../../../../server/client_config.py), [configured sources](../../../../apk_extracted/assets/res/Config/), [schema](../../../../server/db/schema.sql), [database service](../../../../server/db/database.py), [content coverage](../../../../docs/reconstruction/CONTENT_COVERAGE.md) |
| Tests and runtime acceptance | [server tests](../../../../server/tests/), [QA fixture tools](../../../../server/admin/), [full runtime acceptance](../../../../docs/reconstruction/FINAL_RUNTIME_ACCEPTANCE.md), [secondary handoff](../../../../opencode_report.md) |
| Current feature areas | [Arena](../../../../docs/reconstruction/ARENA_FULL_RUNTIME.md), [Team Battle](../../../../docs/reconstruction/TEAM_BATTLE_ACCEPTANCE.md), [Laboratory](../../../../docs/reconstruction/LABORATORY_ACCEPTANCE.md), [Seven-day](../../../../docs/reconstruction/SEVEN_DAY_COMPLETE_ACCEPTANCE.md) |

The launcher serves HTTP and TCP from one checkout. `local` and explicit `production` target `monster2_db`; only `local` enables private checkout simulation by default. `test` targets `monster2_test_db` and requires an explicit DSN. `doctor` checks the checkout's configuration, expected database and APK artifact without opening listeners. It does not read the installed APK from Waydroid or establish the running process revision.

When resuming a milestone, distinguish code in the checkout from what the live processes loaded. Keep the source revision, launcher profile, DB identity, client APK hash and acceptance evidence together. Historical screenshots, private artifacts and previous local service PIDs belong to their recorded run.
