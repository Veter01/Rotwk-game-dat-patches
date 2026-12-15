# Resource distribution to allies

**Reference release** `ROTWK_Ennorath_PlayerTribute_No_RMB.zip`

Open **Players → Distribution** with the matching `game.dat` and `apt/playertribute.big` installed. The interface keeps an editable draft and transfers resources only when the player presses **Send**.

| Control | Behavior |
| --- | --- |
| Ally amount field | Set that player's amount directly |
| `+100`, `+500`, `+1000` | Left-click to add to that player's draft |
| Amount steppers | Adjust the associated field in steps of 100 |
| Selected allies and batch amount | Divide a typed total with **Split Evenly**, or use **Send** with a batch amount and no individual drafts |
| Mouse wheel | Scroll both ways through eligible players |
| **Your Resources**, **To Send**, **Remaining** | Show the current balance, planned transfer and projected remainder |

The final controls use a gray Send button and matching backgrounds for the totals. A right-click on a preset follows normal mouse dispatch. The wheel changes the visible player rows.

## APT and engine wiring

1. Edit `PlayerTribute.apt` with its `.const` and geometry. In the reference movie, the Distribution page is sprite 43, the table is sprite 33, the tab strip is sprite 77, and the visible row uses frame 4 of sprite 32. The batch amount uses the native `GameWindowGadgets.TextEntry` import.
2. Route preset presses, amount changes, row selection and submission through `TributeCommand` and the existing row callback. The native bridge keys drafts by the player row index so scrolling preserves values. Read the currently focused native amount field before calculating or sending totals.
3. For an even split, reserve amounts already assigned to other allies, cap the split at the available balance, then distribute the integer remainder among the first selected rows. Send through the existing transfer routine.
4. In the source rebuild, omit the old right-button hook at `0x005EDF3D` and remove its `tr=b` branch and APT hit-test callback. Retain the wheel hook at `0x0083EE14`. Read signed detents over the Distribution table and clamp the scroll offset within the visible range.

The builder paths in the original workspace are `work/tribute_no_rmb/build_apt.py`, `build_dat.py`, `tribute.c`, and `tribute_hook.s`. See the [resource distribution build guide](../apt/resource-distribution.md) for the original commands and byte anchors. See also the separate [hidden-row crash repair](../diagnostics/player-tribute-crash.md).

## Localization

Merge these entries into the active `lotr.str`. The existing game keys still supply stock labels such as **Send** and **Reset**. An absent custom entry displays the game's missing-string label.

```text
APT:EnnorathTributeAlly
  "Ally"
END
APT:EnnorathTributeTransfer
  "Transfer"
END
APT:EnnorathTributeOwn
  "Your Resources"
END
APT:EnnorathTributeSelected
  "Selected Total"
END
APT:EnnorathTributeDivide
  "Split Evenly"
END
APT:EnnorathTributePending
  "To Send"
END
APT:EnnorathTributeRemaining
  "Remaining"
END
APT:EnnorathTributePreset100
  "+100"
END
APT:EnnorathTributePreset500
  "+500"
END
APT:EnnorathTributePreset1000
  "+1000"
END
APT:EnnorathTributeUnavailable
  "Unavailable"
END
```

## Verification

The reference guide reports APT and emulator checks for both wheel directions, presets, steppers, stock right-button dispatch, colors and localization. For a live check, use at least three eligible allies. Scroll away from a drafted row and back, type a value and press Send while the field still has focus, and verify both a direct batch transfer and a split with an uneven remainder. Compare the amount sent and the remaining resources with the balances on the participating clients.
