# 3. Add RespawnButtonImage to PortraitUpgrade

[Guide index](../README.md) · [Rule format](../Build.md#how-a-field-reaches-its-reader) · [Source](../src/build.py)

The Upgrade Five design lets a portrait upgrade specify the fortress button image used when a hero can be revived. The input editor already has a custom `PortraitUpgrade` registration.

## Example

Add the following line beside `Portrait` and `ButtonImage` inside the existing `PortraitUpgrade` block. Choose an image identifier available in the mod.

```ini
RespawnButtonImage = MyHeroReviveIcon
```

The field belongs to the portrait upgrade. Preserve the hero's existing `RespawnUpdate` definition and its own `ButtonImage`.

## Implement the editor change

1. Follow the earlier registration at `0x0250B966` to the constructor at `0x0250B9B8`. The binder points at the six-row table at `0x0250CD3C`.
2. Use that table's `ButtonImage` row at `0x0250CD8C` as the marker. Similar image fields occur throughout the editor.
3. Add `("RespawnButtonImage", 0x0250CD8C, 3)`. Mode 3 consumes one required identifier. The existing module allocation and the ordinary portrait fields stay unchanged.

## Verify

Load a hero with the extra line and its original `ButtonImage`. Repeat with the new line removed. Both definitions should load. The automated scope test checks that reading this name leaves the original data unchanged.

In a compatible game, apply the upgrade, lose the hero and inspect the revival icon in the fortress. WorldBuilder does not render this fortress menu.
