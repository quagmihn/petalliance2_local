# Gacha rarity

`PokemonInfo.Init` supplies the UI colors. `PetEducationMgr` supplies the
rank icons. The acquisition column counts valid skill pools.

| Tier | Client grade | UI color | Discovered | Valid for acquisition |
| ---: | --- | --- | ---: | ---: |
| 1 | C | Green | 67 | 16 |
| 2 | B | Blue | 28 | 27 |
| 3 | A | Purple | 41 | 38 |
| 4 | S | Gold | 47 | 45 |
| 5 | SS | Orange | 23 | 22 |
| 6 | SSS | Red | 46 | 46 |

The target APK orders orange before red. Panda is Grade A, tier 3. Senior's
only Pet in the supplied ordinary pool is tier 5 and falls outside the requested
Gold cap. Supreme's supplied ordinary pool contains only items. The Pet
catalog has usable templates in all six tiers. Usability does not establish
which machine can select a template or its probability.

Senior's four other directly linked groups contain zero Pet entries.
Supreme's normal-ten group has one tier 5 Pet. Its other directly linked
groups contain no Pet entries. The available links therefore provide no
eligible Senior Pet under the cap and no red Supreme Pet.

The local runtime policy applies the Senior cap before any ordinary free,
x1 or x10 roll. Gold permits the capture balls with green, blue and purple
item frames, which are IDs 2, 3 and 1 respectively. Supreme accepts Pet
rewards. The old `target_draw.json` preset fails preflight because it lacks
eligible Pet guarantees. The other bundled catalogs retain the relative
weights of eligible entries after applying the policy. English runtime
name checks exclude templates 184 and 10003 from the expanded Pet draws.

Each character and banner has its own consecutive-miss counter. A regular
free pull counts once, and x10 evaluates its ten entries in order. The
twentieth pull forces a prize from the banner's highest Pet grade. A Gold
ball joins that tier when its configured display frame matches the top
Pet grade. Any qualifying result resets the count. Old saves start at 0
and the two scripted tutorial draws retain their own receipts. The local
client supplies an operation key for ordinary Pet draws and gets no extra
award or counter update if it resends the key.

[Current pools and limitations](GACHA_POOL_MATRIX.md)
