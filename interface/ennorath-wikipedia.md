# Ennorath in-game Wikipedia

**Reference release:** `Ennorath_Wikipedia_Rhun_Encyclopedia.zip and later Wikipedia releases`

For the reference v25 port and build steps, see the [in-game Wikipedia build guide](in-game-wikipedia.md).

## Purpose

Provide an in-game encyclopedia and command-hotkey editor that reflects Ennorath's effective faction data. It is an extension of the earlier ROTWK Wikipedia, not an external web page.

## Player workflow

Open Wikipedia in the main menu. Select a faction emblem, then Spellbook, Heroes, Units or Buildings. Select a card to view its portrait, recruitment source, price, command points and available actions; click an action to read its description or its key cell to change a supported hotkey. Use Back, Defaults and Accept to navigate and save. See the separate [navigation](wikipedia-main-menu.md) and [hotkeys](wikipedia-hotkeys.md) guides.

The Ennorath edition includes Gondor, Arnor, Rohan, Lothlórien, Imladris, Dwarves, Isengard, Mordor, Misty Mountains, Angmar and Harad. Rhûn is marked as Coming Soon; its detail tabs are disabled. The catalog also includes neutral and summoned objects where appropriate.

## Required files

| Game path | Responsibility |
| --- | --- |
| game.dat | Native UI, compiled catalog, key editing and dispatch |
| apt/mainmenu.big | Main-menu entry and callback |
| __ennorath_wikipedia.big | Mod-specific wiki textures, faction emblems and covers |
| lang/russianpatch201.big | Russian translation entries |
| english_localization/lotr.STR | English localization source for the language package |
| ____enrth_data.big | Authoritative INI definitions for the game data build |

The English STR is a localization source, not a second language archive to load blindly. Use the actual language-pack workflow.

## Build and update the catalog

1. Extract effective INI definitions (including includes and inherited ChildObjects).
2. Join each build/recruit/summon CommandButton to the referenced Object and related CommandSet; resolve alternate command sets and linked special powers, upgrades and sciences.
3. Keep stable internal identities for cards/actions. Use localization keys for names and descriptions and actual SelectPortrait / ButtonImage mapped images for art. Include summoned units and structures even when no ordinary build command exists.
4. Regenerate compiled card, action, faction and image tables. Do not rely on INI changes automatically updating native wiki arrays.
5. Rebuild the relevant localization entries and art pack, then install the compatible game.dat and APT file as one version. Validate all table counts, offsets and references before loading the UI.

## Regression checklist

Check each faction's available tabs, long descriptions and scrolling; select a card, edit a supported key, navigate back, reopen the wiki and start a match. Compare cards with actual in-game objects. Verify text and icons at different resolutions and in both language packs.

## Implementation references

Top-level catalog.py, data.py, update_wiki.py, build_rhun_all.py and subsequent work/catalog_corrections builds. Earlier stock reference: patches/interface/in-game-wikipedia.md (its v25 Options entry and large spellbook pictures are superseded in Ennorath).

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
