# Adventure batch validation

## Nghiệm thu production · 2026-12-06 · Normal 24–28

| Adventure | Tương tác đã chơi | Thưởng clear |
| --- | --- | --- |
| 24 The Tower | Sáo `2998/3079`, dọn chướng ngại `722/746`, hai Trainer, ba tầng | 114 EXP, 10 bạc, vật phẩm 10003 và 42 |
| 25 Wastland | Hai Trainer, vàng, rương và portal | 116 EXP, 10 bạc, vật phẩm 10003 và 43 |
| 26 Cold Forest | Hai Trainer, hai lượt vàng, rương và portal | 118 EXP, 10 bạc, vật phẩm 10003 và 154 |
| 27 Battlefield | Hai Trainer, vàng, rương và cầu thang địa hình | 120 EXP, 10 bạc, vật phẩm 10003 và 38 |
| 28 Congress | Hai lượt vàng, hai rương, đối thoại Angelino và boss kết màn 368 | 122 EXP, 10 bạc, vật phẩm 10003 và 35 |

Mỗi vật phẩm trong bảng cấp một đơn vị. ACK clear `3082/2995` và snapshot từng lượt khớp các phần thưởng. Cả năm có mask `15`, quest clear `20033–20037` đã nộp. World 3 tăng 9 → 24 sao. Route 45 bắt Gheist sau một lần trượt, tiêu hai Para Ball. Dark Eye mở sau `2045`. Restart launcher và cold relogin giữ kết quả. Nghiệm thu bằng APK `35475aff376475240daffd175fdc09496cb6e32bf950f7a26d221ba0e9f9a707` trên revision runtime `f65f181`. 182 test PostgreSQL đã qua. Ảnh và log thuộc thư mục state cục bộ. Các sửa trước về route, portal, thưởng và sao được tái kiểm trong quá trình chơi. [Tiến độ theo màn](ADVENTURE_AUTOPLAY_PROGRESS.json)

`python tools/audit_adventure_batch.py` walks all 290 available Adventure definitions. It checks authored geometry, reward references, event types and battle groups. There are 275 Adventures with authored geometry, 270 with resolvable configured clear rewards and 267 with no known structural errors within the audited fields. The report records individual blocked references and separate gameplay status. Event families encountered are 0, 1, 2, 3, 4, 5, 6, 7, 8, 20, 21 and 22.

Adventure completion 3082/2995 now resolves the clear award through DropInfo. Previously the code used a flat list from a different reward domain. PostgreSQL/TCP regression exercises a sequence through Adventure IDs 1–3. The official Android sequence below covers Normal Adventures 6–13 with three crowns apiece. Other event families remain open.

## Existing clears and newly activated quests

For event 19, the claim transaction can now recognize the exact configured Adventure's clear bit already stored for the character. This covers the case where the player finished the map before the corresponding quest was granted. A clear of a different Adventure cannot satisfy it. The PostgreSQL regression reproduces quest 20002 with Tunnel already completed, checks the negative path, and verifies both configured children are created at claim.

The official Waydroid cold login accepted 20002 via 400/726 and activated quests 2006 and 30004. Tunnel retained its original stored crown mask of 15 and the map flag advanced from `10-0` to `11-0`. The adjacent story node appeared as an available objective. The proof is `live-prior-clear.png`, the before/after TSV files and `final-live.log`.

The pickup audit now includes 179 cells wrapped in `DisposableInfo`, three feature pickup cells and one portal with a linked pickup condition. Adventure 6 Normal has portal wrapper 4 in floor 1 cell 270 and pickup wrapper 6 in floor 2 cell 271. The return stairs at cell 300 are a separate portal. Pickup 2998/3079 now resolves wrapped rewards and records one receipt per cell. Event 4/5 requires that receipt before transitioning the linked portal to its configured finish event. A previous event callback alone leaves the pickup eligible for recovery.

Adventure 1 Normal reproduced a re-entry lock in Waydroid. A resumed run rendered trainer cell 15 again after the win was committed, and a new 136 received 210 code 1. The server now projects completed cells using the active run's battle and reward receipts. The QA client returned to the same Adventure and cleared with crown mask 13 stored for that run. The lifetime crown mask uses the existing merge rule. The optional local client override uses `restoredGoals` to populate the in-run objective counters.

The authored direct and wrapped wild layouts have zero encounters with configured capture attempts. The PostgreSQL integration test substitutes configured wild group 57 in a QA fixture, verifies a missed ball leaves more attempts and checks that successful capture grants one Pet and remains idempotent after reconnect. The World capture regressions run separately in the full suite.

## Sequential graph and current playtest

`python tools/audit_adventure_batch.py --progress docs/reconstruction/ADVENTURE_AUTOPLAY_PROGRESS.json` refreshes the graph while preserving recorded playtest evidence. It resolves 10 worlds, 1,112 world nodes and 290 Adventure definitions. The Adventure IDs are partitioned into 102 Normal, 95 Elite and 93 Hero definitions by the client difficulty offset. Team node references appear separately in the world graph. World node associations identify which of these rows are actually exposed in the world UI.

The audit records floor dimensions, events, exits, prerequisites, configured unlock quests, dependent world nodes, cross-world transitions, route assets and next Adventure IDs. Of 290 definitions, 275 have complete SceneInfo geometry, 270 also have resolvable clear rewards, and 267 have no known structural reference error. Within the 275 authored grids, all configured trainer, wild and NPC references in the audited fields resolve. Item-event references and reward plans resolve in 272. The audit loaded 747 quest definitions and mapped clear and unlock quests for 289 Adventures. Spider Town 9999 is the remaining definition without a direct world node association. Referenced route assets are present. The audit flags event families needing acceptance on 145 authored maps. The 23 structurally blocked definitions include 15 with incomplete geometry.

Waydroid on the isolated launcher genuinely cleared Jungle Normal, Adventure 6, with mask 15. Cut skill family 36 removed floor 1 cell 258 through 722/746. Shawn's trainer encounter finished through 136/210 and 263/186. Stair cell 270 took the player to floor 2. The sword pickup at cell 271 used DisposableInfo 6, item event 13, and returned the configured reward through 2998/3079. The return stairs at cell 300 brought the player back to floor 1. Coin 245 and chest 248 also awarded successfully. The linked event vector `[4,6]` was accepted through 4/5, and exit 251 completed the run through 3082/2995. The floor and completion evidence is stored with the session artifacts.

Authored Adventure captures with positive attempt counts remain absent from this APK snapshot. The earlier isolated fixture and World capture regressions cover those contracts. The official sequence uses authored data.

[Machine-readable graph and progress](ADVENTURE_AUTOPLAY_PROGRESS.json)
[Jungle test evidence](../../artifacts/adventure-autoplay-20261129/test-jungle-crowns.png)

### Route 10 and the official Jungle replay

World 1 node 28 has gift event 1009 and active quest 2009. On the old runtime the real gift click sent 3133, got 3132 code 0 and persisted progress `[1]`. The client received no quest update and left Jungle locked while it stayed in the scene. A later quest refresh could still complete it. The shared gift handler now follows 3132 with the configured single-quest update 767, so `QuestInfo.update` submits 400 immediately. Waydroid on the test runtime accepted 726, granted DropInfo 11003 (item 10001 ×50 and item 20174 ×1) once and activated 20004 without relogin. The official QA replay retained the original earned receipt and did not reset the committed quest.

On official `monster2_db`, QA character 7 unlocked and entered Jungle Normal. The first-floor cut and both authored trainers passed. On floor 2 the player legally pushed three stones to fill the three holes, beat Guard and obtained the Sword in Stone from cell 271 as item 10004 ×1. The player returned through stairs 300, collected coin 245 and treasure 248, sent event vector `[4,6]`, and cleared through exit 251. The client submitted crown mask 15 and PostgreSQL stored mask 15. The configured clear gave 70 EXP and the advertised items. Quitting the result screen committed quest 20004 and opened Route 11 with quest 2010 active at `map_lock=17-0`.

[Official Jungle sword pickup](../../artifacts/adventure-autoplay-20261129/official-jungle-sword.png)

[Official Jungle clear](../../artifacts/adventure-autoplay-20261129/official-jungle-clear.png)

[Quest 2010 at the next world route](../../artifacts/adventure-autoplay-20261129/official-route11-unlocked.png)

### Puzzle, Trap and Broken Road on the official launcher

| Normal Adventure | Official Waydroid actions and result | Quest and next access |
| --- | --- | --- |
| 7 Puzzle | Cut 317, 319 and 323. Trainer 307, pickups 326 and 330, and coin 305 resolved. Exit 3082/2995 stored mask 15 and granted the configured clear rewards. | Quest 20005 committed. World 1 gift event 1012 at node 39 sent 3132 followed by 767. Quest 2012 immediately committed through 400/726 and granted DropInfo 11004 once. Trap opened. |
| 8 Trap | Trainer 412, chest 408 and coin 420. Exit stored mask 15. Cold relogin showed three crowns. Replay kept the existing pickup receipts and awarded no duplicate chest or coin. | Quest 2013 had a self-referencing prerequisite. The loader used the single authored incoming edge from 2012. The saved quest committed after cold login. The replay completed quest 20006 and unlocked Route 15 at `map_lock=23-0`. |
| 9 Broken Road | Detection moved trainer 495 to the player. Adjacent interaction with boss 501 completed the final battle. Chest 499 and coin 509 awarded. The victory screen showed three crowns, 76 EXP and the configured DropInfo 25 rewards. Three crowns remained after cold relogin. | Earlier quest 2010 had allocated invisible guide 10051 while its declared parent 2015 was still pending. The client sent the guide first and received 726 code 1. The server now keeps the saved row and progress, defers the guide in 404 until the parent commits, then projects its actual progress. In isolated Waydroid recovery and on the official launcher, 2015 committed. On the official runtime the guide then committed. Broken Road clear committed 20007 and opened Hive at `map_lock=26-0`. |

Between Trap and Broken Road, Waydroid QA caught Ampall on Route 15, World 1 node 45, event 1014. Monster group 215 opened with three attempts. One Master Ball at the UI's 60% rate consumed one item and returned ACK 198 with template 29, UID 2053. The victory advanced quest 2014 once and the pet remained owned after cold relogin. This is a World capture. The Adventure capture evidence comes from the isolated fixture described above.

[Puzzle entry](../../artifacts/adventure-autoplay-20261129/official-puzzle-entry.png)

[Trap victory and crowns](../../artifacts/adventure-autoplay-20261129/official-trap-clear.png)

[World capture result](../../artifacts/adventure-autoplay-20261129/official-route15-capture-result.png)

[Broken Road victory and reward](../../artifacts/adventure-autoplay-20261129/official-broken-road-clear.png)

[Broken Road crowns after cold relogin](../../artifacts/adventure-autoplay-20261129/official-broken-road-cold-crowns.png)

### Hive and the first Desert route

Normal Hive 10 cleared on official Waydroid with mask 15. The player cleared the floor 1 trainer 710, chest 700 and coin 716, then used stairs 720. On floor 2, trainers 744 and 751 and the wild boss at 734 resolved. The boss, MonstrosityInfo 59, has zero capture attempts. Its defeat opened exit 725. DropInfo 28 yielded the configured clear reward and 78 EXP. Quest 20008 used DropInfo 11013 to grant one Pygon, template 67, UID 2054, and opened Desert. The cold login retained the three crowns and Pygon.

Desert's first World encounter at node 3, event 1016, opened wild group 217 with three attempts. The first Master Ball missed, consumed one ball and left two attempts. The next Master Ball caught one Xerasaur, template 153, UID 2055. Quest 2016 advanced once and committed, opening Death Valley Normal 11 at `map_lock=28-0`. This also verifies World retry behavior in the APK.

[Hive second floor](../../artifacts/adventure-autoplay-20261129/official-hive-floor2.png)

[Hive clear and crowns](../../artifacts/adventure-autoplay-20261129/official-hive-clear.png)

[Hive quest reward](../../artifacts/adventure-autoplay-20261129/official-hive-quest-pygon.png)

[Desert retry after the missed ball](../../artifacts/adventure-autoplay-20261129/official-desert-capture-retry.png)

[Death Valley unlock after quest 2016](../../artifacts/adventure-autoplay-20261129/official-death-valley-unlocked.png)

Normal Death Valley 11 cleared both floors. Heavy blocks removed the spikes and filled the pits on the path to chest 887 and stair 912. Traveller 904 and Daniel 938 advanced the configured objectives. A separate block filled a pit to reach chest 913 on floor 2. Exit 915 accepted mask 15 and delivered DropInfo 31 with 84 EXP. Quest 20021 committed, opening World 2 node 9, and the cold login showed three crowns.

[Death Valley spikes, bridge and first chest](../../artifacts/adventure-autoplay-20261129/official-death-valley-spikes-and-chest.png)

[Death Valley clear](../../artifacts/adventure-autoplay-20261129/official-death-valley-clear.png)

At World 2 node 9, the first Master Ball missed and left two attempts. The second caught Hamstinn, template 94, UID 2056. Quest 2017 committed and opened Stonehenge Normal 12 at `map_lock=30-0`. The three configured trainers at 1106, 1114 and 1122 satisfied goals 55–57. Exit 1101 yielded DropInfo 34, 86 EXP and crown mask 15. Quest 20022 committed and opened the route to Watchtower. Cold relogin retained the three crowns.

[Stonehenge trainer objectives](../../artifacts/adventure-autoplay-20261129/official-stonehenge-goals.png)

[Stonehenge clear and rewards](../../artifacts/adventure-autoplay-20261129/official-stonehenge-clear.png)

[Stonehenge crowns after cold relogin](../../artifacts/adventure-autoplay-20261129/official-stonehenge-cold-crowns.png)

### Watchtower and the end of map expansion

Watchtower Normal 13 exercised both chests (1276 and 1281), the first-floor switch, stairs 1247 and trainer cells 1287 and 1301. Selena's mission at floor 2, row 2, column 1 uses wrapper 9, cell 1282, goal 65 and DropInfo 11026. The client sent 2998 after the two trainers and the old handler refused the NPC cell with 3079 code 1. The shared handler now validates the authored NPC and mission goal, grants the configured drop in the cell receipt transaction, and serves retries from that receipt. Nina's ordinary dialogue at cell 1303 acknowledges successfully with no reward.

Isolated Waydroid fought both trainers and completed the hand-in. The official launcher's saved run retained the receipts for both wins on relogin. Selena then received 3079 code 0 and awarded 500 Gold, item 10003 ×5 and item 154 ×3. Exit 1302 cleared with mask 15 and 88 EXP. Quest 20023 committed and a subsequent relogin retained the clear and NPC receipt.

The audit found seven NPC award cells. Adventure 36 cell 6871 still has an ambiguous award ID 1003 in both DropInfo and RewardInfo and remains pending. Map expansion stopped at the user's instruction. A later set of packets from the same Waydroid QA session recorded Observatory 14 clear mask 9 and an active Tomb 16 run with trainer 1925 won. Those two maps have partial evidence. Oasis 15 has an unlocked branch with quest 20025 active.

[Watchtower floor 2](../../artifacts/adventure-autoplay-20261129/official-watchtower-floor2.png)

[Isolated Selena hand-in](../../artifacts/adventure-autoplay-20261129/test-watchtower-npc-claimed.png)

[Official world view after relogin](../../artifacts/adventure-autoplay-20261129/official-post-watchtower-world.png)

[Packet IDs, ACK results and persisted progression](../../artifacts/adventure-autoplay-20261129/runtime-evidence.txt)
## World Map star display follow-up

The [crowns and Exploration report](ADVENTURE_STAR_AND_EXPLORATION_REWARDS.md) documents the shared World Map display mismatch and overlay test. Existing Adventure acceptance statuses are independent of acceptance of this new overlay.
