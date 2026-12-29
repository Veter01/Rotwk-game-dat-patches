# 6. Check mounted archers firing while moving

[Guide index](../README.md) · [Verification](../Verification.md)

**Editor status** · The input editor recognizes the turret and movement settings used by the design. This patch preserves those names. The decision to play an attack animation during movement is made in the game.

## Check the data before changing code

1. Inspect both the unit and horde weapons. The intended setup uses `RotatingTurret = Yes`, `CanFireWhileMoving = Yes` and `CanFireWhileCharging = Yes`.
2. In the existing `AIUpdateInterface` turret section, check the controlled weapon slot, turn rate, natural angle and clockwise and counterclockwise deflection. The example design uses `PRIMARY`, a turn rate of 180, a natural angle of 0 and deflections of 180.
3. Check that the selected `W3DTankDraw` model has the named turret and projectile launch bone. Verify that every animation name exists in the asset set.
4. Keep distinct combinations for movement, firing during movement and the turret quadrants. Use the existing model's animation names.

```ini
AnimationState = FIRING_OR_PREATTACK_A MOVING TURRET_ANGLE_90
    Animation = MoveAndFireBow
        AnimationName = RURhrmArch_SKL.RURhrmArch_ATKF
        AnimationMode = ONCE
        AnimationBlendTime = 15
    End
    Flags = MAINTAIN_FRAME_ACROSS_STATES
    FrameForPristineBonePositions = 20
End
```

## Verify the condition table

Read the editor's string-pointer array at `0x02231078` using `base + 4 × index`. The entries below are present in this input. The table already represents the states required by the design.

| Condition | Index |
| --- | ---: |
| `MOVING` | 61 |
| `TURRET_ANGLE_90` | 307 |
| `TURRET_ANGLE_180` | 308 |
| `TURRET_ANGLE_270` | 309 |

## Test the game-side behavior

Compare an individual archer and a horde while stationary, moving, firing and moving while firing. Repeat with targets in all four directions. If shots occur while the horse stays in a movement-only animation, inspect whether the individual draw object receives `FIRING_OR_PREATTACK_A` in the same frame as `MOVING` and the turret-angle condition. A horde-level firing flag alone may leave the member's draw state unchanged. This check requires a live game. The editor update makes no change to the game's animation scheduler.
