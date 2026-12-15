# Faramir critical-hit visual effect correction

**Reference release:** `Ennorath_Test_Build_Repairs.zip`

## Faramir

The initial CriticalStrikeBehaviour demo deliberately selected FX_BlackRiderMorgulBlade and an extra conditional sword damage nugget. The FX created an unwanted red visual tint while attacking. Remove the line `TriggerFX = FX_BlackRiderMorgulBlade` from ModuleTag_EngineTestCritical in data/ini/object/goodfaction/units/gondor/gondorfaramir.ini. This retains the critical logic without the inappropriate visual effect.

A critical-only damage nugget is conditional, not a permanent increase in DisplayMeleeDamage or DisplayRangedDamage. Compare actual damage with the stat panel; a separate display change is needed if the design requires a critical/chance indicator.

## Test

Fire from the bow and use the sword, observing ordinary and critical hits. Confirm the Morgul tint is gone and the original conditional damage still functions.

## Implementation references

`work/test_build_repairs/build.py` (faramir).

## Verification status

The data repair was inspected in the saved build. The panel was not extended to display all conditional damage bonuses. Live visual testing is recommended.
