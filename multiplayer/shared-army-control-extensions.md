# Shared control of allied units, structures and upgrades

**Reference release:** `TestNEWFITCH_Shared_Control.zip`

For the original v9 setup and language keys, see the [Shared Army Control build guide](shared-army-control.md).

## Purpose

Extend the existing Shared Control option to cover eligible allied buildings as well as troops: recruit units, buy upgrades, use building abilities and see the relevant allied lower-panel entries. The owner remains the owner of all objects and resources.

## Player workflow

Enable Shared Control in the room rules. Establish an alliance and grant control from the Players dialog. Select an eligible allied object and issue orders. Recruit from an allied building or upgrade allied troops using the appropriate buttons. The recipient of shared control must not be able to demolish the owner's buildings.

A grant is directional. The other player does not automatically grant their own objects back. Revoking the grant or breaking the alliance removes authority.

## Native implementation

Replace the shared-order object predicate with one accepting mobile units and valid STRUCTURE objects, excluding spellbooks. Preserve owner/local player checks for ordinary objects. Use the existing sender-based shared-control authorization for synchronized and explicit commands; do not bypass authorization just because an object appears in a UI selection.

Use the actual object's owner for UI requirements and cost/queue operations when the viewer has valid control. The reference extends unit building, player/object upgrade, revive, construction and queue cancellation paths, and permits the authorized hero and porter entries in the lower bar.

Key sites in this branch: 0xF511F8 / 0xF51243 / 0xF5141B (object predicate); 0x9427A0 (command UI owner); 0x940C6B / 0x940FC0 (cancel queues), 0x940D15 / 0x940ED8 (upgrade operations); 0x92BBF3 / 0x92CEC9 / 0x92CB4A (lower-panel entries).

For demolition, enforce ownership in both the Sell button and actual sell-selected operation, including Delete or cancellation of an unfinished building. Reference sites: 0x9411FA, 0x77B329 and 0x77B1C1. Do not permit a UI shortcut to bypass server/simulation ownership checks.

## Test

Use two players. Grant control to only one; train a unit and upgrade a building and troop. Observe changes on both clients and check the correct owner's money/queue. Check visible allied hero/worker entries. Attempt Sell and Delete on completed and unfinished allied buildings (must fail); verify owner demolition still works. Revoke and break an alliance and repeat attempts.

## Implementation references

`work/testnewfitch_shared/shared.c`, hooks.s, build.py, verify.py. See also [shared control groups](shared-control-groups.md) and [tunnel unloading](shared-tunnel-unloading.md).

## Reference implementation excerpt

The reference predicate, command UI owner resolver and demolition check. These helpers require the native functions linked by the build script and the synchronized command hooks listed above.

```c
#define THIS __attribute__((thiscall))
#define AT(address, type) (*(type *)(address))
#define FIELD(pointer, offset, type) AT((const char *)(pointer) + (offset), type)

extern int THIS is_mobile_unit(void *object);
extern unsigned char THIS has_local_control(void *object);
extern void *THIS object_owner(void *object);

enum {
    FOUNDATION_CONSTRUCT = 1,
    FOUNDATION_CANCEL = 2,
    UNIT_BUILD = 3,
    CANCEL_UPGRADE = 9,
    SELL = 22,
    REVIVE = 46,
    DOZER_CONSTRUCT = 53,
    DOZER_CANCEL = 54,
};

int THIS is_shareable_object(void *object)
{
    if (!object)
        return 0;
    if (is_mobile_unit(object))
        return 1;
    const void *type = FIELD(object, 4, const void *);
    // Structures can be immobile and have no AIUpdate. Never share a spellbook.
    return type && (FIELD(type, 0x108, unsigned char) & 0x80) &&
           !(FIELD(type, 0x117, unsigned char) & 0x08);
}

static void *local_player(void)
{
    void *list = AT(0x00de4928, void *);
    return list ? FIELD(list, 0x10, void *) : 0;
}

void *command_ui_player(void *object, unsigned command, void *viewer)
{
    if (viewer != local_player())
        return viewer;
    if (command == SELL || command == FOUNDATION_CANCEL || command == DOZER_CANCEL)
        return object_owner(object) == viewer ? viewer : 0;

    const int uses_owner = command == FOUNDATION_CONSTRUCT ||
                           (command >= UNIT_BUILD && command <= CANCEL_UPGRADE) ||
                           command == REVIVE || command == DOZER_CONSTRUCT;
    return uses_owner && has_local_control(object) ? object_owner(object) : viewer;
}

int owns_local_sell_target(void *object)
{
    void *player = local_player();
    return object && player && object_owner(object) == player;
}
```

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
