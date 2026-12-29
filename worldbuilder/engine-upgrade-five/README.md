# ROTWK WorldBuilder • Engine Upgrade Five and model preview

**Ennorath · 29 December 2026 · editor test build**

This update lets WorldBuilder read the new INI blocks in the *Engine Upgrade Five* specification and use `ModelOffset` and `W3DScale` when building a model's draw matrix. It starts from the updated 26 December editor. The original unit search, command slots, upgrade masks and earlier INI extensions stay in place.

**The two inputs represent different stages of development.** The supplied 28 December `game.dat` contains the two draw fields. It lacks the new Ability Lock registrations and several other Upgrade Five names. The editor accepts those definitions in preparation for a game build that implements them. Installing this editor alone cannot enable ability locking, morphing or other simulation changes in ROTWK.

## Build or install

- [Build the editor from the original pair](Build.md) using [the Python builder](src/build.py) and [the x86 source](src/editor.s).
- [Install the patched editor or roll back](Build.md#install-or-roll-back) if you already have the executable.
- [Run the offline checks and Windows test plan](Verification.md). Use a copy of a map for your first test.

## Engine Upgrade Five

The numbers correspond to the eight items in the design. Each guide explains where a feature belongs, how its editor support works and how to verify it.

| Item | Guide | Editor result |
| ---: | --- | --- |
| 1 | [LevelGrantSpecialPower](guides/LevelGrantSpecialPower.md) | Reads `AttributeModifierTargets`, `AttributeModifierFilter` and `TargetFX` |
| 2 | [FireWeaponUpdate](guides/FireWeaponUpdate.md) | Parses `ModelConditionTrigger` in the outer update block |
| 3 | [PortraitUpgrade](guides/PortraitUpgrade.md) | Accepts `RespawnButtonImage` alongside the existing portrait fields |
| 4 | [DamageNugget](guides/DamageNugget.md) | Reads `DeathTypeLikeNormal` as a Boolean |
| 5 | [Experience from transported hordes](guides/Horde-Experience.md) | Existing editor syntax checked. XP transfer requires game logic. |
| 6 | [Mounted archers firing on the move](guides/Mounted-Archers.md) | Existing condition names checked. Animation selection requires game logic. |
| 7 | [AbilityLockSpecialPower](guides/AbilityLockSpecialPower.md) | Registers a new behavior with 60 shared and 14 additional field names |
| 8 | [AbilityLockNugget](guides/AbilityLockNugget.md) | Parses a nested weapon block and returns to the next weapon field |

## Draw settings and earlier extensions

| Guide | Editor result |
| --- | --- |
| [ModelOffset](guides/ModelOffset.md) | Applies a local X/Y/Z offset to a temporary render matrix |
| [W3DScale](guides/W3DScale.md) | Scales the three basis vectors of the preview model |
| [Existing editor extensions](guides/Existing-Extensions.md) | Identifies the input editor's search, display flags, conditional modifiers, rider settings and additional flags |

## Reading the examples

Merge each fragment into a working definition. Preserve its other fields, keep module tags unique and substitute names defined by your mod. A successful editor load confirms that WorldBuilder can read the definition. Test actual ability effects with a compatible game executable.

The source package contains no game binaries. The builder works on the exact pair identified in [Build.md](Build.md#input-and-output-files). It writes a new editor file and leaves both inputs untouched.
