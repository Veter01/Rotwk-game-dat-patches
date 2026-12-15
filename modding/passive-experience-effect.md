# Passive and area-based experience gain

**Reference release:** `Ennorath_Gondor_Swordsmen_Passive_XP.zip`

## Purpose

Grant or remove experience periodically without requiring combat. Apply it to the object itself, or to filtered objects within a radius. The later rank-based repair is important for real rank-ups, not just changing an experience bar.

## INI configuration

Self-only passive experience, as used for Gondor swordsmen:

```ini
Behavior = PassiveExperienceEffectBehavior ModuleTag_PassiveXP
    StartsActive = Yes
    LevelByRank = Yes
    Interval = 2000
    Experience = 5
End
```

For an area effect:

```ini
Behavior = PassiveExperienceEffectBehavior ModuleTag_ExperienceAura
    StartsActive = Yes
    EffectRadius = 400
    Interval = 2000
    Experience = 30
    AllowSelf = No
    AllowFilter = ALL -STRUCTURE
End
```

Customize the filter to your intended recipients and test alliance restrictions; the example is not a recommended balance preset. Omit EffectRadius (or use zero) for self-only experience. The radius path respects AllowSelf; the self-only path grants directly to its source. Interval is in milliseconds (default 2000). Experience is signed; positive values grant XP, negative values remove it. LevelByRank is a later addition, not available in the initial engine demo.

Additional optional fields:

- TriggeredBy, RequiresAllTriggers, ConflictsWith, RequiresAllConflictingTriggers: upgrade-based activation.
- RequiredModelConditions: require the listed model-condition flags.
- EffectFX: visual effect on the source; ExperienceGainFX: effect on recipients.
- StartsActive: defaults to Yes.
- AllowFilter: native object-filter expression.

## Engine implementation

Reuse the native aura lifecycle for scheduled scans and native level-grant logic for recipients; reject dead/ineligible objects and avoid double-applying an area aura to both horde parent and members. The original passive XP registration redirects the aura module name/key and tick paths at `0x659AC2`, `0x89F413`, `0x89F47E`, `0x89F114`, `0x89F6BD`.

The follow-up extends the passive behavior field table with LevelByRank at data +0x1D3. The hero/rank XP hook is at `0x14B8BB6`; the horde distribution hook is at `0x14B8BFC`. Check the experience tracker for rank advancement after the horde grant (`0x79D141`). This opt-in path prevents applying the rank correction indiscriminately to heroes and other existing effects.

## Test

Watch a trainable rank-1 object until it passes the level-2 threshold. Verify rank, rank upgrade, abilities and displayed XP all change; test a damaged horde, max level, mount/dismount, and negative XP. Test an otherwise identical object lacking the behavior. See [Gondor swordsmen](../gameplay/gondor-swordsmen-passive-xp.md) and [Radagast](../gameplay/radagast-passive-xp.md) for actual data presets.

## Implementation references

`work/engine_upgrade_three/hooks.s`, `work/radagast_experience/rank_xp.s`, `work/gondor_passive_experience/horde_xp.s` and their build/verify scripts. The first demo had live-reported level-up failures; the rank-based version supersedes it.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
