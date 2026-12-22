# Optional Obligator visuals (revision 233)

Without a local visual pack the existing Swift blade placeholder continues to work. A supplied pack switches it on for **both** 34715 and 34717, including ground/inventory mesh, both equipped body models, ready/walk/run, block, Thrust and Smash, and the charge/body-specific Thrust effect. No changes to damage, reach, charge state or tick costs. All players on a server use the same packed cache.

## Prepare locally

Use art you own or have explicit permission to use in this server. No art is bundled, fetched or licensed by this repository. Having a game cache on disk is not a grant of permission to use or redistribute its contents. Never commit the pack or any generated cache.

1. From an existing, installed revision-233 LocalScape checkout, update the pinned RSMod submodule. Stop the server **before repacking or toggling the overlay**. Keep normal backups.
2. Run `./dev prepare-obligator-assets "/absolute/path/to/licensed/cache-or-pack"` from the workspace root. This reads a local directory, copies the vanilla disk cache into a private staging directory, builds an overlay and reads each new file back before promoting it. It refuses a pre-existing overlay, occupied IDs, incompatible inputs and incomplete frame dependencies. It does not edit vanilla, download files, start the server or repack production.
3. From `upstream/rsmod`, run `./gradlew packCache`, then start the server normally. Repacking replaces the normal game/js5/enriched **derived** caches. Do not use a previous derived cache with a different overlay.
4. To return to placeholders, stop the server, move `.data/cache/obligator-233` (under RSMod) outside the cache directory, run `./gradlew packCache` and restart.

## Local pack contract

Supply either an unzipped, **licensed** compatible disk-cache directory containing `main_file_cache.dat2` and its indexes, or a loose pack at `ARCHIVE/GROUP/FILE.bin`. The disk-cache path performs dependency selection, ID remapping and conversion automatically; no manual extraction is necessary. It opens only a temporary copy, reads no encrypted assets and installs only the allowlist below. An arbitrary newer revision is not guaranteed compatible. Loose files must be uncompressed. Reserve about the combined size of the vanilla and supplied disk caches in free space for staging.

| Archive/group | Files / meaning |
| --- | --- |
| 7 / model ID | file 0; inventory 51419, 51420 → local 62000, 62001 (the original IDs collide in 233); worn 62543/62544 charged, 62545/62546 uncharged; effect meshes 62097/62098. Untextured type-3 geometry. |
| 2 / 12 | 15118–15123 body 0: ready, walk, back, run, Smash, Thrust; 15126–15131 equivalents for body 1; 15133/15134 block. Effect sequences 15125/15132. No 15124. |
| 2 / 13 | 4423–4426: charged/uncharged body 0 then charged/uncharged body 1. Input form model opcode 3/u32, sequence opcode 2/u16, optional lighting, terminator. Only the model field is rewritten to 233's opcode 1/u16. |
| 0 / frame group | 14668–14678, 14589, 14587. Supply the frame files referenced by the sequences. |
| 1 / base ID | File 0 of 0 (must match existing player skeleton; not overwritten) and 2678 (effect skeleton). |

The item itself is configured through **revision 233** object builders, not by injecting an incompatible later revision's object definition. The same forward animation backs turn/sideways variants; backwards movement has its own animation. Smash has no thrust effect. Combat sounds remain the existing server sounds.

## Visual acceptance before deployment

Use a clean client cache connected to your local test server. For both body types and both item IDs: compare the inventory and ground model, wield and rotate through four orientations, idle, turn, walk forward/back/sideways, run, receive a block, and use both Thrust stances plus Smash. Observe the player from a second client as well. Thrust should play the matching effect; Smash should not. Verify other weapons and the two unrelated original models at 51419/51420 are unchanged. Log the exact pack and client version; passing the structural checks does **not** certify visual parity.
