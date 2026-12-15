# Localized Help page and Discord link

**Reference** Options Help v3 and its subsequent Options tab order fix.

The **Help** page appears below **Other** in Options. It shows a localized description and a button that opens the configured community link.

## Language pack

Add these four records to the active `lotr.str`. Replace the example URL with the mod's community invite. The game reads the URL from the active language pack when the player presses the button.

```text
APT:ETHelp
  "Help"
END

APT:ETHelpText
  "Find the mod's documentation and community below."
END

APT:ETHelpLink
  "Discord"
END

APT:ETHelpURL
  "https://discord.com/"
END
```

## Options and executable wiring

- The reference `Options.apt` adds Help as page 6. The movie switches the panel and selected-tab indicator through `ETSelectPage`. Page 5 remains Other.
- The Help button invokes `GameCode("ETOpenHelp", "1")`. The matched executable registers `AptOptions::ETPage6` and `AptOptions::ETOpenHelp`. The link callback checks the active page and resolves `APT:ETHelpURL` through GameText before opening the validated URL with the system handler.
- In the follow-up layout build, move the button, highlight and caption together in the Options `Navigation` placement. In reference sprite 347, frame 0, the Other button and highlight use Y=332 with caption Y=344. Help uses Y=392 with caption Y=404.
- The Discord icon is drawn from the existing Options texture atlas. The reference adds a 64 by 64 rectangle at (952, 64) in `art/Textures/apt_Options_1.tga`, maps image 377 to atlas 1, and samples it through `Options_geometry/378.ru`.

## Verification

In Options, click the captions and backgrounds for both tabs and verify the selected highlights. Check the description and button in each active language. Use a valid web URL, then remove the URL entry and check that the button launches nothing. Missing visible text follows the game's normal localization fallback.

The saved Help guide records APT, lookup and stubbed Windows API tests. A live Windows test should verify the actual browser or application launch.

See the [Help tab build guide](options-help.md) for the standalone build commands and the later combined Options layout.
