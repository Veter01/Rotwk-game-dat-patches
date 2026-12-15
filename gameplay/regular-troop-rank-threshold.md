# Restore normal regular-troop experience requirements

**Reference release:** `Ennorath_Feed_and_Experience_Fix.zip`

## Problem

An incorrectly reduced rank-2 requirement could make regular units level much too quickly, independently of the power-point feed issue.

## INI repair

In the same effective `data/ini/includes/experiencelevels.inc`, locate `ExperienceLevel MenTroopsLevel2`. Replace the erroneous numeric requirement:

```ini
RequiredExperience = 14.5
```

with the intended balancing macro:

```ini
RequiredExperience = EXPERIENCE_REQUIRED_GOOD_REGULAR_TROOP_2
```

Keep all other ranks, TargetNames, ExperienceAward, rank-up upgrades and FX intact. The patch also incorporates the two separate feed-override removals documented in [Power-point feed](troop-power-point-feed.md). It does not globally increase or decrease XP rewards or cavalries' kill feed.

## Test

Check the effective macro definition, then award controlled combat XP to a troop that uses MenTroopsLevel2. Verify it ranks up at the expected value. Compare Gondor/Arnor knights and the reported infantry units, and check spellbook point gains independently.

## Implementation references

`work/ennorath_feed_and_experience_fix/build.py` (restore_level_two) and verify.py.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
