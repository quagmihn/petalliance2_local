## Production Verification Requirements

- The canonical project workspace is `/home/quagmihn/Project/monster2_rebuild/`.
- The canonical server launcher is `server/run_all.sh`.
- The intended production database is `monster2_db`.
- Temporary worktrees and test databases may be used during development.
- Successful tests in temporary environments do not constitute successful production deployment.
- Integrate validated changes into the canonical project workspace.
- Verify that the production launcher starts the intended updated implementation.
- Verify the actual running process, source revision, and database connection.
- Perform relevant end-to-end gameplay checks through Waydroid whenever available.
- Verify persistence after logout, login, and server restart where applicable.
- Back up production data before risky migrations.
- Never silently substitute a test database for production verification.
- Report test and production verification results separately.
- If production verification is blocked, report the task as partially completed rather than fully passed.

## Gameplay handoff

- Start with the [project README](README.md), then resume from [Execution checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md) and [Implementation backlog](docs/reconstruction/IMPLEMENTATION_BACKLOG.md).
- Seven-day claims and diamond offers share the time window based on `characters.created_at`. The installed APK closes the event after seven elapsed days. Keep tests on `monster2_test_db` and use a controlled clock for day boundaries.
