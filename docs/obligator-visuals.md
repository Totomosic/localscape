# Optional Obligator visuals (revision 233)

This page covers the legacy, visuals-only installer. For the combined upgrade with attack sounds, tome and crossbow projectiles, and shards, use [the item pack](item-assets.md).

Without a local visual pack the existing Swift blade placeholder continues to work. A supplied pack switches it on for **both** 34715 and 34717, including ground/inventory mesh, both equipped body models, ready/walk/run, block, Thrust and Smash, and the charge/body-specific Thrust effect. No changes to damage, reach, charge state or tick costs. All players on a server use the same packed cache.

## Prepare locally

Use art you own or have explicit permission to use in this server. No art is bundled, fetched or licensed by this repository. Having a game cache on disk is not a grant of permission to use or redistribute its contents. Never commit the pack or any generated cache.

From the workspace root of an installed revision-233 checkout, update the pinned RSMod submodule, then **stop the server and its restart loop**. Run this as the same OS account you use to run the server (Linux/POSIX):

```bash
./tools/prepare-obligator-cache /path/to/extracted-donor-cache
```

That is the entire one-off preparation: the script runs `prepareObligatorAssets` and `packCache` in a temporary workspace, checks the overlay marker and all four output cache indexes/data, then installs the prepared caches. It does not download game art, change vanilla, start a server, or touch deploy/setup hooks. Start LocalScape normally afterward. Ordinary deploys should retain `upstream/rsmod/.data/cache`; do not rebuild from a fresh empty data directory on every deploy.

- **Preview:** add `--dry-run` before the donor path. This validates the local input layout and computes the fingerprints; it runs no Gradle tasks and writes no cache.
- **Run it again:** matching source, vanilla, tracked server revision, symbol data and intact output contents skip Gradle. Changed input, damaged output, or `--force` triggers a staged rebuild. Use `--force` after uncommitted server-code changes that affect packing.
- **Roll back:** with the server stopped, run `./tools/prepare-obligator-cache --rollback`. It restores the previous local set, even if it was nonstandard. If interrupted during the brief multi-directory switch, use the same command **before starting the server**. Build/validation failures leave the previous caches untouched.
- **Storage:** allow room for a staged donor copy, overlay and three derived caches. The prior cache directories remain in the local cache's `.obligator-backups/` for rollback; remove unneeded historical backups manually only after verification. Keep normal backups as usual.
- **Server safety:** the script checks for the same-checkout server/watchdog and reserves the configured game port without accepting connections. If the real server binds a different port, supply `--port PORT`. Do not launch or deploy concurrently.
- **Build tools:** use the installed checkout's Java 21 and Gradle wrapper; a first Gradle/dependency download may be needed. If a matching preinstalled Gradle distribution is required on an offline host, set `LOCALSCAPE_GRADLE_HOME` to its installation directory (the script checks its version against the wrapper).
- **Advanced:** `./dev prepare-obligator-assets /path/to/source` remains the import-only low-level command. Unlike the one-off script, it neither repacks nor manages rollback; do not run it in addition to the one-off command.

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
