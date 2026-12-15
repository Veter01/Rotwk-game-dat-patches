# Testing level-gated peasant conversion

**Reference release:** `Ennorath_Test_Build_Repairs.zip (temporary test configuration)`

## Purpose

Expose a test of the horde replacement feature on the actual Rohan Peasant battalion, with a rank-2 prerequisite, allowing a player to observe experience and transformation in-game.

## Reference setup

The temporary demo targets RohanPeasantHorde_modneu in `data/ini/object/goodfaction/hordes/rohan/rohanhordes.ini`. Add an opt-in test upgrade and passive XP module, then use an UnpauseSpecialPowerUpgrade triggered by Upgrade_ObjectLevel2 with SpecialAbilityAngmarThrallMasterSummonOrc (the existing power used by this transformation). The starter SpecialPowerModule ModuleTag_SchwertkmpferStarter starts paused.

Create a test command cloned from Command_SpecialAbilityTogglePeasentFighter, removing its old temporary enable conditions, and put the cloned Command_EnnorathTestPeasantFighter in slot 3 of RohanBauernHordeCommandSet. Add a distinct rank-2 ExperienceLevel targeting the peasant horde and its four member templates, with RequiredExperience = 21, Rank = 2 and Upgrades = Upgrade_ObjectLevel2. The demo uses passive XP 10 every 2000 ms.

## Test

Recruit that actual battalion, check the conversion command at level 1, watch it reach level 2, then transform and inspect rank, upgrades, remaining members and command points.

## Deployment note

Subsequent Radagast/Gondor XP repairs deliberately removed the experimental peasant XP grant and test upgrade; do not document this demo as an enabled final gameplay preset. For a permanent conversion choose your own prerequisite, button and rank configuration, and use [Horde transformation](../modding/horde-mounted-transformation.md).

## Implementation references

`work/test_build_repairs/build.py` (peasants, command_button, peasant_level); `work/radagast_experience/build.py` (removal of temporary test grants).

## Verification status

Demo configuration verified in the saved build scripts. Later test grants were removed; a permanent peasant conversion is not certified.
