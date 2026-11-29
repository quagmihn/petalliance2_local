# Connection failure root cause — 2026-11-28 P0 recovery

## Symptom

The Android client `com.petalliance2.sea` (version code 7, installed APK
SHA256 `dafb7f8c1dd5a877d6c6d07e440f5c504cb5bb125aa2389f0bd6a9cb24f4f2e3`)
was stuck at the start screen:

> "Your network is unstable, please try again later or change your network."

## Investigation timeline (2026-11-28)

### 1. Server layer — wrong endpoint/database actually serving

The official launcher (`./server/run_all.sh`) had earlier produced listeners
on the expected endpoints (HTTP `192.168.240.1:8080`, TCP `192.168.240.1:5568`
for the Waydroid bridge) but the current instance had exited. The only live
listeners found were leftovers from a `run_all.sh test` invocation:

- `python -B http_gateway.py` PID 58561 on `192.168.240.1:18080`
- `python -B game_socket.py` PID 58562 on `192.168.240.1:15568
- Their environment used `DATABASE_URL=postgresql:///monster2_test_db`
  and `GAME_PORT=15568` / `HTTP_PORT=18080`.

The client contract expects the official local profile: HTTP
`192.168.240.1:8080` and TCP `192.168.240.1:5568` against `monster2_db` as
`monster2`. The stale test-profile listeners therefore never satisfied the
client endpoint and database expectations.

### 2. Waydroid runtime layer — degraded session state

- Waydroid session was `RUNNING` but reported `IP address: UNKNOWN`.
- `/var/lib/misc/dnsmasq.waydroid0.leases` had been recreated as an empty file
  (`0` bytes), so `waydroid adb connect` failed with
  `Unknown container IP address. Is Waydroid running?`.
- Host `adb devices -l` listed no devices; `adb get-state` could not resolve a
  device.
- The container had an internal freeze/unfreeze history (`lxc-freeze` …
  `lxc-unfreeze`) around 22:24–22:56 ICT.

### 3. Repair executed

1. Stopped the stale project-owned server processes only
   (`58561`, `58562` and their `run_all.sh test` parent).
2. Confirmed no listeners remained on `8080` / `5568` / `15568` / `18080`.
3. Started the official launcher again: `./server/run_all.sh` (default `local`
   profile).
4. `./server/run_all.sh doctor` passed: source commit, Python dependencies,
   PostgreSQL pool to `monster2_db` as `monster2`, HTTP `192.168.240.1:8080`,
   TCP `192.168.240.1:5568`, advertised endpoint `5568`, APK package/version/hash
   match, local simulated payment.
5. Started the Waydroid session and relaunched the client with
   `waydroid app launch com.petalliance2.sea`.
6. Waydroid session reached `RUNNING` with bridge IP `192.168.240.1` and
   container address `192.168.240.112`; `waydroid adb connect` then succeeded
   (`192.168.240.112:5555`, state `device`).
7. Cold relaunch after `adb shell am force-stop com.petalliance2.sea` and a
   fresh `waydroid app launch` produced a full successful login exchange:

   - TCP connect → session `2c1f9ee89fad` (peer `192.168.240.112:43266)
   - `platform_login` 2130 → `PLATFORM_LOGIN_ACK` 2126 (account `6`)
   - `device_bind` 2211 → `DEVICE_BIND_ACK` 2179
   - `CG_CLIENTINFO_REQ` 131 → `GC_CLIENTINFO_ACK` 132
   - `device_login` 2156 → `DEVICE_LOGIN_ACK` 2183 (character `6:2:minh`)
   - `query_pets` 3140 → `QUERY_PETS_ACK` 3139 (multiple pet pages)

8. Gameplay traffic then flowed with successful ACKs:

   - `quest_commit` 400 → `QUEST_COMMIT_ACK` 726 + notification 404
   - `list_bulletins` 324 → `LIST_BULLETINS_ACK` 320
   - `read_info` 690 → `READ_INFO_ACK` 721
   - `get_life_skill_data` 128 → `GET_LIFE_SKILL_DATA_ACK` 181
   - `get_character_values` 770 → `GET_CHARACTER_VALUES_ACK` 747
   - `pet_skill_change` 1282 → skill/notify ACKs with `code=0`
   - `update_army` 1755 → `UPDATE_ARMY_ACK` 1756 (`code=0`)
   - `get_items` 59, `quest_list` 785, `get_my_market` 478,
     `buy_product` 481, `search_market_products` 492, `chat` 45 → all
     ACKed with `code=0`
   - HTTP discovery: `/version` 200, `/servers` 200,
     `/mxmevoListWorld?channel=android` 200 (`world 1`, ip `192.168.240.1`,
     port 5568), `/mxmevoListUserCharacters` 200 (character `minh` Level 70),
     `/isWhiteUser` 200 (`true`)

## Root cause statement

Two compounding runtime faults kept the client from establishing a usable
game session:

1. **Server-side wrong endpoint/database serving**: the live listeners belonged
   to a leftover `run_all.sh test` process bound to ports `18080`/`15568` with
   the isolated `monster2_test_db`, while the client expects the official local
   profile on `8080`/`5568` with `monster2_db`. A client pointed at the official
   endpoints therefore could not complete a session while these stale listeners
   existed, and the official-launcher instance that did serve the right endpoint
   had already exited.

2. **Waydroid runtime drift**: the session had been frozen and reported an
   unknown container address with an empty DHCP lease file, which blocked ADB
   and clean client session bring-up.

After removing only the stale processes and re-establishing a clean official
launcher instance plus a fresh Waydroid session, the same client completed a
cold login and resumed gameplay traffic with successful ACKs.

## Verification status

- `bash -n server/run_all.sh` → PASS
- `./server/run_all.sh doctor` → PASS (DB `monster2_db`, role `monster2`,
  HTTP `192.168.240.1:8080`, TCP `192.168.240.1:5568`, advertised `5568`, APK
  hash match, local payment)
- Full Python regression suite
  (`TEST_DATABASE_URL=postgresql:///monster2_test_db python -m unittest
  discover -s tests`) → 169 tests, 0 failures (after the fail-closed dispatch
  and adventure-award fixes from the same session)
- Live Waydroid cold login → all expected ACKs success (`2126`, `2179`, `132`,
  `2183`, `3139`), gameplay ACKs `code=0`
- Client-side crash / ANR / network-unstable loops → none observed in the
  captured logcat window

## Not yet covered

- Visual confirmation of the post-login MainScene and control responsiveness
  (screencap via `adb exec-out` was blocked by the read-only Android file
  system in this environment).
- A second consecutive cold login after the current one to confirm
  repeatability of the repaired path.
- Long-duration stability (>30 min) without network flap.
