# Build reference and implementation notes

These notes explain how to reproduce the engine behavior in a source tree you maintain. The code names in the pseudocode are descriptive. All addresses below are preferred **virtual addresses** in one modified Windows PE32 image with image base `0x00400000`. They identify evidence for the implementation and can change between builds.

## Identify the files

| Source archive | Extracted file | Bytes | SHA-256 |
|---|---|---:|---|
| `NewGameDat.zip` | Baseline `game.dat` | 11,347,968 | `b70c58fd522efc81c3e25fed406f8b6d1c7a4158688e6fa501115b4236d81ed0` |
| `Original.zip` | Modified `game.dat` | 56,923,136 | `e59b6f9d4f111d48f0613efb09630ee83ff1a9ac142163c4d793afa03102b984` |

On Windows, run `Get-FileHash .\game.dat -Algorithm SHA256` in each extraction directory. The fingerprints refer to the extracted binaries. Keep the two copies separate.

The source material includes the upgrade notes, the `ModelOffset` example and the two binaries above. The English labels were cross-checked against the Ennorath English `lotr.STR`. The placement examples use names from the design. You still need the working W3D assets, template definitions and weapon setup from your own mod.

## Locate the active INI tables

The relevant parser records in this build are 16 bytes each. A record contains the name pointer, parser address, parser-specific argument and destination offset. Follow the active module registration to the table. Searching for the first text match can find an unrelated module.

| Scope and name | Record VA | Destination | Parser |
|---|---|---|---|
| Object · `DisplayMovementSpeed` | `0x01272250` | `+0x65C` | Boolean |
| Object · `DisplayAttackSpeed` | `0x01272260` | `+0x65D` | Boolean |
| Object · `DisplayArmor` | `0x01272270` | `+0x65E` | Boolean |
| Object · `DisplayRechageTime` | `0x01272280` | `+0x65F` | Boolean |
| Object · `DisplayRechargeTime` | `0x01272290` | `+0x65F` | Same Boolean |
| `W3DScriptedModelDraw` · `ModelOffset` | `0x025A7278` | `+0x155` | Extra-record lookup and vector parser |
| `AttributeModifierNugget` · `UseOnSelfOnly` | `0x025A7348` | `+0x164` | Boolean |
| `AttributeModifierNugget` · `EnableOnModelCondition` | `0x025A7358` | `+0x168` | Model-condition mask |
| `AttributeModifierNugget` · `DisableOnModelCondition` | `0x025A7368` | `+0x1B4` | Model-condition mask |
| `SpawnPointProductionExitUpdate` · `SpawnPointBoneName` | `0x025A7388` | `+0x08` | Extended name reader |
| `SpawnBehavior` · `SpawnTemplateName` | `0x025A7418` | `+0x20` | Existing template list reader |
| `SpawnBehavior` · `AttachToObject` | `0x025A74A8` | `+0x193` | Boolean |
| `ModifierList` · `IsStackable` | `0x01272A10` | Extra record | Boolean |
| `ModifierList` · `MaxStacks` | `0x01272A20` | Extra record | Integer |

The baseline already has `SpawnPointBoneName`, `SpawnTemplateName` and `SPAWNS_ARE_THE_WEAPONS`. It also contains the names `AttachToObject` and both model-condition fields in other contexts. The important changes are their module registrations and the logic that consumes them.

## Tooltip calculation and localization

The object constructor path at `0x025A6000` clears the four flags. The template-copy path at `0x025A6010` copies them as one four-byte group. The tooltip path at `0x008EBFD0` enters `0x025A6024`, which invokes the row builder at `0x025A6794`. The attribute ID order at `0x025A6D98` is `8, 21, 1, 12`.

| Display field | Queried attribute | Language key | Normal calculation |
|---|---|---|---|
| [DisplayMovementSpeed](DisplayMovementSpeed.md) | `SPEED` | `ENUI:MoveSpeed` | `100 × factor` |
| [DisplayAttackSpeed](DisplayAttackSpeed.md) | `RATE_OF_FIRE` | `ENUI:AttackSpeed` | `100 × factor` |
| [DisplayArmor](DisplayArmor.md) | `ARMOR` | `ENUI:Armor` | `100 × factor` |
| [DisplayRechargeTime](DisplayRechargeTime.md) | `RECHARGE_TIME` | `ENUI:Cooldown` | `100 / factor` |

The row builder skips disabled fields, separates visible rows with line breaks and appends the value to each translated prefix. A failed factor query uses 1. Negative, non-finite or out-of-range factors fall back to 100%. The upper input bound is 1,000,000, exclusive. Zero recharge time produces `∞`. Other results use `floor(value + 0.5)` with a display ceiling of 9,999,999.

Merge missing keys into the active language table. Preserve the trailing space inside each quoted prefix. The engine appends the number and percent sign.

```text
ENUI:MoveSpeed
"Movement speed: "
END

ENUI:AttackSpeed
"Attack speed: "
END

ENUI:Armor
"Armor: "
END

ENUI:Cooldown
"Ability recharge rate: "
END
```

### Additive modifiers

The attribute name table begins at `0x0211DF1C`. `RATE_OF_FIRE_ADD` and `SPEED_ADD` occupy indices 30 and 31. Their percent-token path at `0x0211DE20` preserves the numerical point value. The active modifier loop at `0x0080502D` multiplies regular factors. The extension at `0x0211DE47` accumulates eligible finite point bonuses, and `0x0211DEAA` applies the sum once.

```python
# Pseudocode for a positive finite product and ordinary finite inputs
def apply_points(product, points, attribute):
    if product <= 0 or points == 0:
        return product
    minimum = 0.01 if attribute == "RATE_OF_FIRE" else 0.0
    return max(minimum, product + points / 100.0)
```

For example, `1.20 × 1.25` gives `1.50`. Adding 10 and subtracting 5 points gives `1.55`, displayed as `155%`. A source port should use this same resolver for gameplay and the tooltip to keep them in agreement.

## Weapon application and cleanup

The extended nugget table begins at `0x025A72D8`. The creation path at `0x025A603E` clears the new storage. Each condition mask spans `0x4C` bytes, or 19 groups of 32 bits. The name table at `0x00D9FAD8` includes `MOVING`, `USER_1` and `HERO` at indices 61, 184 and 220.

```python
# Conceptual test for a source with an active model-condition mask
def eligible(active, required, forbidden):
    return (active & required) == required and (active & forbidden) == 0
```

1. The source check at `0x025A627B` passes an unrestricted nugget immediately. For a conditional one, it resolves the source ID and calls `0x025A60EC`. A missing source fails the conditional check.
2. The common dispatch at `0x025A671F` preserves ordinary targeting when `UseOnSelfOnly` is off. The self-only branch resolves the attacker and calls the existing modifier application routine at `0x0068F1A8`.
3. Conditional applications are tracked at `0x025A6170`. The ordinary recipient path also enters the tracking logic through `0x025A6A9D`. The reference keeps up to 4,096 records and reuses a record for the same recipient and modifier identity.
4. The update at `0x025A68BA` checks object identity, expiration and the active modifier record. It discards stale tracking entries. If an active tracked application loses its source condition, the removal path calls `0x0068F259`. The tracking list is cleared when simulation time goes backwards.

### Stacking

The extra modifier settings at `0x01270A80` start with stacking disabled and a maximum of 1. The two setters are `0x01270F67` and `0x01270FA2`. The decision at `0x01270FE7` counts matching entries whose expiration is later than the current simulation tick. The caller at `0x012710D1` selects ordinary handling, a new copy or rejection at capacity.

For a new implementation, decide how conditional removal should interact with stacked copies. The observed tracking key does not distinguish every stack. Test this case before promising per-stack cancellation.

## Spawn placement and orders

| Stage | Reference path | Behavior to reproduce |
|---|---|---|
| Parse | `0x025A6ADD` → `0x025A62E5` | Keep the old single-token case. Collect up to 64 names into bounded storage for explicit lists |
| Resolve | `0x008A742C` → `0x025A6B6F` | Delegate one token to the original lookup. For lists, collect successful transforms in order up to the caller’s limit |
| Update | `0x025A6C2F` → `0x025A638B` | Run the normal spawn update first and refresh attachment positions only if enabled |
| Place | `0x025A6343` | Compare all three coordinates and skip redundant position writes |
| Expand a horde | `0x025A6515`–`0x025A671E` | Examine member objects, occupy available seats and resolve extra explicit positions where supported |
| Forward orders | `0x025A6C59` | Check the carrier flag and attached spawn data. Delegate supported commands to the spawn list |

The primary exit requests ten transforms. The attachment code accepts a resolved count from one through ten. For a horde with ten resolved positions and more than ten names, it can recover additional valid positions up to 64. Keep the primary spawn slots separate from the extra member positions in a port.

A source implementation can separate seat lookup from ownership checks. Build the occupied set from valid top-level assignments before placing horde members. A horde’s first member shares the horde’s assigned seat. For later members, take the first free position. On every update use the carrier’s current bone transforms, so the seats follow movement and rotation. Skip dead or stale objects. Keep the existing spawn behavior responsible for creating, replacing and removing spawns.

A source implementation can separate seat lookup from ownership checks. Build the occupied set from valid top-level assignments before placing horde members. A horde’s first member shares the horde’s assigned seat. For later members, take the first free position. On every update use the carrier’s current bone transforms, so the seats follow movement and rotation. Skip dead or stale objects. Keep the existing spawn behavior responsible for creating, replacing and removing spawns.

The supported command IDs in this handler are 5, 11, 12 and 14. The spawn routines at `0x00863850`, `0x008637BE` and `0x00863807` handle the stop-like, object-target and position-target routes. The separate automatic acquisition rules still belong to each rider. Use the [carrier tests](SPAWNS_ARE_THE_WEAPONS.md) to verify gameplay.

## Model transform

The active draw table is referenced at `0x004C8941`. Its `ModelOffset` handler at `0x014B05B3` calls the X/Y/Z parser at `0x0042F247`. The lookup at `0x014B0538` allocates or reuses an extra record. The destination at `+0x155` stores an index. The vector lives at `+0x04`, `+0x08` and `+0x0C` of a separate 32-byte record.

The transform wrapper at `0x014B063D` obtains the base transform through `0x004B686D` and adds the basis-transformed offset to its translation. For a source port, storing a zero-initialized vector directly on the draw configuration is sufficient. Preserve it when copying module data. The [ModelOffset guide](ModelOffset.md) contains the matrix calculation and a rotation test.

## Verification boundary

The build comparison establishes field registrations, lookups, arithmetic and dispatch paths. The actual artwork, per-weapon event timing, modifier interactions, AI behavior and passenger placement need in-game testing. The included examples are configuration recipes for a compatible mod. No game executable or assets are included.

[All engine upgrades](README.md)
