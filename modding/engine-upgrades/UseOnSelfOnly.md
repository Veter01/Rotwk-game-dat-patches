# UseOnSelfOnly — give a weapon bonus to its attacker

A weapon can now grant a modifier to the unit that fired it. Set `UseOnSelfOnly = Yes` **inside the `AttributeModifierNugget` block**. Other nuggets in the same weapon keep their own targets. For example, the normal damage nugget can still damage the enemy while the archer gains armor.

## Give a stationary archer an armor bonus

1. Define a modifier list once in your mod’s loaded modifier definitions. Use the same identifier at the definition and at the weapon.

```ini
ModifierList ExampleBrace
    Category = WEAPON
    Modifier = ARMOR 125%
    Duration = 5000
End
```

2. Find the weapon that actually resolves the attack. Insert the following block inside the existing `Weapon … End`, alongside its other nuggets. Keep the existing damage, projectile and timing settings.

```ini
AttributeModifierNugget
    AttributeModifier       = ExampleBrace
    UseOnSelfOnly           = Yes
    DisableOnModelCondition = MOVING
End
```

3. Enable [DisplayArmor](DisplayArmor.md) on the attacking object. Fire once while stationary. With no other modifiers, the attacker should show 125%. The enemy should take the ordinary weapon damage without receiving `ExampleBrace`.
4. Move the attacker before the duration expires. The engine rechecks `MOVING` and removes the tracked bonus. Stop and fire again to earn it again.

## Combine both condition fields

The feature notes use `BonusArmorModiffer` as a sample name. Keep that spelling only if your mod defines it. This version uses the list above.

```ini
AttributeModifierNugget
    AttributeModifier       = ExampleBrace
    UseOnSelfOnly           = Yes
    EnableOnModelCondition  = HERO
    DisableOnModelCondition = MOVING
End
```

Use this version for an attacker that actually enters the `HERO` model condition. A regular archer can use the first version. Replace the first nugget when switching examples, or the weapon will have two independent sources of the same bonus.

## What happens on an attack

The weapon event supplies a source object ID. The engine resolves that object, checks any required and forbidden model conditions, then applies the named modifier to the source when `UseOnSelfOnly` is set. With `No` or the field omitted, the normal recipient path remains active.

The trigger is the execution of the nugget. A command to attack, a bow animation or an attack that was cancelled before the nugget ran is insufficient. For projectile weapons, check which weapon stage runs the nugget and which object is reported as its source.

Repeated hits can reapply the list. Configure [IsStackable](IsStackable.md) and [MaxStacks](MaxStacks.md) separately if the design calls for multiple simultaneous bonuses.

**Related guides** · [Require a condition](EnableOnModelCondition.md) · [Remove a bonus on movement](DisableOnModelCondition.md)

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
