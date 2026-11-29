# Super Evolution acceptance

The official private-local launcher enables `LOCAL_SUPER_EVOLUTION_RELATION_OPTIONAL=1` by default. Set it to `0` in `server/config/local-play.env` to restore strict Relation rules. The policy is also available for explicit isolated test runs with private checkout enabled. The explicit `production` and `play` profiles remain strict. The server sends a boolean capability in the existing Pet JSON. The patched APK reads it for both button eligibility and confirmation. A missing capability leaves the original Relation requirement in force.

The original button calls `PetEducationMgr.getPetCanEvolution` in `PetEducationMgrC.lua`. It requires five stars on the source and all configured Relation slots occupied by five-star helpers. The confirmation in `PetEducationMgr.lua` repeats the Relation check and also rejects equipped helpers. The server formerly required each configured helper to be owned, unused in formation, bound to the source, unequipped, and exactly five stars before it could consume that helper. Katty has nine such slots. A missing or lower-star helper locks the button before 729 can be sent.

The updated client checks the selected branch's level, stars, costs and source binding. The server independently validates the configured branch and target assets, owned source, level, five stars, inventory and wallet under one transaction. In local optional mode it releases existing helper bindings and preserves all helper Pets and equipment. Main Pet UID, level, EXP, training stage, formation slot and existing skills persist. Super Evolution resets the main star count to zero and exposes the configured optional replacement skills. Strict mode continues to consume eligible helpers. An equipped helper also remains a strict blocker.

LOCK EPIC PART is optional skin preservation and costs 50 diamonds when selected. A compatible existing skin is required by the server. Waydroid reproduced 729 with `bProtectSkin=1` on a skinless Pisces. Its 728 returned code 1 and charged nothing. The client now disregards an invalid lock and only offers the toggle for an existing compatible skin. The Pet Education view also handles missing body height metadata for X·Pisces.

## Configured branch prerequisites

All 16 valid Super Evolution routes use choice 1, level 55 and a five-star source. The helper IDs below are templates in strict Relation slot order. The owned UID can only be established against the selected character. Local optional mode waives these helper slots for every listed branch.

| Source | Target | Gold | Item costs | Strict helper templates |
| --- | ---: | ---: | --- | --- |
| 69 Salvaton | 20001 | 5,000,000 | 10 ×50, 134 ×50 | 13, 10, 77, 56, 38, 21, 35, 72, 33 |
| 76 Ignis | 20002 | 5,000,000 | 10 ×50, 132 ×50 | 1, 94, 15, 35, 73, 56, 33, 69 |
| 182 Avu | 20011 | 1,000,000 | 11 ×50 | 67, 28 |
| 192 Bartelli | 20016 | 10,000,000 | 10 ×50, 138 ×50 | 13, 10, 65, 68, 72, 72, 88, 190 |
| 201 Belle·God | 20010 | 5,000,000 | 10 ×50, 139 ×50 | 117, 110, 190, 192, 118, 109, 132, 180, 206, 122, 102, 122, 210 |
| 207 Elise | 20004 | 5,000,000 | 10 ×50, 138 ×50 | 129, 59, 30, 46, 36, 97, 122, 199, 115 |
| 208 Katty | 20003 | 5,000,000 | 10 ×50, 136 ×50 | 67, 15, 54, 106, 13, 114, 108, 190, 76 |
| 211 Aries | 20005 | 5,000,000 | 10 ×50, 139 ×50 | 51, 13, 114, 54, 106, 108, 118, 76 |
| 212 Taurus | 20006 | 5,000,000 | 10 ×50, 133 ×50 | 105, 196, 25, 99, 78, 82, 13, 65, 74, 199, 115 |
| 215 Cancer | 20007 | 5,000,000 | 10 ×50, 139 ×50 | 151, 53, 70, 89, 30, 104, 122, 118, 116 |
| 217 Virgo | 20008 | 5,000,000 | 10 ×50, 135 ×50 | 18, 86, 66, 5, 78, 23, 117, 192, 110 |
| 223 Pisces | 20017 | 10,000,000 | 10 ×50, 133 ×50 | 67, 15, 30, 46, 36, 97, 109, 122, 102 |
| 227 Hamlett·God | 20009 | 5,000,000 | 10 ×50, 138 ×50 | 118, 109, 123, 108, 115, 206, 190, 192, 122, 102 |
| 229 Athena·God-Swift | 20012 | 5,000,000 | 10 ×50, 138 ×50 | 212, 211, 213, 215, 216, 217, 218, 220, 221, 219, 222, 223 |
| 230 Athena·God-Guard | 20013 | 5,000,000 | 10 ×50, 138 ×50 | 212, 211, 213, 215, 216, 217, 218, 220, 221, 219, 222, 223 |
| 231 Yuki | 20014 | 5,000,000 | 10 ×50, 138 ×50 | 212, 211, 213, 215, 216, 217, 218, 220, 221, 219, 222, 223 |

## Isolated gameplay

Waydroid Android user 12 used the dedicated APK alias and `monster2_test_db` as role `quagmihn`. The caller was QA character 834. Each case used a level 70 five-star source at stage +35, with just one bound two-star helper. Katty UID 19480 became X·Katty 20003 and Pisces UID 19482 became X·Pisces 20017 through the real 729/728 flow. The database recorded total deductions of 15,000,000 Gold, item 10 ×100, item 133 ×50 and item 136 ×50. The four Pets retained their UIDs and both helpers remained owned and unbound. Both new forms were visible in their original support slots after cold relogin. The strict and local PostgreSQL tests also cover missing level, star, Gold and item conditions, request replay, and forced strict profile behavior.

[Isolated formation after cold relogin](../../artifacts/super-evolution-20261129/test-cold-relogin-formation.png)

## Official private-local runtime

Status `PRODUCTION_WAYDROID_VERIFIED`.

Waydroid used `com.petalliance2.sea` version 7, SHA256 `174dbd6b96e5f98ac9951c0105f1898e6837ebc60b45e1417f049eb3e11f7ddd`, with the official launcher at commit `dc14300741eff14e8c871440f1d9c74f78c2da16`. An independent cold device login on Android user 12 returned account 75, controlled QA character `PandaGuideQA` 7, from `monster2_db` as role `monster2`.

| Source and UID | Target | Relation at request | Result |
| --- | --- | --- | --- |
| Katty 208, UID 1516, level 70, five stars, stage 35 | 20003 | One of nine slots linked, helper UID 1517 was two-star | 729 sent, 728 code 0 at 10:26:16 local time |
| Pisces 223, UID 1518, level 70, five stars, stage 35 | 20017 | One of nine slots linked, helper UID 1519 was two-star | Tapping the incompatible Epic Part lock did not set protection. 729 sent with protect=0 and 728 code 0 at 10:27:41 |

Gold moved from 15,079,530 to 79,530. Item 10 fell by 100 and items 133 and 136 by 50 each. Diamonds stayed at 157,133. Both helpers remained owned at two stars and were unbound. Main Pets retained level 70, EXP 3,566,100, training stage 35, their initial skills and their formation slots. Both forms were rendered in the same support slots after a cold login at 10:29:54. The X·Pisces status page displayed its model and updated attributes after reopening.

Production character `minh` was verified read-only as account 6, character 2, level 70. Its Katty UID 51 was already template 20003 before this cycle. The two controlled live evolutions were carried out on QA character 7.

[Official Katty button and fees](../../artifacts/super-evolution-20261129/official-katty-ready.png)

[Official X·Pisces status after cold relogin](../../artifacts/super-evolution-20261129/official-pisces-result.png)

[Official cold relogin formation](../../artifacts/super-evolution-20261129/official-cold-relogin-formation.png)
