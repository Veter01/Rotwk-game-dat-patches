# Ennorath engine upgrades for Rise of the Witch-king

This guide covers the INI extensions in Ennorath’s modified 32-bit `game.dat` for *The Battle for Middle-earth II — The Rise of the Witch-king*. Each page shows where a setting belongs, how the engine uses it and how to check the result.

**Start with a working mod and a copy of one object.** The new fields need an engine that implements them. In this comparison, `Original.zip` contains the modified build and `NewGameDat.zip` contains the baseline. The [build reference](BuildReference.md) identifies both files and traces the relevant code paths.

## Find a feature

| What you want to do | Open this guide | Where the setting goes |
|---|---|---|
| Move a model along local X, Y and Z | [ModelOffset](ModelOffset.md) | `W3DScriptedModelDraw` |
| Show a unit’s movement percentage | [DisplayMovementSpeed](DisplayMovementSpeed.md) | Object |
| Show its attack rate | [DisplayAttackSpeed](DisplayAttackSpeed.md) | Object |
| Show its current armor multiplier | [DisplayArmor](DisplayArmor.md) | Object |
| Show ability recharge rate | [DisplayRechargeTime](DisplayRechargeTime.md) | Object. Also accepts `DisplayRechageTime` |
| Add percentage points to movement speed | [SPEED_ADD](SPEED_ADD.md) | `ModifierList` |
| Add percentage points to attack speed | [RATE_OF_FIRE_ADD](RATE_OF_FIRE_ADD.md) | `ModifierList` |
| Apply a weapon modifier to the attacker | [UseOnSelfOnly](UseOnSelfOnly.md) | `AttributeModifierNugget` |
| Require conditions on the attacker | [EnableOnModelCondition](EnableOnModelCondition.md) | `AttributeModifierNugget` |
| Block or remove a bonus when a condition appears | [DisableOnModelCondition](DisableOnModelCondition.md) | `AttributeModifierNugget` |
| Allow repeated applications to stack | [IsStackable](IsStackable.md) | `ModifierList` |
| Limit active stacks | [MaxStacks](MaxStacks.md) | `ModifierList` |
| Use named passenger positions | [SpawnPointBoneName](SpawnPointBoneName.md) | `SpawnPointProductionExitUpdate` |
| Keep spawned units on a moving carrier | [AttachToObject](AttachToObject.md) | `SpawnBehavior` |
| Route attack orders to the riders | [SPAWNS_ARE_THE_WEAPONS](SPAWNS_ARE_THE_WEAPONS.md) | Carrier’s `KindOf` |
| Seat a horde on a large carrier | [SpawnTemplateName for hordes](SpawnTemplateName-Hordes.md) | `SpawnBehavior` |

## Make a first edit

1. Back up the active INI or BIG. Use a test copy of a unit you can already recruit. Keep its working art, AI, weapon and locomotor definitions.
2. Add these lines directly inside its existing `Object … End` block, at the same level as `KindOf`. If a field is already present, edit that line.

```ini
DisplayMovementSpeed = Yes
DisplayAttackSpeed   = Yes
DisplayArmor         = Yes
DisplayRechargeTime  = Yes
```

3. Keep the original internal path when repacking. Restart the game, create a fresh unit and hover over it. The four lines appear in the order shown. An unmodified factor of 1 gives `100%`. A stance, upgrade or aura can change the initial values.
4. Trigger one known effect. Hover again and compare the affected row with the other three. To hide a row inherited from a parent, explicitly set its field to `No`.

## Build a complete example

- **Stationary archer.** Start with [UseOnSelfOnly](UseOnSelfOnly.md). Add the [movement restriction](DisableOnModelCondition.md) and watch [DisplayArmor](DisplayArmor.md). Test one application before trying [stacking](IsStackable.md).
- **Battle wagon.** Start with [three named bones](SpawnPointBoneName.md). Follow the [carrier example](AttachToObject.md), then [test its orders](SPAWNS_ARE_THE_WEAPONS.md).
- **Mûmakil.** Start with a working carrier. Change to [one horde](SpawnTemplateName-Hordes.md), then check the position of each living member.
- **Model alignment.** Start with [ModelOffset](ModelOffset.md). Test a vertical shift first, then turn the unit to check the local axes.

## Using the examples

The snippets are edits to existing definitions. Merge module contents where appropriate and keep module tags unique within an object. Names such as `MyModel`, `MordorArcherBarricade_Slaved` and `HaradrimArcherHordeNewOnMumakil` must resolve to resources in your mod. The example modifier lists can be renamed if every reference is updated.

To undo a test, restore the original object, weapon and modifier definitions together. Remove temporary language entries only if you added them for the test. Repack the affected BIGs at their original paths and restart the game.

To undo a test, restore the original object, weapon and modifier definitions together. Remove temporary language entries only if you added them for the test. Repack the affected BIGs at their original paths and restart the game.

The guides distinguish compiled behavior from playtest steps. The INI registrations, calculations and dispatch paths were inspected offline. The expected in-game results still need a Windows playtest with your models and unit definitions. This folder contains documentation only.
