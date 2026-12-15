# Alliance, betrayal and invitation notifications

**Reference release:** `TestNEWFITCH_Invitation_Notice.zip`

## Purpose

Inform players when a negotiated alliance is established or broken, and privately notify the recipient when a new alliance invitation arrives even if the Players panel is closed.

## Configuration and assets

Use the native in-game notification box with defined notification styles:

- EnnAllianceMade: alliance established (handshake icon).
- EnnAllianceBroken: alliance broken (broken-chain icon).
- EnnAllianceInvitation: incoming request; include sender's display name.

Register these notification types in the effective `data/ini/ingamenotificationbox.ini`. Add the related icons to the asset addon and their mapped-image/texture definitions. Use matching Russian and English localization keys (GUI:EnnAllianceMade, GUI:EnnAllianceBroken, GUI:EnnAllianceInvitation); use the native formatter's parameter syntax for player names.

## Engine integration

Resolve the notification type through the native style resolver (0x6217B8) to obtain the actual font/icon/sound handles, then post a formatted localized message through the native banner (0x8EB66D) for 5000 ms. Do not pass an unresolved INI style object to the renderer. Clean up native string and style objects.

Accept/break are announced after the synchronized relationship change. Invitation notification hooks in the TestNEWFITCH branch run only after successful insertion of the pending request (0x156DC36 for normal player invites and 0x156DC5E for the synthetic bot-test invite). Compare the recipient to the current local player; do not show private invitations to unrelated clients. Leave the incoming request available in the Invitations tab.

## Test

Send a request with the target panel closed. The recipient sees the banner with sender name; other players do not see the private invite. Accept and break the alliance, check the relevant banners and icons, compare localization and ensure rejecting/duplicate requests do not create false alliance announcements.

## Implementation references

`work/diplomacy/diplomacy.c` (announce), `work/testnewfitch_invite/invitation.c`, build.py (notification and translation additions), verify.py.

## Reference implementation excerpt

The actual private invitation handler; it uses the native string/style wrappers declared in the original compilation unit. Insert the call only after a validated request enters the synchronized table.

```c
void announce_invitation(void *sender, void *recipient)
{
    void *players = AT(0x00de4928, void *);
    if (!players || FIELD(players, 0x10, void *) != recipient)
        return;

    void *locale = AT(0x00de4b04, void *);
    void *interface = AT(0x00de4830, void *);
    void *box = interface ? FIELD(interface, 0x9cc, void *) : 0;
    if (!locale || !box)
        return;

    GameString key;
    ((InitAscii)0x004374e0)(&key, "EnnAllianceInvitation");
    const void *type = ((FindNotice)0x00621e3a)(&key);
    ((Drop)0x00435d50)(&key);
    if (!type)
        return;

    NotificationStyle style;
    ((ResolveNotice)0x006217b8)(type, &style);
    if (style.font) {
        GameString format = {0};
        GameString message = {0};
        void *vtable = *(void **)locale;
        FIELD(vtable, 0x3c, GetText)(locale, &format, "GUI:EnnAllianceInvitation", 0);
        GameString name = FIELD(sender, 0x38, GameString);
        ((FormatWide)0x00adf750)(&message, text_data(format), text_data(name));
        ((ShowBox)0x008eb2ba)(box, 1);
        ((PostNotice)0x008eb66d)(box, &message, &style, 5000, 0, 0);
        ((Drop)0x004367b0)(&message);
        ((Drop)0x004367b0)(&format);
    }
    ((Drop)0x006214ae)(&style);
}
```

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
