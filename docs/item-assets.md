# Optional item graphics, projectiles and sounds (rev 233)

The combined pack extends the original Obligator visual overlay. Installing it is separate from deploying code: without a pack the game keeps its fallback visuals; with an existing Obligator-only pack it retains that appearance without activating missing sound or projectile IDs.

## Install or upgrade an existing Obligator-only pack

Use the pinned RSMod checkout and **a compatible donor you own or have permission to use**. No game assets are included in the repositories. Tested donor data format: revision 243, OpenRS2 reference 2806. Accepts an extracted disk cache or the exact allowlisted uncompressed records at `archive/group/file.bin`. Do not publish input or generated caches.

Stop the game server and its watchdog. In the installed LocalScape workspace, as the server account:

```sh
./tools/prepare-item-cache --dry-run /path/to/compatible-donor
./tools/prepare-item-cache /path/to/compatible-donor
```

The preview checks input layout and hashes but does not validate every donor record. The actual install imports and validates the assets and their dependencies, repacks both client and server data, and atomically switches each staged directory under a shared recovery journal. Vanilla and donor data are untouched. Allow space for an input copy and four output caches (plus prior snapshots). A repeated run with identical code, inputs and outputs does not rebuild. Start the server normally after the command succeeds. Use a clean local client cache to validate the upgrade.

To restore the preceding cache set, stop the server/watchdog and run `./tools/prepare-item-cache --rollback`. This also recovers interrupted promotions. Old and new tools share backup history and locking; do not run them or deploy concurrently. An explicit `--force` is required to replace a combined pack with an Obligator-only pack. Do not manually create markers or remove backups before validating the result. The checkout’s pinned Java/Gradle requirements and optional port override are [the same as before](obligator-visuals.md).

## Acceptance checklist

- **Obligator:** both charge states, both Thrust stances, and Smash. Verify attacker-side sound layers and delays; do not mistake a missing radius sound for observer audio. Existing reach, charges, cleave and attack cooldown must not change.
- **Zorya’s tome:** charged and uncharged icons, equipped appearances on both body types, normal attack and Flow. Check the appropriate cast and travelling projectile for each, impact on a hit, and the normal splash on a miss. Compare projectile arrival with the damage tick, not just its colour. See the per-weapon patch for confirmed vs inferred timings.
- **Ascension crossbows:** equipped/ground/inventory presentation, alternating hands and projectile seen by a second player, ordinary attacks against player/NPC targets, and the local saved-loadout fallbacks. The existing loadout identities and damage rules are retained. Check an ordinary blowpipe separately.
- **Ascension shards:** ID 34669 uses the native shard model and camera, remains stackable and does not gain a worn model.
- The [substitution audit](../upstream/rsmod/docs/localscape-item-art-audit.md) distinguishes intentional aliases from other items needing assets. No extra items, combat mechanics or private cache files are distributed.
