# Restore combat power-point feed for regular troops

**Reference release:** `Ennorath_Feed_and_Experience_Fix.zip`

## Problem

The lower-rank regular troop experience definitions contained explicit fractional SkillPointsAward overrides, causing unexpectedly small or zero spellbook power-point gains on kills.

## INI repair

Open `data/ini/includes/experiencelevels.inc` in ____enrth_data.big.

- In MenTroopsLevel1, remove the exact line `SkillPointsAward = 0.5`.
- In MenTroopsLevel2, remove `SkillPointsAward = 0.75`.

Do not set both to zero or replace the existing ExperienceAward value. When the override is absent, kill feed follows the normal ExperienceAward-based award, as it does on ranks 3–5 in this data build.

The affected shared level definitions cover the reported group of regular troops: Gondor infantry and cavalry, Rohan axemen, spearmen and archers, Dale swordsmen and Arnor cavalry where those templates are included in the applicable TargetNames. Check the actual effective target list in the version being edited rather than changing every troop definition.

## Test

Compare kills of rank-1 and rank-2 troops with the corresponding higher ranks. Watch spellbook power-point accrual separately from hero/unit XP. Verify archers no longer produce zero feed merely due to the fractional override. Check the same definitions used by Gondor and Arnor knights and confirm kill awards were not increased by changing their ExperienceAward.

## Implementation references

`work/ennorath_feed_fix/build.py` (restore_feed), work/ennorath_feed_and_experience_fix/verify.py. This is a data-only correction, not a change to the executable.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
