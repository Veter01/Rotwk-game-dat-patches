# SPAWNS_ARE_THE_WEAPONS — let the riders attack

A moving carrier can use its spawned archers as its offensive units. The design follows the idea behind `MordorBarricade`. The existing `SPAWNS_ARE_THE_WEAPONS` flag in `KindOf` works with the added `AttachToObject` behavior and the command-forwarding path.

## Configure the carrier

1. Complete [the three-archer wagon](AttachToObject.md) and verify that the riders stay seated when the wagon moves.
2. Append `SPAWNS_ARE_THE_WEAPONS` to the carrier’s **existing** `KindOf` line. Keep all existing required flags. The example below illustrates a short list on a test carrier. Preserve your working carrier’s full list.
3. For the rider-only design, use a test carrier that has no active weapon of its own. Check inherited weapon sets as well. Keep the riders’ own weapons, targeting rules and AI intact.

```ini
KindOf = SELECTABLE CAN_ATTACK SPAWNS_ARE_THE_WEAPONS
```

Use one merged `KindOf` definition. Replacing a complete wagon’s flags with this short illustration can remove movement, classification or other required behavior.

## How orders reach the archers

The extension checks the carrier’s `SPAWNS_ARE_THE_WEAPONS` flag and attached `SpawnBehavior`. Supported commands are forwarded to live spawned units through the spawn list. Object-targeted attacks and attacks aimed at a position use different forwarding routines. Ordinary movement still belongs to the carrier.

| Order or situation | What to check in game |
|---|---|
| Attack a valid enemy within range | The wagon stops for the explicit attack and the riders fire at the requested enemy |
| Attack a position, if the unit supports it | Riders receive the requested position and use a compatible weapon |
| Move past enemies with no explicit attack order | The wagon continues moving. Eligible riders may acquire enemies automatically |
| Stop or cancel | Riders should cease the explicitly ordered attack. Their stance may later permit automatic targeting |
| One rider dies | The remaining living riders continue receiving orders |

Automatic firing while moving depends on the riders’ stance, acquisition range, weapon restrictions and movement rules. A forwarded order does not grant a weapon the ability to fire at an invalid target.

## Troubleshooting

- **No attack cursor.** Check the carrier’s existing attack capability and command setup, then the merged `KindOf` line.
- **Riders fire at will but ignore orders.** Check the flag on the carrier and `AttachToObject = Yes` in its own spawn behavior. Verify that the riders belong to this spawner.
- **Orders work but riders slide off.** Inspect [SpawnPointBoneName](SpawnPointBoneName.md) and the model’s active bones.
- **The carrier fires an extra projectile.** Inspect the active and inherited `WeaponSet` definitions. The intended example gets all its damage from the riders.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
