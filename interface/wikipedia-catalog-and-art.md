# Faction catalog, artwork and command-card maintenance

**Reference release:** `TestNEWFITCH_Random_Handicap_and_Wiki.zip (latest worker-card fix); earlier Wikipedia catalog releases`

## Purpose

Keep the wiki consistent with the Ennorath roster instead of relying on the base-game encyclopedia. This guide covers how to maintain the catalog, rather than a gameplay balance change.

## Catalog maintenance procedure

1. Resolve the effective INI object (including inheritance), its source building/spell/hero, CommandSet, alternate forms and button images. Include identical-looking units as distinct objects only when they are actually different templates.
2. Regenerate or edit the native card using stable object and action IDs. Remove duplicate abilities by ID and context, not a localized name shared by unrelated commands.
3. Preserve the localized label for every action and use its actual ability icon, command default and description. Passive entries must not expose key capture.
4. Update the art pack with the supplied faction covers and emblems (including green Rohan horse and red Harad snake), preserving image dimensions, transparency and the renderer's mapped names. Use actual unit SelectPortrait images rather than spellbook images.
5. Update translated names, ability text and build sources in the active localization. Rhûn remains Coming Soon with disabled detail tabs. Include neutral creeps, taverns, fortress expansions and summons where the actual mod provides them.

## Specific corrections to keep

- Arafant: expose the Strategy of War toggle; use its actual command ID.
- Isengard: include the building-plot card that constructs Auxiliary Machinery, Repair Crane and other relevant add-ons.
- Angmar: include the Iron Crown Banner summoned by Rogash; remove Call of Beasts from the Dark Queen's Priest card.
- Gunbatar: remove the duplicate Mercenary Arrows row, keeping the valid entry.
- Citadel Guards: do not show the hedgehog formation or the added generic Combat Tactics entry (the final request removed the hedgehog entry).
- Arnor: Círdan's spellbook entry keeps the switching command and Ring of Narya.
- Keep the proper summons, units and hero origin classifications, including Treebeard in Lothlórien and Gloin in Erebor.

### Latest Lothlórien builder correction

In the compiled worker card, restore action `Command_PorterConstructLothlorienYavannasBeistand` (Shelter) at its previous position; remove `Command_ConstructImladrisFortress`. The latest builder-card correction operates on the wiki data in game.dat only, restoring the action from the earlier card. It does not by itself reverse an earlier gameplay command-set override in the separate Lothlórien builder BIG. Review that file independently if the actual build menu should also change.

## Test

Compare every edited card to the applicable actual object and command set. Check the names, roster source, ability icons and descriptions, unique actions and faction artwork. The wiki's compiled catalog and gameplay INIs can be different if only one was updated.

## Implementation references

`work/catalog_corrections`, work/wiki_neutrals, work/recruitable_units, work/cirdan_summon, work/isengard_pads, work/wiki_errata, work/wiki_araphant; `work/testnewfitch_followup/build.py` and `work/testnewfitch_handicap/build.py` (patch_card).

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
