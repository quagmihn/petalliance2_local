# Seven-Day coverage and acceptance

## 2026-12-03 · Window regression

The installed version 7 APK calculates the event day from server time and the character creation timestamp. It closes the event on day 8. Commit `3143cea` had removed the matching backend cutoff, and its Lua day clamp was absent from the installed APK. Commit `4b22d25` restores the cutoff at exactly `created_at + 7 × 86400` seconds. The configured opening day and the existing transaction, reward and claim keys still apply to each offer.

| Acceptance | Evidence |
| --- | --- |
| DATABASE_TESTED | 173 tests passed. Controlled timestamps cover all seven daily gifts and diamond offers, insufficient funds, expired free and paid requests, and concurrent duplicates. At expiry the paid request leaves both wallet and Pet count unchanged. |
| TCP_TESTED / WAYDROID_VERIFIED | Official `test` profile on `monster2_test_db`. UI requests 391 for Day 1 gift 1 and offer 23 both returned ACK 390/code 0. PostgreSQL saved item 38056 ×5, 10002 ×1 and 154 ×1, plus one template-116 Pet for 800 diamonds. Wallet 1,000 → 200. The Completed state and balance persisted after fully closing and reopening the APK. |
| Production Waydroid, expired state | Cold login on `monster2_db` after the official launcher restart. The tab showed “This event has ended”. Tapping the expired claim and offer did not send request 391. PostgreSQL snapshots matched for the wallet, claim keys, inventory, and Pet identities. An eligible production claim or purchase remains pending because all five characters were outside the window. |

Private runtime evidence is in `~/.local/state/monster2-seven-day-20261203/`, including `qa-free.png`, `qa-deal.png`, `qa-after-relogin.png` and `qa-event-wire.log`.

## Configured coverage

`SevenDayInfo` contains 111 rows. The server implements 31 from five objective types. The valid rewards for all 31 rows passed config validation.

| Type | Rows | Authoritative requirements |
| --- | ---: | --- |
| Daily gift (1) | 7 | Character age and claim state |
| Adventure clear (3) | 5 | Configured difficulty clear flags from `character_adventure_clears` |
| Diamond offer (7) | 7 | Character age, claim state and configured diamond price |
| Character level (10) | 8 | Persisted level and claim state |
| Pet collection (36) | 4 | Count of owned Pets at the configured exact grade or any grade |

Requests use 391/390. Day 1 free gift and the 800-diamond day 1 offer both succeeded through Waydroid on QA 834. The paid reward created Pet 116 and the wallet fell by 800. A repeat claim was rejected. PostgreSQL tests advance a controlled clock through all seven days, checking correct prices, grants, repeat rejection and the seven-day expiry. The character creation timestamp remains the basis for the event on the playing account.

The other 80 objective rows require authoritative feature counters or gameplay systems. Extra server-saved counters, long-expired activity schedules and separate original recharge milestones remain to be reconciled before enabling those rows.
