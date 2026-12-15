# Charge special-power money cost when cooldown begins

**Reference release:** `Ennorath_Weapon_Switch_and_Paid_Cooldown_Test.zip`

## Purpose

A paid ability should spend resources when it actually commits and its cooldown begins, not when selecting the ability, entering target mode or issuing a canceled command.

## INI configuration

Add MoneyCost to an existing SpecialPower definition; retain its existing Enum, ReloadTime, requirements and targeting.

```ini
MoneyCost = 100
```

All CommandButtons and behavior SpecialPowerTemplate references must point to the same defined power. The test duplicates Faramir's Wound Arrow into SpecialAbilityEnnorathTestFaramirWoundArrow and adds MoneyCost = 100; it is an isolated test ability, not a permanent rename of his ability.

## Engine implementation

Initialize a synchronized cast record with the payer and debit status. Extend its scratch storage from 12 to 16 bytes. Keep affordability checks, but debit once at commit (when the power's recharge updates), covering local and shared timers and instant/target/location paths. Avoid charging on the targeting preview, pathing to a target, invalid cast, or cancel before commitment. Keep free abilities unchanged.

Reference commit sites: `0x896F75`, `0x991612`, `0x6AD226`; instant/object/location dispatch: `0x853000`, `0x855141`, `0x855323`; cast initialization: `0xF4A064`. Check the balance again at the actual commit and prevent duplicate debit from multiple branches.

## Test

With 500 resources, target and cancel (remain 500), then successfully cast (400 when cooldown begins). Test insufficient funds, a target dying during approach, shared cooldown, point target, instant power, two simultaneous casts and free powers. Compare all network clients.

## Implementation references

`work/weapon_switch_paid_cooldown/build.py`, `hooks.s` and `verify.py`. Earlier baseline documentation: patches/modding/special-power-money-cost.md.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
