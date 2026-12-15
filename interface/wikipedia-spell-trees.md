# Interactive spellbook trees and localized spell details

**Reference release:** `Ennorath_Wikipedia_Spellbook_Details.zip`

## Purpose

Replace oversized individual spell illustrations with an interactive faction spell tree. Clicking a node selects the corresponding spell and displays its information in a separate description panel.

## Integration

For each faction, read the current spellbook CommandSet, follow CommandButton to SpecialPower and Science, and record its actual cost tier, icon, name and description. Map the tree artwork's node positions to stable catalog spell indices. Pack faction tree assets in `art/textures/wikipedia/spell_tree/` inside __ennorath_wikipedia.big. The final reference artwork uses the no-glow 5- and 7-point variants where provided.

Render the tree, highlight only the selected spell, and use the same coordinates for node hit testing. Avoid hiding point costs with the selection outline. Draw the description on the right, with a separate localized cooldown line and usage text where present, instead of loading the former full-size spell image.

## Native changes

The tree builder generates per-faction position/index tables and extends the existing image path table at `0x1113D0C`. It reuses wiki_box, wiki_text, wiki_image and wiki_select_spell routines. The detailed spell builder splits cooldown and command instructions from description text, retains translations, ensures text stays within the native description limit, and adds a localized cooldown caption.

For example, the Imladris tree includes Erestor's Wisdom and Wisdom of the Valar in their correct positions. Do not hard-code translated spell names as IDs.

## Test

Click every node in each faction tree; compare the selected spell, point cost, icon and cooldown to the actual in-game spellbook. Verify scrolling/wrapping and that all tree regions remain clickable at different resolutions.

## Implementation references

`work/spell_trees/build.py`, tree.c, mapping.json and verify.py; `work/spellbook_details/build.py`. Input asset archive: upload/Ennorath_Spell_Trees_5_and_7_No_Glow.zip.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
