# Passive experience for Gondor swordsmen

**Reference release:** `Ennorath_Gondor_Swordsmen_Passive_XP.zip`

## Configuration

In `data/ini/object/goodfaction/hordes/men/menhordes.ini`, add this behavior specifically inside Object GondorFighterHorde:

```ini
Behavior = PassiveExperienceEffectBehavior ModuleTag_GondorSwordPassiveXP
    StartsActive = Yes
    LevelByRank = Yes
    Interval = 2000
    Experience = 5
End
```

Use the engine with the rank-based passive horde XP repair. The interval is two seconds and the grant is five XP per tick via the corrected rank-distribution path. Do not put this module on every individual member or every Gondor unit.

## Summoned variants

Prevent inheritance into temporary summoned versions by using RemoveModule ModuleTag_GondorSwordPassiveXP in the four child objects GondorFighterHorde_Summoned, GondorFighterHorde_SummonedUpgraded, GondorFighterHordeUpgradet_Summoned and GondorFighterHordeBoromirRing_Summoned.

## Test

Recruit a normal battalion; observe the experience bar, rank-2 upgrade and banner/level FX. Test loss of members and subsequent rank-ups, and ensure the summoned variants, spearmen and archers have not inherited the passive module. Earlier tests showed XP reaching the bar threshold without advancing rank; the corrected horde grant explicitly checks rank advancement.

See [PassiveExperienceEffectBehavior](../modding/passive-experience-effect.md).

## Implementation references

`work/gondor_passive_experience/build.py`, horde_xp.s, verify.py. The module was limited to the requested normal swordsmen instead of applying XP to all troops.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
