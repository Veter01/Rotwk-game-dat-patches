# Radagast passive experience and mounted rank progression

**Reference release:** `Ennorath_Radagast_Experience_Fix.zip`

## Purpose

Fix the reported rank-1 stall only for the requested Radagast passive effect, including his eagle form. Do not grant passive XP to every hero.

## INI repair

In `data/ini/object/goodfaction/units/rohan/rohanradagast.ini`, the existing passive module on RohanRadagast and RohanRadagastaufdemAdler is configured as:

```ini
Behavior = PassiveExperienceEffectBehavior ModuleTag_EngineTestExperience
    StartsActive = Yes
    LevelByRank = Yes
    Interval = 2000
    Experience = 50
End
```

Set `IsTrainable = Yes` on the eagle object. Keep valid mount/dismount templates and native experience transfer. Remove the earlier temporary Upgrade_EngineTestMountedExperience test trigger and creation grant. Use RemoveModule ModuleTag_EngineTestExperience for RohanRadagast_Summoned, RohanRadagast_Yavanna and RohanRadagast_RingHero to prevent inherited unwanted grants.

The rank-based engine flag makes this XP correction opt-in. The earlier global hero behavior is not the intended configuration.

## Test

Recruit Radagast in his ordinary form, wait for rank 2, mount the eagle, wait for a later level and dismount. Check rank-dependent abilities and upgrades, and ensure unrelated heroes and the temporary variants do not receive passive XP.

See [PassiveExperienceEffectBehavior](../modding/passive-experience-effect.md).

## Implementation references

`work/radagast_experience/build.py`, rank_xp.s and verify.py. This is the subsequent repair of the live-reported test failure.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
