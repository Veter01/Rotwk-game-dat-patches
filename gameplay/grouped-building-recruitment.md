# Respect individual building level during grouped recruitment

**Reference release:** `Ennorath_Gameplay_Order_Fixes.zip`

## Purpose

When level-1 and level-3 production structures are selected together, a level-3 unit must not be recruited from a level-1 producer just because the group's command bar exposes the button.

## Engine implementation

Before submitting an order to each candidate producer:

1. Resolve its current CommandSet using the native object helper.
2. Verify the exact CommandButton exists in that set, including dynamic command-set changes.
3. If the button has NEED_UPGRADE, check its object and player upgrade requirements with the native any/all semantics.
4. Run the existing model-condition availability check.
5. If the producer is eligible, continue to native affordability, queue and production handling. Otherwise skip that producer.

Patch the two grouped-producer call sites `0xEDA269` and `0xEDC080` with producer_can_train. The helper uses native command-set lookup, button retrieval and player/object upgrade queries; do not copy the most advanced producer's availability state onto the entire group.

## Test

Select mixed-level barracks and issue a high-level unit's hotkey, then the on-screen button. Only qualifying buildings should train it. Repeat with all producers qualified, no producers qualified, multiple queued orders, and player-wide versus object-level upgrades.

## Implementation references

`work/gameplay_orders/gameplay.c` (producer_can_train), hooks.s and verify_patch.py.

## Reference implementation excerpt

These are the command-set and upgrade checks. The C file also defines native ABI typedefs, engine addresses and constants; use the complete original compilation unit to rebuild.

```c
static int command_set_contains(void *producer, const void *button)
{
    void *store = AT(void *, COMMAND_SET_STORE);
    if (!store)
        return 0;
    const void *name = NATIVE(GetCommandSetName, 0x69156b)(producer);
    void *command_set = NATIVE(FindCommandSet, 0x71efa2)(store, name);
    if (!command_set)
        return 0;
    for (unsigned slot = 0; slot < COMMAND_SET_SLOTS; ++slot) {
        if (NATIVE(GetCommandButton, 0x80c837)(command_set, slot) == button)
            return 1;
    }
    return 0;
}

static int meets_upgrade_requirements(void *producer, const void *button)
{
    if (!(FIELD(Word, button, 0x1c) & OPTION_NEED_UPGRADE))
        return 1;
    const void *const *first = FIELD(const void *const *, button, 0x28);
    const void *const *last = FIELD(const void *const *, button, 0x2c);
    int any = FIELD(Byte, button, 0x34) != 0;
    for (const void *const *item = first; item != last; ++item) {
        const void *upgrade = *item;
        if (!upgrade)
            continue;
        Word kind = FIELD(Word, upgrade, 4);
        int present = 0;
        if (kind == UPGRADE_OBJECT) {
            present = NATIVE(HasUpgrade, 0x691421)(producer, upgrade) != 0;
        } else if (kind == UPGRADE_PLAYER) {
            void *owner = NATIVE(GetOwner, 0x68b678)(producer);
            present = owner && NATIVE(HasUpgrade, 0x6ac2af)(owner, upgrade);
        } else {
            continue;
        }
        if (present == any)
            return any;
    }
    return !any;
}

int producer_can_train(void *producer, const void *button, void *control_bar)
{
    // The group button may be available on some selected buildings only.
    // Keep native affordability and queue handling in the individual command.
    return meets_upgrade_requirements(producer, button) &&
           command_set_contains(producer, button) &&
           NATIVE(CheckModelCondition, 0x942490)(control_bar, button, producer) != 3;
}
```

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
