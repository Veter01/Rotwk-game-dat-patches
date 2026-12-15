# Costs, recruitment sources and command points in Wikipedia

**Reference release:** `Ennorath_Command_Points_Complete.zip`

## Purpose

Display recruitment and construction prices, command-point usage and relevant upgrade prices directly in the encyclopedia. Explain summoned and unlock-only objects without claiming they have a standalone purchase price.

## Implementation

Read effective object BuildCost and CommandPoints, resolving macros and inherited ChildObjects. For recruitment buttons resolve UNIT_BUILD / HERO_BUILD to the recruited object. For upgrades resolve the referenced Upgrade's BuildCost. Use actual object identity, not display-name matching. Distinguish ordinary recruitment from a spell summon, hero summon, thrall recruitment, ring form or unbuildable building.

Example card metadata in English:

```text
Cost: 250 resources
Command Points: 60
```

These figures are illustrative. Populate from the actual INI rather than copying the example. For a spell-only summon, write “Summoned by a spell, no separate cost.” If a unit's command points are defined on a horde, avoid summing the same cost again on every member.

Generate exactly one cost/command-point line per relevant description. Preserve existing contextual text and cooldown information. Update Russian CSF/STR and English STR entries; do not insert literal English text into the Russian language table. Respect native text buffer limits and keep valid line breaks.

## Test

Sample cheap and elite units, heroes, builders, buildings, tavern recruitment, upgrades and summoned units from each faction. Verify prices and command points against actual in-game recruitment and the INI values. Check long paragraphs do not truncate.

## Implementation references

`work/spellbook_details/build.py` (cost and spell detail generation); `work/command_points/build.py` (collect, command_points, add_points), audit.py and crosscheck.py.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
