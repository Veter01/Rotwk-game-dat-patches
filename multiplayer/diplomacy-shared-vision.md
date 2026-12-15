# Refresh shared vision when alliances change

**Reference release:** `Ennorath_Diplomacy_Roster_and_Crash_Fix.zip and later diplomacy releases`

## Purpose

Immediately reveal the new ally's buildings and units on an alliance, and remove shared sight after betrayal. Updating only moving troops can leave the map inconsistent, while failing to invalidate remembered buildings can leave them visible after a break.

## Native implementation

After updating both players' relationship tables, visit the live objects owned by each player. For each object, update the other player's contribution to the shroud/visibility grid using the native spatial footprint and visibility structures. Perform the operation in both directions. Include stationary structures, not only AI-controlled mobile entities.

When breaking an alliance, remove the exact recorded contributions; do not replace the entire visibility map, because other friendly sources may still reveal the area. If fog/ghost rendering is enabled, clear the remembered representation of a formerly allied building only when the viewer no longer has current sight of it. Preserve legitimate vision from the viewer's own units and other alliances.

The reference implements this in apply_relation, change_vision and forget_unseen_building, visiting each player's owned objects through native 0x6ABABD. It reuses the shroud manager and checks its existence before accessing the grid.

## Test

Place one player's base entirely outside the other's sight. Accept an alliance while all buildings are stationary; verify both bases are revealed, including buildings that existed before acceptance. Break the alliance; verify loss of borrowed sight, including structures and minimap objects. Keep a scout in view for one building and verify it remains correctly visible. Repeat for three participants and rebuild/destroy a structure.

## Implementation references

`work/diplomacy/diplomacy.c` (apply_relation), and verify.py. A real network game with fog enabled is the decisive verification.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
