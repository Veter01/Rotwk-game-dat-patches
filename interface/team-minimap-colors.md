# Team colors on the minimap

**Reference release** `ROTWK_Allied_Minimap_Colors.zip`

Open **Settings → Other** and enable the team colors checkbox. The setting is off by default and saved locally in `Options.ini` as `ETMinimapAllyColor`. **Accept** applies and saves the change. **Defaults** clears the setting.

| Marker owner or context | Color with the setting enabled |
| --- | --- |
| Local player or a current ally | Blue `#4C94FF` |
| Current enemy | Red `#FF4444` |
| Neutral creeps, civilians, and neutral relationships | Original color |
| Spectator, unresolved owner, or missing player context | Original color |
The [minimap color build guide](allied-minimap-colors.md) lists the reference inputs and executable hooks.

## Engine and Options files

Resolve the owner for each marker and check the local player before looking up diplomacy. Filter neutral map players such as `PlyrCreeps`, `PlyrCreep`, and `PlyrCivilian` before using relationship checks, since targeting can treat creeps as hostile. Evaluate the current relationship so a change of alliance updates the marker. Preserve the alpha channel when overriding RGB.

| Reference virtual address | Purpose |
| --- | --- |
| `0x0044FB08` | Apply the resolved color at the ordinary blip tint call |
| `0x0044D8F5` | Apply it after the wall marker reads its original color |
| `0x00F23007` | Register and initialize the native checkbox |
| `0x00F2302E` / `0x00F23048` | Save and load the setting |
| `0x00F350C6` | Update visibility when switching Options pages |

The reference build adds the **Other** page as ID 5 in `apt/options.big`. It registers `AptOptions::ETPage5` and places `Options::ETMinimapAllyColor` under `NativeGadgets`. The shipped archive changes `Options.apt` and `Options.const`. Match the UI archive to the executable before installation.

## Localization

The active language pack supplies the tab title and checkbox text. Keep the keys when translating the values.

```text
APT:ETOther
  "Other"
END

APT:ETMinimapAllyColor
  "Show allied players in one color"
END
```

## Verification

The reference guide records emulator checks for both marker paths, diplomacy changes, spectators, preference saving, tab switching and missing strings. In a live match, compare own, allied, enemy and neutral markers, including walls and creep lairs. Toggle during a match, restart with the option enabled, then restore defaults and confirm that the original colors return.

Source reference for the implementation and build fingerprints `ROTWK_Allied_Minimap_Colors(1).md`.
