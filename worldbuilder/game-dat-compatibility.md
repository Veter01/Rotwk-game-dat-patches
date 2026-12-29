# ROTWK WorldBuilder • Compatibility with extended game.dat definitions

**Ennorath · 18 December 2026 test build**

A mod that loads in ROTWK can still fail while WorldBuilder reads its INI files. The editor has its own field tables, module registry and fixed-size data structures. This guide explains how the patched editor handles the extensions present in the matching `game.dat`. It covers the identified incompatibilities. Other causes of editor crashes require separate diagnosis.

The two kinds of changes have different effects. Command slots and upgrade IDs need working storage. Game-only INI settings can often be accepted by a scoped reader that consumes the value and continues to the next line. The game still computes combat, income, experience and AI behavior.

All addresses are virtual addresses for the [specified input pair](#identify-the-inputs) at image base `0x00400000`. Convert a VA to an RVA by subtracting the base, then use the PE section table to find the file offset. The INI examples are fragments of existing, valid definitions. Substitute names from your own mod.

## Contents

- [Load the extended INI definitions used by game.dat](#load-the-extended-ini-definitions-used-by-gamedat)
- [Expand CommandSet from 33 to 64 slots](#expand-commandset-from-33-to-64-slots)
- [Support upgrade IDs 0 through 5119](#support-upgrade-ids-0-through-5119)
- [Recognize Morgul Blade and Goblin Poison AI types](#recognize-morgul-blade-and-goblin-poison-ai-types)
- [Read IsStackable and MaxStacks in ModifierList](#read-isstackable-and-maxstacks-in-modifierlist)
- [Parse SPEED_ADD and RATE_OF_FIRE_ADD](#parse-speed_add-and-rate_of_fire_add)
- [Read experience awards and reward multipliers](#read-experience-awards-and-reward-multipliers)
- [Read DecommissionValue on an object](#read-decommissionvalue-on-an-object)
- [Read TransferUpgrades in both editor tables](#read-transferupgrades-in-both-editor-tables)
- [Read StartsActive and TriggeredBy in deposit definitions](#read-startsactive-and-triggeredby-in-deposit-definitions)
- [Read forbidden upgrade conditions](#read-forbidden-upgrade-conditions)
- [Read CriticalStrikeOnly in an effect filter](#read-criticalstrikeonly-in-an-effect-filter)
- [Read W3DScale, Offset and AngleOffset](#read-w3dscale-offset-and-angleoffset)
- [Register PassiveExperienceEffectBehavior](#register-passiveexperienceeffectbehavior)
- [Register CriticalStrikeBehaviour and its 255 levels](#register-criticalstrikebehaviour-and-its-255-levels)
- [Register TauntEnemySpecialPower](#register-tauntenemyspecialpower)
- [Build and install](#build-and-install)

## Load the extended INI definitions used by game.dat

The game and WorldBuilder each carry their own INI parser tables. Updating `game.dat` leaves the editor's tables unchanged. When a mod uses a new definition, the first useful clue is where the editor stops reading it.

| Failure while loading a known working mod | Where to look |
| --- | --- |
| An unknown field in a recognized block | [Scoped field lookup](#extend-field-lookup) |
| The key is `Modifier` and the next token is new | [Modifier values](#parse-speed_add-and-rate_of_fire_add) |
| An unknown name immediately after `Behavior =` | [Module registration](#register-whole-modules) |
| An unknown AI power type | [Names and factory cases](#recognize-morgul-blade-and-goblin-poison-ai-types) |
| A command slot above 33 or an upgrade ID above 1151 | [Command storage](#expand-commandset-from-33-to-64-slots) or [upgrade masks](#support-upgrade-ids-0-through-5119) |

Use a copy of the mod for diagnosis. Record the line and its enclosing block. The same spelling can occur in unrelated blocks. A catch-all rule that skips every unknown line would hide mistakes and could leave the reader inside the wrong block.

### Extend field lookup

The original dispatcher at `0x006D1310` first attempts the editor's normal lookup at `0x006CCFF0`. On a miss, the existing Ennorath path at `0x006D1510` reaches `0x0250B92D` and calls the rule matcher at `0x0250AF47`. The patch extends the table that this matcher already reads.

1. Locate the field in the matching game descriptor table. Check neighboring entries to identify the corresponding editor table. Verify the exact field spelling against the game image.
2. Pick a **marker** in that editor table. A marker is the address of an existing 16-byte field descriptor. The matcher checks whether this descriptor belongs to one of the active parser tables. It does not require the marker's key to appear in the INI text.
3. Add a tuple to `rules` in `Patch.ini`. For example, `("MaxStacks", 0x01ED89B8, 0)` accepts an integer in the parser that contains the `Modifier` descriptor.
4. Copy the original 15 rules in `[0x0250CA80, 0x0250CB34)`. Append 16 rules covering 15 distinct field names. `TransferUpgrades` needs two contexts.
5. Redirect the start and exclusive end operands at `0x0250AF4E` and `0x0250AF9C` to `0x0253C650` and `0x0253C7C4`. Each 12-byte row consists of a key pointer, a marker pointer and a numeric reader mode.

| Mode used by new rules | Reader | What survives the call |
| ---: | --- | --- |
| 0 | Integer | No retained value |
| 1 | Boolean | No retained value |
| 4 | Remaining tokens on the line | No stored value or resolved references |

The matcher compares the field name case-sensitively and checks the active context. A miss returns to the editor's existing error path. A match consumes the value so the next field can be read. These rules add no persistent gameplay state to existing objects.

### Register whole modules

A new block requires a registered name, a data constructor and its own field table. The implementation uses `Patch.behavior` and `Patch.register_modules` in `src/build.py`.

1. Read the ordered 16-byte descriptors from `game.dat`. Require a zero terminator, nonempty names and no duplicates within each table.
2. Create new editor descriptors. Reuse an editor scalar reader when the game parser has a known equivalent. Give every scalar a four-byte slot after the `0x38`-byte base object. Route other fields to a reader that consumes the tokens. Append a zero descriptor.
3. Generate a binder that attaches the new table through `0x006CD090`. The constructor allocates the calculated size through `0x006FC1A0`, initializes the base at `0x011D0050`, clears the extra storage and invokes `0x006D2050` when an INI reader is present.
4. Redirect the call at `0x00C75E1D` to `0x0253EF50`. Forward all six original arguments to `0x0250B966` first. This retains earlier registrations, including `PassiveAreaEffectBehavior`, `FilteredHordeRespawnBehavior` and `PortraitUpgrade`.
5. Register each new name with `0x00C93CC0` using the new data constructor, existing editor callback `0x00C7D770` and flag 1. The game supplies field names and reader identities. All code called by the editor belongs to the editor build.

| Value | Game reader VA | Editor reader VA |
| --- | --- | --- |
| Boolean | `0x0042E558` | `0x006D3400` |
| Integer | `0x0042EC5E` | `0x006D4430` |
| Float | `0x0042ED00` | `0x006D46C0` |
| Time | `0x0073A429` | `0x00E6CB10` |
| Other signatures | Various | `0x0250B0DB`, consume tokens |

| Module guide | Rows | Stored scalar slots |
| --- | ---: | ---: |
| [PassiveExperienceEffectBehavior](#register-passiveexperienceeffectbehavior) | 14 | 8 |
| [CriticalStrikeBehaviour](#register-criticalstrikebehaviour-and-its-255-levels) | 263 | 4 |
| [TauntEnemySpecialPower](#register-tauntenemyspecialpower) | 70 | 45 |

### Test the scope of a change

Start with a working definition. Add one supported key immediately before a known field. Confirm that the editor reads both fields and finishes the block. For a separate negative test, misspell the new key in a disposable copy. The normal unknown-key diagnostic should still appear. Restore the valid definition and reload the full mod before testing a map.

A successful load establishes parser compatibility. Use the game to test effects, targeting and numerical results. If the editor still stops, capture the first failing definition including its parent block. A second unsupported entry may have become visible after the first was fixed.

## Expand CommandSet from 33 to 64 slots

The command array starts at offset `0x14`. Each entry is a four-byte pointer. In the input editor, slot 34 would begin at `0x14 + 33 × 4 = 0x98`, the location of `InitialVisible`. Increasing the parser limit alone would allow a command to overwrite that field.

### Change the layout

| Member | Input editor | Patched editor |
| --- | --- | --- |
| Command pointers | `0x14–0x97` | `0x14–0x113` |
| `InitialVisible` | `+0x98` | `+0x114` |
| Creation source | `+0x9C` | `+0x118` |
| Allocation size | `0xA0` | `0x11C` |

1. Read the 64 game descriptors at `0x00ED6000`. For each 16-byte row, verify the decimal label, zero-based index and array offset `0x14`.
2. Keep the editor's labels 1–33 from `0x01E9F290`. Append labels 34–64 and emit a new descriptor table at `0x0253B480`. Each row holds the label pointer, editor parser `0x00C2AEC0`, index `slot - 1` and offset `0x14`.
3. Add `InitialVisible` with the editor integer parser `0x006D4430` and offset `0x114`. End the table with 16 zero bytes. Redirect the pointer at `0x00C2FA19`.
4. Set the allocation sizes at `0x00C2FF26` and `0x00C2FFC9` to `0x11C`. Move references to the two trailing fields in `[0x00C2AD60, 0x00C2B7A0)` and `[0x00C30060, 0x00C300E0)`. Restrict the offset edits to those routines because the same constants occur elsewhere.
5. Change the eight one-byte count operands below from `0x21` to `0x40`. The parser, initialization and access paths must agree on the array length.

```text
0x00C2ADD0  0x00C2ADF5  0x00C2AFC6  0x00C2B27E
0x00C2B43E  0x00C2B59B  0x00C2B6D4  0x00C300A3
```

### Check the boundary

In a copy of a working `CommandSet`, use four distinct command buttons already defined by the mod. Replace the illustrative button names below. Keep the definition's usual header and `End`.

```ini
1  = Command_First
33 = Command_LastOldSlot
34 = Command_FirstNewSlot
64 = Command_LastNewSlot
InitialVisible = 1
```

Load the mod and inspect the parsed structure. Slot 33 should be at `+0x94`, slot 34 at `+0x98` and slot 64 at `+0x110`. Confirm that `InitialVisible` still reads 1 after the final slot is written. Repeat after copying or resetting the set. In a separate negative test, slot 65 should have no descriptor.

This expands the data structure used while loading a command set. The game's command bar layout still determines how many buttons a player sees.

## Support upgrade IDs 0 through 5119

The editor stores 1,152 flags in 36 consecutive 32-bit words. Several routines copy the entire 144-byte mask by value. Raising the ID limit to 5,120 while continuing to index that array directly would write beyond it. The patch keeps the structure size and gives extended masks a separate, process-local representation.

### Find the operations

`Patch.mask_sites` locates references to the original `BitFlags` assertion strings. For each reference it disassembles the preceding bound check, verifies `cmp` and `jb`, and checks that the original code reloads the same index. The build stops if the expected distribution changes.

| Operation | Assertion string VA | Sites | Helper operation |
| --- | --- | ---: | ---: |
| Test | `0x01E684D4` | 24 | 0 |
| Set | `0x01E6846C` | 19 | 1 |
| Clear | `0x01E4A478` | 13 | 2 |

1. Update the 13 enumeration bounds listed in `Patch.upgrades` from 1,152 to 5,120. The counter at `0x00BE8B21` has already advanced when compared, so its exclusive bound is 5,121. The diagnostic at `0x00BE8BAB` still reports 5,120.
2. Redirect each of the 56 checked operations to a short adapter. For IDs below 1,088, branch back to the original instructions.
3. For the remaining IDs, recover the actual mask address from the original stack or object operand. Save the working registers, call `upgrade(base, id, op)`, restore the registers and test the returned value before resuming after the old operation.

### Preserve copies of a mask

| ID range | Representation |
| --- | --- |
| 0–1087 | Words 0–33 of the original mask |
| 1088–1151 | Words 34–35 until an extended bit is set, then words 0–1 of the external block |
| 1152–5119 | Words 2–125 of the external block |
| 5120 and above | The helper returns zero without writing |

On the first high-ID write, `upgrade` copies the last two native words into a 126-word block and sets the requested bit. It stores a two-word lookup key in the original mask at word positions 34 and 35. The first word has an `0xA7` marker in the high byte. The second selects one of 16,384 buckets.

A copied mask initially shares an immutable block. A subsequent change builds a new value and reuses an existing block only after comparing all 126 words. Clearing the last extended bit restores the two native words. This also preserves IDs 1,088–1,151 across the transition.

### Verify the transition

1. Set 0, 1,087, 1,088 and 1,151 on a clean mask. Confirm all four flags.
2. Set 1,152 and 5,119. Recheck the first four, then copy all 144 bytes into a second mask.
3. Clear 1,152 and 5,119 on the copy. Confirm that only the copy returns to the native representation and that the original still contains both high IDs.
4. Attempt ID 5,120 through the helper. Compare the mask before and after the call. It must remain unchanged.
5. Use a mod with high-ID upgrades. Save a map under a new name, close WorldBuilder completely, reopen the copy and check the affected objects.

The lookup table lives only for the current process. The patch covers the identified test, set and clear operations. Raw bulk bitwise operations and persistence of a raw key across sessions require separate validation. A native pair matching an existing lookup key would also be ambiguous. If the editor reports an allocation failure for extended masks, close it without saving.

## Recognize Morgul Blade and Goblin Poison AI types

The editor resolves an AI power name to a numeric ID, then uses that ID to choose a constructor. Both steps need to cover the two additional names from the game.

### Extend name lookup and construction

1. Read the 51 existing editor names at `0x02247A20`. Compare them in order with the game table at `0x00DB84F8`. Preserve every existing index.
2. Copy the strings for indices 51 and 52 from the game data. Append a null pointer after the 53 names.
3. Redirect the name-table operand at `0x014A60DE` to `0x0253B8E0`. Change the count at `0x014A60D1` from 51 to 53.
4. Copy the original 51 jump targets from `0x014A739E` and append the two editor factory targets below. Redirect `0x014A623D` to `0x0253B9C0`. Raise the inclusive maximum at `0x014A622D` from 50 to 52.

| ID | Name read from the mod | Editor factory used for loading |
| ---: | --- | --- |
| 51 | `AI_SPECIAL_POWER_MORGUL_BLADE` | Case 3, `AI_SPECIAL_POWER_ENEMY_TYPE_KILLER` |
| 52 | `AI_SPECIAL_POWER_GOBLIN_POISON` | Case 0, `AI_SPECIAL_POWER_BASIC_SELF_BUFF` |

The factory targets are existing editor implementations for an enemy-targeted power and a self-buff. This lets the editor create a compatible object during loading. The original game retains its own implementations for both powers.

### Verify the two stages

Load one existing AI definition for each new type. Check that the name lookup returns 51 or 52 and that the factory reaches the corresponding case. Then load definitions using IDs 0, 3 and 50 and compare their results with the input editor. ID 53 must stay outside the dispatch table.

To check actual target selection or poison activation, run a match with the relevant AI units in ROTWK.

## Read IsStackable and MaxStacks in ModifierList

The game adds two settings to its modifier list table after `IgnoreIfAnticategoryActive`. A list that uses both settings needs two different value readers.

### Implementation

1. Locate `IsStackable` and `MaxStacks` at game addresses `0x01272A10` and `0x01272A20`.
2. Use the editor's `Modifier` descriptor at `0x01ED89B8` to identify the active `ModifierList` table.
3. Append the following rules. The builder emits them at `0x0253C704` and `0x0253C710`.

```python
("IsStackable", 0x01ED89B8, 1),
("MaxStacks",   0x01ED89B8, 0),
```

The first rule reads a Boolean. The second reads an integer. The existing list reader continues to handle fields such as `Duration` and `Category`.

### Test a modifier list

Add these lines to an existing modifier list and keep a valid `Duration` line immediately below them.

```ini
IsStackable = Yes
MaxStacks = 5
```

Load the list, confirm that the next field is read, then repeat with `IsStackable = No`. The compatibility reader uses temporary storage. To verify the actual cap, apply the modifier more than five times in a game test and inspect the resulting effect. The editor cannot establish which stacking formula the game applies.

For new values following `Modifier =`, see [additive modifiers](#parse-speed_add-and-rate_of_fire_add).

## Parse SPEED_ADD and RATE_OF_FIRE_ADD

In `Modifier = SPEED_ADD 15%` the editor already recognizes `Modifier`. The missing name is the first value on the right. Adding a normal field rule would leave this lookup unchanged.

### Extend the modifier reader

1. Check the game name array at `0x0211DF1C`. Index 30 is `RATE_OF_FIRE_ADD` and index 31 is `SPEED_ADD`.
2. Change the call at `0x0250B94E` from `0x0250B089` to the adapter at `0x0253C7D0`. Compare the incoming name with each new string through `0x0250AEC6`.
3. When either name matches, establish the stack frame expected by `0x0250B0AE` and continue there. The existing numeric path reads the next token through `0x006D2240` and parses it through `0x006D3DC0`. The temporary numeric result is discarded.
4. Send every other name to the original handler at `0x0250B089` to preserve previously supported modifiers.

### Check the value path

Use the following lines in an existing `ModifierList`. The numbers are example inputs for the reader.

```ini
Modifier = SPEED_ADD 15%
Modifier = RATE_OF_FIRE_ADD 110%
```

Load the list with a known working modifier after these two lines. Check that the existing modifier still loads. Repeat with the ordinary `SPEED` and `RATE_OF_FIRE` names to check the original path. Test each additive effect in the game before drawing conclusions about percentages or [stacking](#read-isstackable-and-maxstacks-in-modifierlist).

## Read experience awards and reward multipliers

The game extends the experience-level table at `0x014ADC48` with three award fields. They share the same editor parser context.

### Implementation

Use the `RequiredExperience` descriptor at `0x01E98588` as the marker. In `Patch.ini` append all three names with mode 4. Each rule consumes the remainder of its own line. This allows decimal inputs to pass through without forcing every award into a single integer format.

| Field | Game descriptor | Generated rule VA |
| --- | --- | --- |
| `BountyAwardMul` | `0x014ADDB8` | `0x0253C728` |
| `SkillPointsAward` | `0x014ADDA8` | `0x0253C734` |
| `DecommissionAwardMul` | `0x014ADDC8` | `0x0253C740` |

The [object value](#read-decommissionvalue-on-an-object) has its own field and reader. Keeping that field separate prevents a reward multiplier from being handled as an object property.

### Check an experience level

Insert these example lines into a copy of an existing `ExperienceLevel` definition, before its normal `TargetNames` field.

```ini
BountyAwardMul = 1.25
SkillPointsAward = 2
DecommissionAwardMul = 1.5
```

Load the mod and check that the reader reaches `TargetNames` and the next level. Mode 4 consumes tokens without validating their numerical meaning. Compare awarded skill points and resources in the game using the mod's real values.

## Read DecommissionValue on an object

`DecommissionValue` is an integer on the object definition. It has a different scope from `DecommissionAwardMul` on an [experience level](#read-experience-awards-and-reward-multipliers).

### Implementation

1. Read the game's descriptor at `0x01272240`. The callback at `0x0042EC5E` identifies an integer.
2. Locate `BountyValue` at `0x02230530` in the editor object table that starts at `0x022302F0`. Its neighbors include `BuildCost` and `BuildTime`.
3. Add `("DecommissionValue", 0x02230530, 0)` to `Patch.ini`. The resulting rule at `0x0253C71C` reads the integer into temporary storage. The existing `BountyValue` and `RefundValue` fields retain their original readers and offsets.

### Check the object parser

Add this example to the main body of a working object definition, immediately before its existing `BuildTime` line.

```ini
DecommissionValue = 250
```

Load the mod and select the object in the placement tool. Verify that the reader reaches `BuildTime`. For a negative test in a disposable copy, move the new line into an experience level. The object rule should no longer match. Test the actual resource award in the game.

## Read TransferUpgrades in both editor tables

The game lists `TransferUpgrades` at `0x014ADE38` after `MountedTemplate` and `SynchronizeTimerOnSpecialPower`. The editor has two distinct tables containing this sequence. A rule attached to just one table leaves the other path uncovered.

### Implementation

1. Find both copies of the mounted-template fields in the editor. Distinguish them by descriptor address, since the text labels overlap.
2. Add the same Boolean key with a different context marker for each table.

| Generated rule VA | Descriptor used as the marker | Marker VA | Mode |
| --- | --- | --- | ---: |
| `0x0253C74C` | `OpacityTarget` | `0x01EABFC8` | 1 |
| `0x0253C758` | `SynchronizeTimerOnSpecialPower` | `0x01EAC138` | 1 |

3. Reuse the same key string for both entries. The matcher proceeds to the second registration when the first marker is absent. Either match invokes the Boolean reader.

### Check both paths

Locate one definition using each table by following the two marker addresses in a debugger. Use the existing blocks containing `MountedTemplate` or `CancelDisguiseWhenDismounting`. Add the following line inside each block.

```ini
TransferUpgrades = Yes
```

Load both definitions and confirm that the matching rule changes with the active table. Repeat with `No`. To check transfer behavior itself, give a unit an upgrade in a game session, change its mounted state and inspect the resulting upgrades.

## Read StartsActive and TriggeredBy in deposit definitions

The game extends the deposit table after `OnlyWhenGarrisoned`. The input editor already understands `TriggeredBy` in other places. That existing registration cannot identify a deposit block.

### Implementation

Find the table containing `DepositTiming`, `DepositAmount` and `InitialCaptureBonus`. Use the `DepositTiming` descriptor at `0x01EAAD30` to scope both rules.

| Field | Game descriptor | Generated rule | Reader |
| --- | --- | --- | --- |
| `StartsActive` | `0x014ADED8` | `0x0253C764` | Boolean, mode 1 |
| `TriggeredBy` | `0x014ADEE8` | `0x0253C770` | Tokens, mode 4 |

Preserve the older `TriggeredBy` rule with marker `0x01EA8260`. The two registrations share a name and remain independent because the matcher checks the active field table.

### Test a deposit block

Use a real upgrade name from the mod in place of `Upgrade_ExampleIncome`. Keep the existing `DepositAmount` line after the test fields.

```ini
StartsActive = No
TriggeredBy = Upgrade_ExampleIncome
```

Check that the editor reads through `DepositAmount`. Then load a different behavior that already used `TriggeredBy` to check the original registration. The token reader does not resolve the upgrade name. Confirm activation and deposit timing during a match.

## Read forbidden upgrade conditions

The upgrade definition in the game has two additional fields after `SkirmishAIHeuristic`. One supplies upgrade names and the other is a Boolean. Reading both as a single name or a single Boolean could leave unread tokens.

### Implementation

1. Locate `ForbiddenUpgrades` at `0x014AE0A8` and `ForbiddenUpgradeAny` at `0x014AE0B8` in the game image.
2. Match the editor's upgrade table by its `DisplayName` descriptor at `0x01E97350`. The address identifies this specific table even though many other tables use the same label.
3. Add the two rules below to `Patch.ini`. The builder emits them at `0x0253C77C` and `0x0253C788`.

```python
("ForbiddenUpgrades",   0x01E97350, 4),
("ForbiddenUpgradeAny", 0x01E97350, 1),
```

### Check a list followed by a Boolean

In a working `Upgrade` block, replace the example names with two valid upgrades from the mod.

```ini
ForbiddenUpgrades = Upgrade_ExampleA Upgrade_ExampleB
ForbiddenUpgradeAny = Yes
```

Place a known field such as `BuildTime` after the pair. Check that the entire first line is consumed and the Boolean and following field are read independently. Repeat with `No`. Check availability with zero, one and both upgrades present in the game. WorldBuilder only parses the conditions.

## Read CriticalStrikeOnly in an effect filter

`CriticalStrikeOnly` belongs to the filter table containing `RequiredUpgradeNames`, `ForbiddenUpgradeNames` and `SpecialObjectFilter`. The separate [CriticalStrikeBehaviour module](#register-criticalstrikebehaviour-and-its-255-levels) defines the level entries.

### Implementation

1. Identify the game field at `0x014AE1E8` immediately after `SpecialObjectFilter`. Its callback is the Boolean reader at `0x0042E558`.
2. Match the same sequence of filter fields in WorldBuilder. Use the `RequiredUpgradeNames` descriptor at `0x01F1ECB8` as the marker.
3. Register `("CriticalStrikeOnly", 0x01F1ECB8, 1)`. The builder writes this rule at `0x0253C794`. The editor reads the Boolean only when the relevant filter table is active.

### Check the scope

Use the following line in a working effect definition that uses the filter table above.

```ini
CriticalStrikeOnly = Yes
```

Check that the editor loads this definition with both `Yes` and `No`. To test isolation, put the same line in a disposable copy of a `CriticalStrikeBehaviour` block. The module table should reject it there. Use the game to compare normal hits and critical hits with the filter enabled.

## Read W3DScale, Offset and AngleOffset

These fields allow a mod to describe model scale, position and rotation. The patch lets the editor finish reading the draw definition. The WorldBuilder preview can still differ from the model in the game.

### Implementation

1. Locate the game draw table at `0x014B0168`. It includes `W3DScale` at `0x014B04F8`. The game also has a separate `AngleOffset` descriptor at `0x014B0518`.
2. Identify the editor's draw table by the `InitialRecoilSpeed` descriptor at `0x01E45920`. The next descriptors include `MaxRecoilDistance` and `RecoilDamping`.
3. Add three scoped rules to `Patch.ini`. Use mode 4 for each one so that all terms of a vector stay on the same line. Native fields with the same spelling in other blocks keep their existing readers.

| Name | Generated rule VA |
| --- | --- |
| `W3DScale` | `0x0253C7A0` |
| `Offset` | `0x0253C7AC` |
| `AngleOffset` | `0x0253C7B8` |

### Check a model definition

Add these sample lines to a copy of a compatible W3D draw block. Keep a known draw field immediately below them.

```ini
W3DScale = 1.25
Offset = X:3 Y:1 Z:2
AngleOffset = 90
```

Load the mod and select the object. Confirm the next field loads without a stray `Y:1` or `Z:2` token becoming a new key. Place the object on a test map and compare its appearance with ROTWK. This implementation discards the transform tokens after reading them. Use the in-game view to judge scale, rotation and placement.

## Register PassiveExperienceEffectBehavior

The input editor needs a registration for `PassiveExperienceEffectBehavior` and a field table that reaches the final `LevelByRank` entry. The existing `PassiveAreaEffectBehavior` keeps its original registration.

### Build the module data

1. Add `"PassiveExperienceEffectBehavior": (0x014BAAFC, 14)` to the `modules` dictionary in `Patch.ini`.
2. Read all 14 names in order and verify that the next descriptor is empty. Generate the WorldBuilder table at `0x0253C8D0` with the reader assignments below.
3. Allocate `0x38 + 8 × 4 = 0x58` bytes in the constructor at `0x0253C9E0`. Initialize the base object and clear all eight scalar slots before binding the table.
4. Register the name and constructor through the shared wrapper at `0x0253EF50`. Use the exact spelling `Behavior` for this module.

| Reader | Fields in the generated table |
| --- | --- |
| Boolean | `StartsActive`, `RequiresAllTriggers`, `RequiresAllConflictingTriggers`, `AllowSelf`, `LevelByRank` |
| Float | `EffectRadius` |
| Time | `Interval` |
| Integer | `Experience` |
| Consume tokens | `TriggeredBy`, `ConflictsWith`, `EffectFX`, `ExperienceGainFX`, `RequiredModelConditions`, `AllowFilter` |

### Verify the last entry

Inside a working `Behavior = PassiveExperienceEffectBehavior …` block, retain the mod's trigger and filter lines. The following values illustrate the typed fields.

```ini
StartsActive = Yes
EffectRadius = 150
Interval = 1000
Experience = 10
AllowSelf = No
LevelByRank = Yes
```

Load the definition and inspect `EffectRadius` at `+0x44`, `Experience` at `+0x4C` and `LevelByRank` at `+0x54`. Change `LevelByRank` to `No` and reload. The final Boolean should change while the earlier values stay intact. Check that the next behavior still loads after `End`.

The editor retains these scalar values for the parsed module. Award timing, rank scaling and recipient filtering are gameplay checks for ROTWK.

## Register CriticalStrikeBehaviour and its 255 levels

Use the exact game spelling **CriticalStrikeBehaviour**, including the **u**. The table contains eight named settings followed by 255 separate keys. The colon and level number form part of each key.

### Generate the table

1. Add `"CriticalStrikeBehaviour": (0x014AEB94, 263)` to the module definitions in `Patch.ini`. Read each name from its 16-byte game descriptor.
2. Recreate the eight settings with the readers listed below. Keep the 255 actual game labels, beginning with `Level:1` and ending with `Level:255`.
3. Emit the 263 rows at `0x0253D3F0`, followed by a zero descriptor. Each level uses the token reader. A generic field called `Level` would miss the numbered keys.
4. Generate the constructor at `0x0253E490` with `0x38 + 4 × 4 = 0x48` bytes. Register it through the shared wrapper.

| Reader | Fields |
| --- | --- |
| Boolean | `StartsActive`, `RequiresAllTriggers`, `RequiresAllConflictingTriggers` |
| Time | `SetModelConditionTime` |
| Consume tokens | `TriggeredBy`, `ConflictsWith`, `TriggerFX`, `SetModelCondition` |
| Consume tokens | `Level:1` through `Level:255` |

To inspect a particular level, calculate its descriptor address as `0x0253D3F0 + 16 × (8 + level - 1)`. Level 1 starts at `0x0253D470`. Level 255 starts at `0x0253E450`.

### Test the first and last levels

In a disposable copy of a working behavior, use the following lines to test the parser boundaries. Keep the rest of the definition valid.

```ini
Level:1 = Chance:15%
Level:255 = Chance:25%
```

Check that the editor consumes both lines and reaches the next block. In separate negative tests, try `Level:0` and `Level:256`. Both should be outside the registered range.

The token reader accepts the level payload without calculating its probability. Use the game to test critical hits. The [CriticalStrikeOnly filter](#read-criticalstrikeonly-in-an-effect-filter) belongs to a different table.

## Register TauntEnemySpecialPower

This module combines common special-power settings with ten taunt-specific fields. The editor must read the entire block, including `WhichSpecialPower` at the end of the game table.

### Recreate the game field list

1. Add `"TauntEnemySpecialPower": (0x014BA4F0, 70)` to `Patch.ini`. The first 60 rows cover shared fields, including `SpecialPowerTemplate`, `StartAbilityRange` and `PreparationTime`.
2. Read all 70 descriptors into the editor table at `0x0253EA70`. Choose the reader by the original callback. For example, `StartAbilityRange` uses the token reader in this build, while `AbilityAbortRange` uses the float reader.
3. Store 45 scalar fields after the base object. The constructor at `0x0253EF00` allocates `0x38 + 45 × 4 = 0xEC` bytes. The other 25 descriptors consume tokens.
4. Register the new data constructor with the shared editor callback. The following table covers the final ten entries in game order.

| Field | Editor reader | Offset in module data |
| --- | --- | --- |
| `TauntRadius` | Float | `+0xD8` |
| `TauntAffects` | Tokens | — |
| `TauntDuration` | Time | `+0xDC` |
| `TauntFX` | Tokens | — |
| `TriggerFX` | Tokens | — |
| `AttributeModifierSelf` | Tokens | — |
| `AttributeModifierTargets` | Tokens | — |
| `TargetsUncontrollable` | Boolean | `+0xE0` |
| `AttributeModifierSelfRequiredTargets` | Boolean | `+0xE4` |
| `WhichSpecialPower` | Integer | `+0xE8` |

### Check the end of the block

Keep the existing special power template, filters and effect references. In a parser test copy, use distinctive scalar values so an offset error is easy to spot.

```ini
TauntRadius = 180
TauntDuration = 3000
TargetsUncontrollable = Yes
AttributeModifierSelfRequiredTargets = No
WhichSpecialPower = 2
```

Load the unit. Check for 180 at `+0xD8` as a float, the two distinct Boolean values and 2 at `+0xE8` as an integer. Confirm the next module loads. Use the mod's real power index in a match to verify range, targets and duration. The editor consumes target filters and FX names without resolving or executing them.

## Build and install

The companion archive `ROTWK_WorldBuilder_GitHub_Guides.zip` includes a reproducible builder under `WorldBuilder-INI-and-Search/src/`. It applies the INI changes and unit search together. Its output matched the 18 December 2026 reference executable byte for byte. It reads both input binaries as data and leaves them unchanged.

### Identify the inputs

Use the editor **before** the unit search and INI patch. A stock editor, a different mod revision or a previously patched copy will fail the input check. Identify files by SHA-256, even if their names match.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Input `worldbuilder.exe` | 34,451,456 | `25a8a27f2f12e6575f19a7a49c2dbed5b5392e57eeac0334c9d5c0501f2a376d` |
| Input `game.dat` | 29,184,000 | `b9a948436ef1b88c36cfab19f7c52369165511d9c1c79d89671eb21a1027be33` |
| Output `worldbuilder.exe` | 34,476,032 | `f84ce5a70ec6f6c4804c9fb25365bcb4ad86c49183403cba6be4aa8520ce3401` |

### Rebuild the editor

Use the directory containing `src/` as the working directory. The verified build used x86-64 Debian 13, Python 3.12.16, GCC 14.2.0 (Debian 14.2.0-19) with `-m32` support and GNU ld 2.44 with `elf_i386` support. Copy the two matching input files into `input/` and use an unused output path.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r src/requirements.txt
mkdir -p out
sha256sum input/worldbuilder.exe input/game.dat
python src/build.py input/worldbuilder.exe input/game.dat out/worldbuilder.exe
sha256sum out/worldbuilder.exe
```

The builder verifies the input hashes and original edit sites. It compiles `src/find.c`, links the helper with `src/wb.ld` and writes the generated code and tables to `.wbfind` at `0x0253A000`. The zero-filled `.wbcache` section starts at `0x02546000`. The builder updates PE relocations, sizes and checksum, then verifies the output digest before writing the file. If the digest differs, check the compiler, linker and source versions.

### Install and roll back

1. Close WorldBuilder. Back up the current `worldbuilder.exe` outside the game directory.
2. Copy the verified output into the ROTWK directory under the original filename. Keep the installed `game.dat`, BIG archives, language files and mod launch arguments unchanged.
3. Launch WorldBuilder with the mod enabled. Open a copy of a map. Find a unit, select it, place it and use **Save As** with a new filename.
4. Exit WorldBuilder, reopen the saved copy in a fresh session and check the object type and position. Start the map in the game to test any gameplay effects.
5. To roll back, close the editor and restore the backed-up executable. If loading fails, keep the exact INI path, line number, error text and any crash dump together with the two input hashes.

### Verification status

The original development checks exercised INI parsing, command slots, upgrade flags and simulated UI messages in an x86 emulator. The complete Windows workflow with the full mod, including saving and reopening a map, still needs a live test.
