# Start Monster2

Start the existing Waydroid session, then run the official launcher from the
project root.

```bash
./server/run_all.sh doctor
./server/run_all.sh
```

Both commands load `server/config/local-play.env` and optional connection
settings in the ignored `server/.env.production`. Restrict that file to mode
0600. PostgreSQL defaults to the socket in `/run/postgresql`. The launcher
verifies `monster2_db` and role `monster2` before serving traffic.

The default Waydroid host is `192.168.240.1` with HTTP 8080 and TCP 5568. If
the bridge is unavailable, the launcher reports the loopback binding.
Start Waydroid and restart the launcher before testing Android. Ctrl+C stops
both children. `doctor` checks the current checkout, connection and catalog
hashes. Use the APK listed in the
[runtime manifest](config/runtime_client.json) and verify the installed hash.

## Gameplay checks

Play on an existing local character. Keep progression and transaction checks
on the official launcher. Compare client input and ACK with PostgreSQL, and
verify persistence by cold relogin. Legacy database fixtures in `server/admin`
and `server/tests` keep their disposable-database guards. The daily unit suite
runs with `TEST_DATABASE_URL` unset.

Before a necessary reset, archive the exact database with
`pg_dump --format=custom` into a private location outside Git. Check its format
with `pg_restore --list`, decode it with `pg_restore --file=/dev/null` and
record its checksum. A full recovery uses a chosen restore target and data
verification. Keep the production backup until that recovery is no longer
needed.

## Local draw and payments

The local preset selects `server/config/expanded_play_draw.json`. The
launcher validates its reward references before opening the ports. Quest
10010 owns one scripted free Supreme Panda draw. Ordinary x10 draws
make ten selections from the machine's configured local weighted pool.

Simulated checkout and M-PASS use the local reward ledger. To disable
simulation, set `LOCAL_PAYMENT_SANDBOX=0` in `server/.env.production`.
Preflight allows simulated checkout only on loopback or the private Waydroid
bridge. Keep APKs, backups, environment files and signing material outside Git.
