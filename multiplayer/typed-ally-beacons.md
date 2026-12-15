# Typed tactical beacons and minimap markers

**Reference release:** `Ennorath_Diplomacy_and_Hook_Beacon.zip; later TestNEWFITCH releases`

## Purpose

Replace the single default blue beacon effect with distinct tactical symbols. Display the correct symbol while choosing a target location, on the battlefield and on the minimap. Permit placement in single-player testing as well as supported multiplayer modes.

## Final controls

| Shortcut | Symbol | Suggested meaning |
| --- | --- | --- |
| Ctrl+B | Shield | Defend |
| Ctrl+C | Crossed swords | Attack |
| Ctrl+V | Question mark | Query / warning |
| Ctrl+X | Gold hook | Custom tactical marker |

The faction flags were removed. Ctrl+X was initially removed and then assigned the hook in a later request. The meanings are suggested labels; the symbol is the actual implemented behavior.

Press the shortcut, move the cursor and click a location to place the marker. In single-player, test the local rendering; in LAN and supported online games, preserve teammate visibility.

## Files and assets

Use a standalone `_____ennorath_ally_beacons.big`, not a repacked ____enrth_data.big. The reference archive includes overrides for data/ini/object/civilian/civilianprop.ini and data/ini/includes/fxparticlesystem.inc, mapped images at data/ini/mappedimages/handcreated/ennorath_beacons.ini, and the required texture/cursor assets. It also contains notification assets in the later diplomacy build.

The five leading underscores are intentional in the reference load order: the override must win over the normal archive for matching paths. Avoid loading obsolete beacon addons alongside it. The texture cache registers logical names ennbeacon01.tga, ennbeacon02.tga, ennbeacon15.tga and ennbeacon03.tga to compiled DDS entries under art/compiledtextures/en. A mismatched cache name or absent DDS leads to the magenta missing-texture squares seen in earlier tests.

## Engine implementation

- Intercept Ctrl+B/C/V/X on key-down and map to native beacon meta event 0x90; use the existing placement path. Check gameplay context and supported game modes.
- Send the type with the synchronized positional message; keep simulation object flags consistent while storing visual variants in drawable overrides. Suppress the old separate blue pulse.
- Use marker slots 1 (shield), 2 (swords), 15 (question) and 3 (hook) for matching model, cursor and radar images.
- On radar events, store the marker slot in the event extension, clear stale slot data when reusing events, use named MappedImages EnnBeaconMinimap01/02/03/15, and clamp the icon within minimap bounds. Fall back to the stock radar drawing if the mapped image is unavailable.
- Integrate cursor rendering with the native Windows/W3D cursor layer rather than showing the ordinary blue beacon icon during placement.

Reference hooks include key route 0x132A823, send position 0x83D61F, receive 0x77C637, style 0x77C814, radar record 0x77C8CE, radar draw 0x44DEEB, texture loading 0x4467B6, cursor selection 0x4997D8.

## Test

Place each type in skirmish and a two-client match; verify placement cursor, world symbol, radar icon, expiration and other players' visibility. Confirm the old blue effect and magenta squares are absent. Test many markers in sequence and near the minimap edge. Earlier minimap/placement revisions crashed; use a compatible late build and retest actual icon drawing.

## Implementation references

`work/ally_beacons/beacons.c`, hooks.s, build.py and verify.py; notification integration in work/diplomacy and testnewfitch_invite. The asset descriptions refer to user-supplied artwork, not stock game asset redistribution.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
