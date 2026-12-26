# Building Ennorath’s in-game encyclopedia for Rise of the Witch-king

Ennorath’s **Wikipedia** is an in-game encyclopedia for *The Battle for Middle-earth II — The Rise of the Witch-king*. Its APT menu button sends `ETWikipedia` to the existing Options handler. The modified `game.dat` then draws a native overlay. It owns the page transitions, input, fades and catalogue. BIG archives provide the menu and artwork, and the active language table supplies the text.

This guide reconstructs the Windows 32-bit implementation from the compiled files. The ActionScript snippets and C++17 example are readable reconstructions. The package includes a read-only Python inspector. Game binaries, asset archives and full language packs stay outside the repository.

## Choose a starting point

| Goal | Start here |
|---|---|
| Recreate the click and hover effects | [Find the active movie](#wire-the-menu-button), follow the button layers and check the release action. |
| Reproduce page changes, Back and the fade | Follow [the navigation walkthrough](#reproduce-the-page-transitions) and [the fade calculations](#recreate-the-fades-and-the-return-to-apt). |
| Change an existing article or cover | Follow [the first edit](#make-a-first-edit) with a working Ennorath installation. |
| Build a similar screen in another mod | Run [the C++ example](#run-the-example-without-the-game), then connect the [menu](#wire-the-menu-button) and [renderer](#draw-the-screen-and-handle-input). You need access to the host’s UI code or equivalent native integration points. |
| Inspect the reference implementation | Use [the inspector](#inspect-the-reference-files) to export the records and [the binary map](#binary-map) to verify how the game reads them. |

> **Why the BIG alone cannot enable Wikipedia**
>
> The baseline executable has an Options handler but no `ETWikipedia` branch. Even if you make it load the new menu, it still lacks the screen, input handling and article tables. The two executables also differ in many unrelated features. A complete binary diff would bring those changes across too.

## Make a first edit

This exercise changes one hero’s visible name. It checks the entire route from the menu to the active language pack before you spend time adding artwork or writing new code.

1. Work in a copy of a functioning Ennorath setup. Back up the executable, the active language pack and the menu archives. Keep the mod’s other UI, command and mapped-image resources installed.
2. Open **Encyclopedia** or **WIKIPEDIA**, depending on the active menu. Select **Gondor → Heroes → the first entry**. Its internal faction ID is `Men`. Its first hero uses the key `WIKI:Ennorath.Men.1.1.Name`.
3. Open the active `data\lotr.str` from the mod’s language pack. Find that exact key and temporarily change its value to `Gandalf [wiki test]`. If the key is absent, add the three-line entry below. Keep one definition per key.
4. Save the **complete** language table at its original internal path. Repack the language archive if needed. Restart the game and return to the same hero.
5. Check that the name changed and that the portrait and powers stayed the same. Restore the final name after the test. If the marker never appears, check which language archive the game actually loads.

```text
WIKI:Ennorath.Men.1.1.Name
"Gandalf [wiki test]"
END
```

The first hero occupies **slot 0**. Its key ends in **`.1.1.Name`**. The next slot uses `WIKI:Ennorath.Men.Extra.1.GondorGandalfWhite_mod.Name`. Read keys from each card. Generating them from the visible list position can translate the wrong hero.

## Run the example without the game

The C++17 example uses `examples/wiki.hpp`, `examples/demo.cpp` and `examples/wiki.en.str`. It tests the menu command, Controls, the Gondor flag, Heroes, Gandalf, Wizard Blast, key capture cancellation, Back, fading and reopening. It prints the translated labels for each stage.

On Windows, open a Visual Studio Developer Command Prompt with C++ support and run these commands from the repository root.

```bat
cl /std:c++17 /EHsc examples\demo.cpp /Fe:demo.exe
demo.exe
```

With GCC or Clang, use the equivalent C++17 build.

```sh
g++ -std=c++17 -Wall -Wextra examples/demo.cpp -o demo
./demo
```

The last line should read `Routing, scaling, text, navigation, fades and reopening passed.` The demo includes two hub entries, a title-only Key Bindings view and one hero. It simulates time and produces a draw list. It does not change any key bindings. Your host supplies the renderer, clock, callbacks and input events.

## Wire the menu button

### 1. Find the movie that actually runs

The baseline in `NewGameDat.zip` requests `MainMenu.apt`. The modified executable in `Original.zip` requests `EnnoMenu.apt`, then checks the mounted files before opening a movie. Both ZIPs contain a file named `game.dat`. Extract them separately.

| Priority | Loader condition in the modified build | Movie and button | Caption key |
|---|---|---|---|
| 1 | All 92 required `EnFront` paths exist | `apt/menuexport.big` → `EnFront.apt` → `ENMenu6` | `ENUI:Wiki` |
| 2 | The first check failed and `EnnoMenu.apt` exists | `_________ennorath_wikipedia.big` → `EnnoMenu.apt` → `MyHeroesButton` | `APT:ETWikipedia` |
| 3 | Both checks failed and `MainMenu.apt` exists | `apt/mainmenu.big` → `MainMenu.apt` → `ENMenu6` | `ENUI:Wiki` |

The last row describes the custom `MainMenu.apt` from `apt(1).zip`. A stock menu with the same filename can have different buttons. If every check fails, the original request remains unresolved. The fallback tests check movie names, so keep each movie’s companion files intact.

The first check looks for `EnFront.apt`, `EnFront.const`, `EnFront.dat`, 82 numbered files in `EnFront_geometry/` and seven `art/Textures/apt_EnFront_N.tga` files, with `N` from 1 through 7. The file names refer to the **mounted game filesystem**. They can come from different BIG archives.

- `apt(1).zip` supplies the first 85 paths in `apt/menuexport.big`. That BIG also contains a distinct `MenuExport.apt` and its own textures. Leave those files in place.
- The seven `EnFront` atlases are in `_____ennorath_interface_images.big` in the separate `Ennorath_Images_Merged.zip` asset pack. The APT and Wikipedia archives alone leave those seven paths missing.
- With just the APT and Wikipedia sets mounted, the predicted result is `EnnoMenu`. Add the interface images and it becomes `EnFront`. Other mounted archives can change this result. The [archive check](#check-the-active-menu) prints both the missing paths and the predicted movie.

For a new port, work on the movie your host loads. You can keep its existing loader and give a spare menu slot the release action below. The reference loader priority matters when testing the original Ennorath build.

### 2. Rebuild the dedicated button in EnFront or MainMenu

The two movies use the same structure. APT draws the button and dispatches a single command. Once the command reaches the native code, switching factions, categories and articles requires no additional APT movie.

1. Extract the active movie with its matching `.const`, `.dat` and `_geometry` directory. Keep an unmodified set for comparison. With the [APT Converter](https://www.the3rdage.net/item-708) workflow, use `apt2xml.exe EnFront` in a staging folder. Substitute `MainMenu` if that is the movie you are editing.
2. On the root timeline’s first frame, locate the placement named `ENMenu6`. Follow its character reference to sprite **139**. In these files it sits at depth **276**, at **(54.4, 585.956)** on a **1024 × 768** stage. The nearby `ENMenu5` is the regular Options button. Preserve its separate handler.
3. Open the first frame of sprite 139. Recreate or retain the three layers below. Depth is local to this sprite. If your movie already uses these IDs, allocate free IDs and update every reference together.
4. Keep `hi` hidden at initialization and stop the one-frame sprite. Bind the three action records to button **137**. Put the release code on the button, where `hi` resolves to its sibling in sprite 139.
5. Check the texture mappings, rebuild with `xml2apt.exe EnFront` and repack the complete movie set. First test an unchanged converter round trip. If it changes behavior, retain the original compiled set for the integration test. [pySAGE](https://github.com/ClementJ18/pySAGE) is another option for inspecting the movie.

| Depth | Character | Role |
|---|---|---|
| 1 | Shape `134` | Draws the normal button |
| 3 | Sprite `138`, instance `hi` | Contains shape `135` at depth 1 and draws the highlighted button |
| 5 | Button `137` | Handles input. Its hit-only record points to character `136` with flag `0x08` |

Keep the button’s own two triangles and four hit vertices. Their local bounds are approximately **240 × 45.511** at the origin. The tiny transparent shape in `136.ru` alone does not describe that clickable rectangle. The hit record’s flag and the release event’s mask belong to separate records.

| Trigger | Mask in button 137 | Action |
|---|---|---|
| Sprite frame 0 | Separate frame action | `hi._visible = false`, then `stop()` |
| Pointer enters or returns over the button | `0x25` | `hi._visible = true` |
| Pointer leaves or rolls out | `0x112` | `hi._visible = false` |
| Mouse released over the pressed button | `0x08` | Hide the highlight and solo panel, then send the wiki command |

The following is a readable reconstruction of the release handler. In a converted XML file, edit the corresponding actions and operands. The converter reads its own XML format.

```actionscript
on (release) {
    hi._visible = false;
    _root.SoloPane._visible = false;
    _root.GameCode("Options", "ETWikipedia");
}
```

The root function `GameCode(func, params)` builds the URL from `"FSCommand:" + _root.CodePrefix + "::" + func`. Here `CodePrefix` is `AptMainMenu`. The target is `params`. The dispatched pair is therefore **`FSCommand:AptMainMenu::Options`** and **`ETWikipedia`**. The neighboring `ENMenu5` uses `_root.GameCode("Options", false)` in EnFront and calls `_root.SettingsButton()` in MainMenu. Keep the capitalization exact.

The compiled release pushes `ETWikipedia` before `Options` because the VM takes arguments from the stack. Use the source order shown above. The release block contains no `HideMainMenu` or `gotoAndPlay` call. There is no need to add a Wikipedia frame to `Options.apt`.

#### Match the artwork in both states

Read the texture ID from the `s tc` line of the shape’s `.ru` file. Resolve it through the **same movie’s** `.dat` mapping. These coordinates are source pixels in the atlas. Both shapes use a 450 × 64 pixel region with scales 1.875 and 1.40625.

| Movie | State | Shape | Texture ID → atlas | File under `art/Textures/` | Source origin |
|---|---|---|---|---|---|
| `EnFront` | Normal | `134.ru` | `94 → 2` | `apt_EnFront_2.tga` | (453, 949) |
| `EnFront` | Highlight | `135.ru` | `198 → 7` | `apt_EnFront_7.tga` | (470, 399) |
| `MainMenu` | Normal | `134.ru` | `94 → 2` | `apt_MainMenu_2.tga` | (453, 949) |
| `MainMenu` | Highlight | `135.ru` | `96 → 4` | `apt_MainMenu_4.tga` | (3, 815) |

The modified executable associates **`ENUI:Wiki`** with caption regions in both states of each movie. All four reference TGAs match the compiled size and sampled content checks. Re-exporting the textures can affect label rendering, so test a text-only edit first. If you move the artwork, update the corresponding label placement in your port. For a host without the Ennorath atlas text renderer, draw the localized caption yourself in both states.

### 3. Use the EnnoMenu fallback

The Wikipedia BIG’s `EnnoMenu.apt` reuses **`MyHeroesButton`** and leaves `OptionsButton` separate. Only use this callback layout for that movie. To preserve your existing hero editor, add a separate button with the same command in your own movie.

```actionscript
// Property on the localized button instance
buttonName = "$ETWikipedia";

// Callback registered by this movie
function MyHeroesButton() {
    fscommand("AptMainMenu::Options", "ETWikipedia");
}
```

For a raw GetURL action, set the URL to `FSCommand:AptMainMenu::Options` and the target to `ETWikipedia`. The `fscommand` function adds the prefix itself. This variant obtains its caption from `APT:ETWikipedia`. Both variants reach the same native branch and use `WIKI:Title` inside the screen.

### 4. Route the command in native code

The modified Options handler consumes an exact `ETWikipedia` match. It ignores a repeated request while the overlay is visible. All other arguments continue through the existing Options code.

```mermaid
flowchart TD
    A["ENMenu6 release"] --> B["GameCode"]
    B --> C["AptMainMenu::Options"]
    D["EnnoMenu callback"] --> C
    C --> E{"ETWikipedia?"}
    E -->|No| F["Regular Options"]
    E -->|Yes| G{"Already visible?"}
    G -->|Yes| H["Keep current view"]
    G -->|No| I["Remember menu and open Controls"]
    I --> J["Native navigation"]
    J -->|Close from hub| K["Fade out and release input"]
    K --> L{"Same menu still idle?"}
    L -->|Yes| M["RevealAllButtons once"]
    L -->|No| N["Skip this update"]
```

Keep **one** `example::Wiki` instance for the lifetime of the menu. Call it after the dispatcher has removed `FSCommand:`. The following C++ pseudocode sketches the adapter. The clock, menu and rendering calls belong to your host.

```cpp
example::Wiki wiki;

void onMenuCommand(std::string_view command, std::string_view argument) {
    bool wasOpen = wiki.visible();
    if (wiki.command(command, argument)) {
        if (!wasOpen) rememberCurrentMenu();
        return;
    }
    originalMenuDispatch(command, argument);
}

void onFrame() {
    if (wiki.tick(monotonicMilliseconds())) queueMenuRestore();
    restorePendingMenuIfStillCurrentAndIdle();
    drawNormalMenu();
    bool drewWiki = wiki.visible();
    if (drewWiki) compositeWikiLayer(wiki.draw_list(), wiki.alpha());
    bool displayed = presentFrame();
    if (drewWiki && displayed) wiki.on_presented();
}
```

Draw the items into a single layer and blend that layer over the menu. Use the host’s existing frame presentation exactly once. If your renderer already calls Present, attach the two wiki steps immediately before and after it. Update the clock before processing input as well if your host handles input between frames. Handle a completed close from `tick` at either call site.

For the draw adapter, iterate the items in order. The sample passes each item’s logical rectangle as `box`. Its `key` changes meaning with the item type.

| Item kind | Host operation |
|---|---|
| `label` | Look up the key in the language service and draw the result in the box. |
| `button` | Draw a focus or hover state, then draw the translated label. Preserve the artwork underneath. |
| `texture` | Open the internal TGA path through the virtual filesystem. Cache and scale it to the box. |
| `mapped_image` | Ask the image manager for the named region and draw that region of its atlas. |

When porting from the baseline, implement these callbacks in the source or extension layer you control and build it for your host. The address map below documents the compiled Ennorath implementation.

## Reproduce the page transitions

**Test the full route.** Open the encyclopedia. It starts on Controls. Choose the third flag, Gondor, and then the second cover, Heroes. Gandalf is selected automatically. Click the text of Wizard Blast to read its description. Press Back once to see Gondor’s covers, then again to return to the main menu. Reopening starts on Controls.

The key to this behavior is keeping **the selected hub entry**, **the view**, **the row** and **the action** separate. The overlay has its own visibility and animation state. A faction change replaces the page data. A category change replaces the view. A power click changes only the detail panel.

| Player input | State change | What to redraw or reset |
|---|---|---|
| Open from the menu | Save the current menu owner and select `Control`, view `0` | Load key overrides, show the hub and start the opening fade. Ignore duplicate opens. |
| Click a different flag on the hub | Replace the page pointer and stay in view `0` | Invalidate cached page images and reset the selection. Clicking the same flag leaves it alone. |
| Click a standard cover `i` | Set `view = i + 1` | Use the new category’s list. Reset its scroll and select the first row if present. |
| Click a tab inside a category | Set `view` to that tab’s number | Reset the tree, press state, list scroll and selection. Info reads page text directly. |
| Click a row | Change `row` within the current list | Keep the sidebar scroll. Clear detail scroll, action selection and pending key capture. |
| Click an ability’s body | Set `selectedAction` to its stored ID | Recalculate the right panel. Clicking the same action again keeps it selected. |
| Click an editable key cell | Set `pendingKey` to the action ID | Show `WIKI:CaptureKey`. Check the signed mode is nonnegative and skip heading rows. |
| Back or Esc with a key pending | Cancel capture | Keep the current row and detail. Consume this event. |
| Back or Esc in a regular view | Set `view = 0` on the same faction | Restore the covers and restart the opening fade. An expanded power adds no extra Back step. |
| Back or Esc on the hub | Begin closing | Continue consuming input until the fade ends, then restore the main menu. |

Use `-1` for “no action” and “no pending key”. **Zero is Wizard Blast**, a valid action. In the regular view handler, number keys `1` through `5` select views and the up/down arrows scroll. Dispatch capture and special-page input first. In a port, reject unsupported views before indexing a category.

| Screen state | Standard cover index | Content |
|---|---|---|
| 0 | — | Hub flags and covers |
| 1 | 0 | Spellbook |
| 2 | 1 | Heroes |
| 3 | 2 | Units |
| 4 | 3 | Buildings |
| 5 | — | Info tab using the page’s `InfoTitle` and `InfoDescription` |

The regular **Apply** button (`WIKI:Accept`) takes a shorter route. It returns from a category to the hub or starts closing from the hub. Its handler does not perform the Back handler’s capture-first check. Accepted command overrides use a separate save path. Avoid making Apply the only way to save a binding.

### Handle pages with different controls

- **Controls.** The wide Key Bindings cover or Enter opens a dedicated subview. A separate flag tracks this subview while the regular view stays at zero. Route its mouse and keyboard events first. Esc cancels a pending capture, then a later Esc returns to the Controls hub. In this subview, Defaults clears the working overrides, Apply commits changes and returns to Controls, and Back returns without committing them.
- **Neutrals.** The two wide covers map directly to Units (`3`) and Buildings (`4`). A generic `i + 1` calculation would send the player to the wrong sections.
- **Buildings.** When the card has a secondary list, start on Recruitment. Otherwise use the primary list. Switching Recruitment and Upgrades keeps the building selected, clears the active action and resets the panel scroll.
- **Rhûn.** The supplied language pack marks the faction as coming soon. The hub accepts its flag and skips ordinary cover selection. The data still contains 11 cards.

### Follow a spellbook click

For the 11 factions with a tree, process the node hit test before the regular article list. Read the selected faction’s 12-byte slot map. Each byte gives the **card index** for that visible slot. For example, on Gondor the fourth node selects card `5`. Passing slot `3` directly would display a different spell.

| Logical Y | Node centers, left to right | Zero-based slots |
|---:|---|---|
| 191 | 230, 342, 453 | 0–2 |
| 290 | 175, 286, 397, 508 | 3–6 |
| 389 | 230, 342, 453 | 7–9 |
| 488 | 286, 397 | 10–11 |

The reference accepts a point within 32 pixels of a center, or within 11 pixels of the point 32 pixels below it. On a hit, clear the spell detail scroll, select the mapped row and consume the click. The regular page reset clears the spell scroll state again.

Two factions add separate ways to reach extra cards. Imladris uses circles of radius 27 at `(78, 450)` and `(78, 515)` for cards 12 and 13. Mordor uses three selectors for cards 7, 8 and 9 when a card from 6 through 9 is active. Their left edges are 682, 812 and 942, with top 479, width 126 and height 25.

### Recreate the fades and the return to APT

The native renderer blends the encyclopedia as a single layer. It uses a visibility flag plus three phases. Phase `0` is steady, `1` is opening and `2` is closing. Switching to a nonzero view ends a pending opening fade. Selecting individual rows and actions redraws the current view without starting another fade.

| Phase | Elapsed time `t` in milliseconds | Opacity on a 0–255 scale |
|---|---|---|
| Opening or returning to the hub | Clamp to 0–220 | `255 - floor(255 * (220 - t)² / 48400)` |
| Steady | Any | `255` |
| Closing | Clamp to 0–180 | `floor(exitAlpha * (180 - t) / 180)` |

1. **Wait for the first displayed frame.** While waiting, use `t = 15`, giving opacity 34. On the first successful presentation of the overlay, set `start = now - 15`. The next frame uses `now - start`. Returning to the hub also starts with the 15 ms offset. The native presentation path can finish the opening phase early when its composite result is `1`.
2. **Close from the current opacity.** Sample `exitAlpha` before changing phase. For example, leaving at opening time 110 ms gives 192. After another 90 ms the closing opacity is 96. This prevents a flash if the player backs out quickly.
3. **Keep the underlying menu inactive during the fade.** The frame path and timer both check for completion. At 180 ms, clear visibility, stop the timer and release any captured input. Esc before the first displayed frame takes the immediate cleanup path.
4. **Restore the right movie once.** The main-menu update checks that the overlay is hidden, the remembered owner is still the active menu and its state is idle. It clears the pending owner, calls `RevealAllButtons` on the APT movie and sets the menu state to `7`. Clear stale ownership if the window is destroyed. Calling the reveal function on every frame can restart the menu animation.

The three movies define `RevealAllButtons`. The callback refers to the legacy navigation clips, including `SoloPlayNav`, `MultiPlayNav`, `OptionsNav`, `MyHeroes` and `QuitMainMenu`. In both `ENMenu6` movies these clips sit offstage at (−4100, −3600). Keep the visible `ENMenu6` placement in the root timeline. The callback itself does not create that button.

In `examples/wiki.hpp`, `tick(ms)` returns true once at the end of the fade. The host owns the actual APT callback. The demo models the normal timed path using a simulated clock. It omits the native presentation fallback, early-Esc shortcut and window lifecycle.

## Draw the screen and handle input

Ennorath draws on a **1152 × 648** logical canvas. The native code creates a top-down 32-bit Windows bitmap, draws text and graphics with GDI, and composites the result through the game’s Direct3D 9 rendering path. Its 33 ms window timer provides a fallback when frame presentation stalls. Once a frame has appeared, the timer checks for a gap of 33 ms during a fade and 150 ms in the steady state. Use elapsed milliseconds to drive opacity independently of the game’s frame rate.

1. **Open once.** Save menu focus, select the starting page and clear stale selection, hover and scroll state. On initialization failure, restore focus and keep the menu usable.
2. **Draw in layers.** Paint the background, flag row and covers. On an article page, draw the list, portrait, description and action panel. Resolve each label through the language service. Resolve direct TGA paths through the game filesystem and mapped-image names through the game’s image manager.
3. **Use one coordinate system.** The reference converts client coordinates with `x = mouseX * 1152 / clientWidth` and `y = mouseY * 648 / clientHeight`. Skip zero-sized clients. If your renderer letterboxes the canvas, first subtract the viewport origin and use the viewport dimensions.
4. **Consume input while open.** Route clicks to `wiki.click(x, y, width, height)` and Escape to `wiki.go_back()` in the sample. Prevent the same input from reaching buttons underneath. In a full port, cancel key capture or a drag before leaving the current view.
5. **Close cleanly.** Stop timers, release captured input, clear temporary state and restore menu focus. Release or recreate device-dependent resources when the display changes.

In the ordinary overlay handler, a left press arms a click unless it starts a scrollbar drag. A matching release runs the hit tests. For example, dragging the scrollbar across another row should finish the drag without opening the row. The Key Bindings subview handles its own release events. Clear the arm flag on a view change and when the overlay closes.

Use these hit areas on the **1152 × 648 overlay**. The APT button’s stage and the atlas source pixels each have their own coordinate system. Here `i` starts at zero and `s` is the one-based tab number.

| Control | Left | Top | Width | Height |
|---|---:|---:|---:|---:|
| Hub flag `i` | `173 + 58*i` | 70 | 53 | 80 |
| Standard category cover `i` | `20 + 280*i` | 223 | 252 | 318 |
| Neutral units | 181 | 223 | 378 | 318 |
| Neutral buildings | 593 | 223 | 378 | 318 |
| Key Bindings cover | 176 | 223 | 800 | 273 |
| Standard tab `s`, 1–5 | `139 + 154*s` | 86 | 145 | 33 |
| Neutral Units / Buildings tabs | 449 / 603 | 86 | 145 | 33 |
| Recruitment tab | 812 | 141 | 124 | 28 |
| Upgrades tab | 942 | 141 | 90 | 28 |
| Back | 35 | 605 | 149 | 36 |
| Defaults | 481 | 605 | 190 | 36 |
| Apply | 969 | 605 | 149 | 36 |

As a scaling test, a click at (520, 180) on a 1920 × 1080 client becomes (312, 108) on the overlay. It falls inside Gondor’s flag at index 2. A second click at (700, 540) becomes (420, 324), inside the Heroes cover. The demo uses these two clicks and simplifies the article layout.

## Build the catalogue

The reference stores cards and their relationships inside `game.dat`. Its BIG contains artwork and the menu movie. Adding a TGA or a text label alone cannot create a new list entry.

### Follow one card from the hub to an ability

For the first Gondor hero, the lookup follows these records.

| Step | Reference value | What to use |
|---|---|---|
| Hub | `Men` | The flag lives in `gondor/hub_flag.tga` |
| Category | `heroes` | Category index 1, screen state 2 |
| First card | `WIKI:Ennorath.Men.1.1.Name` | Resolve the display name from the language table |
| Article | `WIKI:Ennorath.Men.1.1.Description` | Resolve the body separately |
| List icon | Image 27 | `HIGandalfgood` |
| Portrait | Image 28 | `HPGandalf` |
| Action list | `[0, 1, 2, 3, 4, 5]` | Six references into the shared action table |
| Action 0 | `Command_SpecialAbilityWizardBlast` | Command label `CONTROLBAR:WizardBlast` |
| Action text | `WIKI:Ennorath.Action.0.Name` | Body key `WIKI:Ennorath.Action.0.Description` |
| Action icon | Image 14 | `HSGandalfWizardBlast` |

The stored fallback letter for action 0 is `W`. The effective binding may differ. Action 5 uses `WIKI:Ennorath.Catalog.GandalfShield.Description` for its body. Even actions with consecutive IDs can use different key formats.

### Add a card in your own implementation

1. **Create the action first.** Find the command in your mod’s command definitions. Record its internal identifier, text label and mapped-image name. Create the encyclopedia name, description and optional requirements labels.
2. **Register the images.** Resolve the list icon, portrait and action icon independently. A mapped-image name such as `HPGandalf` refers to an image defined elsewhere in the mod. It does not imply a file called `HPGandalf.tga` in the wiki BIG.
3. **Create the card.** Give it stable name and description keys, an optional group key, both image references and an ordered list of action IDs. For buildings, split upgrades and recruitment into separate lists.
4. **Append the card to the intended faction and category.** Derive counts from the lists. Reset the selected item and scroll offsets when switching lists. Check every ID before indexing an array.
5. **Connect the data to the renderer.** Replace the fixed keys in `examples/wiki.hpp` with values from the selected record. Iterate the list for the sidebar and the selected card’s actions for the detail panel. Only draw optional fields when present.
6. **Build the data into your host or implement a file loader.** The inspector exports JSON for editing and comparison. The reference executable has no observed loader for that JSON. Changing the export will affect a new port only after you connect it to your code.

For a new project, use stable identifiers in your authoring files and resolve them to indices at build time. For example, you could represent a **new** hero like this. This schema is an authoring suggestion, separate from the inspector’s output.

```json
{
  "faction": "Men",
  "category": "heroes",
  "id": "watch_captain",
  "name": "WIKI:MyMod.WatchCaptain.Name",
  "description": "WIKI:MyMod.WatchCaptain.Description",
  "icon": "HIWatchCaptain",
  "portrait": "HPWatchCaptain",
  "actions": ["Command_RallyWatch"]
}
```

Define those custom identifiers in your mod before using them. To reuse an existing action, reference its stable ID instead of duplicating its description and binding.

### Preserve special records

Spell details can have separate `Body`, `Cooldown` and `Usage` keys. Preserve the extra cards in Imladris and Mordor when exporting the [spell trees](#follow-a-spellbook-click). In three `Wild` building lists, `0xFFFC`, `0xFFFD` and `0xFFFE` represent headings for Azog, the Goblin King and Gorkil. Handle them before indexing the action table.

### Match the reference hub

The horizontal order below comes from the same pointer table used by the hub renderer and click handler. Internal IDs and folder names can differ.

| Hub ID | Art folder | Spellbook | Heroes | Units | Buildings |
|---|---|---:|---:|---:|---:|
| `Control` | `controls` | 0 | 0 | 0 | 0 |
| `Neutrals` | `neutrals` | 0 | 0 | 7 | 9 |
| `Men` | `gondor` | 12 | 20 | 30 | 20 |
| `Arnor` | `arnor` | 12 | 13 | 30 | 22 |
| `Rohan` | `rohan` | 12 | 20 | 29 | 19 |
| `Elves` | `lothlorien` | 12 | 17 | 22 | 14 |
| `Imladris` | `imladris` | 14 | 18 | 30 | 19 |
| `Dwarves` | `dwarves` | 12 | 21 | 33 | 24 |
| `Isengard` | `isengard` | 12 | 10 | 38 | 34 |
| `Mordor` | `mordor` | 15 | 12 | 35 | 19 |
| `Wild` | `misty_mountains` | 12 | 10 | 44 | 21 |
| `Angmar` | `angmar` | 12 | 10 | 32 | 22 |
| `Evilmen` | `harad` | 12 | 8 | 34 | 22 |
| `Rhun` | `rhun` | 1 | 2 | 6 | 2 |
| **916 stored cards** | **14 hub entries** | **138** | **161** | **370** | **247** |

## Localize the menu and articles

The modified build’s language initialization requests `data\lotr.str`. The STR loader can also try `lotr.str` at the root. The wiki text helper looks up labels through the game’s text service. A failed lookup can display `MISSING`.

The binary still contains a reference to `data\EnnorathWiki.csf`. The normal lookup site at `0x006E7AB4` is unchanged from the baseline, and there is no direct call or jump into the extra fallback stub at `0x010B61BA` in this build. Use the active language table for the first test. The supplied Wikipedia BIG contains neither STR nor CSF files. The related `Ennorath_Images_Merged.zip` pack contains `lang/englishpatch201.big` and `lang/russianpatch201.big`. Each holds a UTF-8 table with a BOM. For this comparison, only the interface assets and language tables from that pack were used. The executable reference remains `Original.zip`.

The three strings serve separate purposes. In the English table, `ENUI:Wiki` reads “Encyclopedia”, `APT:ETWikipedia` reads “WIKIPEDIA” and `WIKI:Title` reads “W I K I P E D I A”. For a quick test, temporarily add a different suffix to each caption. Check the normal and highlighted button and the title after opening. Restore the final translations before release.

Merge the following entries into a copy of the active language file. Preserve the existing encoding and replace duplicate definitions. The included `examples/wiki.en.str` is an English sample for the demo. Using this fragment as the entire game language pack would remove unrelated text.

```text
ENUI:Wiki
"Encyclopedia"
END

APT:ETWikipedia
"Encyclopedia"
END

WIKI:Title
"Encyclopedia of Ennorath"
END

WIKI:Ennorath.Men.1.1.Name
"Gandalf the Grey"
END

WIKI:Ennorath.Men.1.1.Description
"Select a power to read how Gandalf can support your army."
END

WIKI:Ennorath.Action.0.Name
"Wizard Blast"
END

WIKI:Ennorath.Action.0.Description
"Gandalf unleashes a wave of force in front of him."
END
```

For other languages, keep every identifier unchanged and translate only the quoted values. Some entries refer directly to `CONTROLBAR:` and `OBJECT:` labels. Check for reuse elsewhere before changing one. A group key such as `WIKI:Ennorath.Men.Group.2.466f727472657373` contains the hex spelling of “Fortress”. Keep that suffix in the label and translate the visible value.

## Package the menu and artwork

Keep the active menu set, shared artwork and language table available at the same time. If you edit `EnFront`, preserve `MenuExport` in `apt/menuexport.big` and mount the matching interface textures. For `MainMenu`, keep the six `apt_MainMenu` atlases in `apt/mainmenu.big`. The wiki artwork is still needed with either movie. The ZIP files here are transport containers. Mount the BIGs through the existing mod setup.

The reference artwork file is `_________ennorath_wikipedia.big`. It uses the BIGF format and contains **137 entries**. Paths below use forward slashes for readability. The original index mixes slash styles.

| Internal path or group | Files | Purpose |
|---|---:|---|
| `EnnoMenu.apt`, `EnnoMenu.const`, `EnnoMenu.dat` | 3 | Movie, constants and texture mappings |
| `EnnoMenu_geometry/*.ru` | 18 | Menu geometry |
| `art/Textures/apt_EnnoMenu_1.tga` | 1 | 1024 × 512 menu atlas |
| `art/textures/wikipedia/` | 96 | Hub art, flags, covers, decorations and spell trees |
| `art/textures/wikipedia/spellbook/` | 19 | Individual spell image overrides, counted separately |

For an artwork-only change, try `art/textures/wikipedia/gondor/hub_flag.tga` first. The original is 160 × 250 pixels, uncompressed 24-bit true-color TGA with a top-left origin. Preserve those properties for the first replacement. Check the header of each source image before replacing it. The original also uses 32-bit images with alpha, including `hub_emblem.tga`.

1. Extract the BIG to a temporary directory with a BIG editor such as FinalBIG. Keep the unmodified copy outside the game’s loaded directories.
2. Replace the intended image or menu set. Preserve the original atlas mappings and geometry IDs unless your build tool regenerates them together.
3. Repack from **inside** the staging directory. `EnnoMenu.apt` must appear at the archive root. An extra `Wikipedia/` or `staging/` prefix changes the virtual paths.
4. Open the finished archive again. Confirm the paths and compare it with the original. The inspector can check the menu strings and wiki TGA headers in a repack with `python tools/wiki_inspect.py local/Original.zip --big local/repacked.big`.
5. Load the BIG through your mod’s existing archive setup. Keep the language pack active separately. Remove competing test copies, restart the game and check the new flag.

The packaged artwork covers 96 entries in the direct texture table and 19 spell overrides. The **2,316 mapped-image records** in the executable depend on the wider game and mod resources. If the flags work but a hero portrait is blank, check the mapped-image definition and its source atlas.

## Keep keybindings separate from article text

Ennorath reads and saves per-user command overrides under `HKEY_CURRENT_USER\Software\Ennorath\RotWK\EnnorathWiki`. The read and write helpers use command identifiers as value names. The normal per-command path handles letter overrides and stores a DWORD. The reference has separate conflict messages for a key used on the current card and one used by another game command.

For a new port, make the first version read-only. Add binding changes once navigation works. Keep defaults and overrides separate, validate conflicts, apply accepted changes to the game’s command lookup and reopen the wiki to verify persistence. A translated label must never become the saved command ID. Use your own mod’s settings namespace.

## Inspect the reference files

The companion `tools/wiki_inspect.py` uses Python 3.10+ and the standard library. It reads files as data and never launches or patches the game. It accepts both ZIP containers and extracted files. It checks the SHA-256 of each executable before using build-specific addresses.

Place local copies of the reference archives in a directory called `local`. Keep `Original.zip` and `NewGameDat.zip` under those names. For the commands below, name the local copy of `_________ennorath_wikipedia.zip` simply `wiki.zip`. This convenience name applies only to the ZIP used for inspection.

Run these commands from the repository root. Substitute `py -3` or `python3` for `python` if needed.

```sh
python tools/wiki_inspect.py local/Original.zip --base local/NewGameDat.zip --big local/wiki.zip --out out
python tools/wiki_inspect.py local/Original.zip --card Men heroes 0
python tools/wiki_inspect.py local/Original.zip --card Wild buildings 3
```

The first command should report these counts.

```text
14 hub entries, 916 cards, 2177 actions, 2316 image records
138 spellbook, 161 heroes, 370 units, 247 buildings
137 BIG entries, 115 wiki textures (19 overrides), reference BIG and APT operands
```

- `out/catalog.json` contains hub pages in display order, their cards, the shared actions, special headings, mapped images and direct texture paths. Start at `pages.Men.categories.heroes[0]`. Follow `primary[0]` to `actions[0]`, then follow that action’s `image` to `images[14]`.
- `out/keys.txt` lists candidate localization labels from the records and UI. Some labels are shared with regular game content. The tool preserves non-ASCII bytes in binary identifiers as literal `\xNN` escapes.
- `--out` creates a new directory and refuses to overwrite a previous export. Without `--out`, the tool only prints its results.

To check a language file, extract its complete `lotr.str` into `local` and run the label scan.

```sh
python tools/wiki_inspect.py local/Original.zip --strings local/lotr.str --out out/language
```

`absent.txt` and `repeated.txt` compare candidate labels against lines in that one file. The scan accepts UTF-8 and BOM-marked UTF-16. It does not evaluate archive precedence, parse the full STR grammar or determine whether the user can reach every entry. Treat the results as a translation checklist.

### Check the active menu

Place a local copy of `apt(1).zip` at `local/apt.zip`. The optional interface images pack can stay zipped. For an extracted interface BIG, pass its path to `--images` instead. The tool reads the directory of that BIG and ignores the other files in the merged ZIP.

```sh
python tools/wiki_inspect.py local/Original.zip --apt local/apt.zip --big local/wiki.zip
python tools/wiki_inspect.py local/Original.zip --apt local/apt.zip --big local/wiki.zip --images local/Ennorath_Images_Merged.zip
```

The first command should give **85/92 → EnnoMenu.apt**. The second should give **92/92 → EnFront.apt**. Omitting both `--big` and `--images` demonstrates the **MainMenu.apt** fallback for these inputs. The prediction checks paths in the two menu BIGs and the optional archives you pass. It cannot see other mounted files, validate image pixels or determine the load order on your machine.

The trace follows the first-frame placements, button layers, event records and string operands. In the supplied APT set, both release handlers report `_root.GameCode("Options", "ETWikipedia")`. The highlight takes atlas 7 for EnFront and atlas 4 for MainMenu. If a rebuilt movie changes the character IDs or bytecode layout, the reference checks may reject it even if the new menu works. Follow the instance names and handler semantics when adapting the tool.

## Binary map

<details>
<summary>Reference fingerprints and addresses for developers</summary>

These fingerprints cover the **extracted files**. The baseline is the comparison build supplied as `NewGameDat.zip`. Its separate `___________________Test60FPS.big` contains `data\ini\gamedata.ini` and is outside the Wikipedia workflow.

| Extracted file | Bytes | SHA-256 |
|---|---:|---|
| Baseline `game.dat` | 11,347,968 | `b70c58fd522efc81c3e25fed406f8b6d1c7a4158688e6fa501115b4236d81ed0` |
| Modified `game.dat` | 56,923,136 | `e59b6f9d4f111d48f0613efb09630ee83ff1a9ac142163c4d793afa03102b984` |
| Wikipedia BIG | 75,123,757 | `ca436be44bc94a3590186e90c6cdc72d00f6ac9ccda4dfa074fa2a6ac06750aa` |

### Verify the click action

These are **file offsets within the extracted movie**, before any converter round trip. The offsets point to records or action streams, except where a string operand is specified. The two APTs share character IDs but store them at different offsets.

| Record | `EnFront.apt` | `MainMenu.apt` |
|---|---|---|
| Root placement of `ENMenu6` | `0x4788` | `0x48C8` |
| Button 137 | `0x13EC` | `0x13E8` |
| Event table | `0x120F0` | `0x120D8` |
| Show / hide highlight | `0x16728` / `0x1673C` | `0x164AC` / `0x164C0` |
| Release handler | `0x16750` | `0x164D4` |
| Operand → `ETWikipedia` string | `0x1677C → 0x18A38` | `0x16500 → 0x183EC` |
| `Options` string | `0x18A44` | `0x183F8` |
| Sprite 139 initialization | `0x167A0` | `0x16524` |
| `RevealAllButtons` function body | `0x152D8` | `0x15278` |

To follow the pointers by hand, read the root movie offset at `.const + 0x14`. In the APT, the character table pointer is at `root + 0x18`. Read character `n` at `table + 4*n`. Button 137 has an action count at `+0x34` and a table pointer at `+0x38`. Each action consists of a 32-bit mask followed by a 32-bit stream offset.

In the extracted `EnnoMenu.apt`, read each operand as a little-endian 32-bit file offset. Follow it to a zero-terminated string in the same file. A rebuild can move these offsets.

| Operand offset | String offset | Contents |
|---|---|---|
| `0x11EDC` | `0x1351C` | `MyHeroesButton` |
| `0x11EF8` | `0x1352C` | `FSCommand:AptMainMenu::Options` |
| `0x11EFC` | `0x1354C` | `ETWikipedia` |
| `0x140C4` | `0x142F4` | `$ETWikipedia` |

### Trace the executable

The following values are preferred **virtual addresses** in the modified PE32 image. Its preferred image base is `0x00400000`. For a file-backed address, use `section.rawOffset + (VA - imageBase - section.RVA)` to find the file offset. The added sections have their own raw offsets.

| Address | What to inspect |
|---|---|
| `0x00BFD52C` | Menu string changed from `MainMenu.apt` to `EnnoMenu.apt` |
| `0x004AB47A` | Registers the movie loader wrapper at `0x00BCFB00`. The wrapper returns to the original loader at `0x004AB370` |
| `0x0091CD00` | Registers `AptMainMenu::Options` with callback `0x0091AF18` |
| `0x0091AF18` | Modified callback routes to `0x01074A6A` in `.gondor` |
| `0x01074A6A` | Compares the incoming argument with `ETWikipedia`. Other requests resume the normal handler at `0x0091AF1E` after its original setup |
| `0x014446A0` | Guards against opening twice and calls initialization at `0x0107446E` |
| `0x0141D9AC` | Selects Controls and resets the page state |
| `0x01074BA0` | Bitmap header with width 1152, height −648 and 32 bits per pixel |
| `0x010709EE` | Converts client mouse positions to logical coordinates |
| `0x0052264B` and `0x00522653` | Frame presentation path into the wiki’s before/after rendering code |
| `0x010739E1` | Window-message entry, routed through `.wikifx` |
| `0x010710AB` | Resolves text through the game’s text service |
| `0x0265913E` | Language initialization path for `data\lotr.str` |
| `0x0107003C` and `0x0107007F` | Per-command override read and write helpers |
| `0x026C5D00` | Two zero-terminated byte lists of required `EnFront` geometry and atlas IDs |
| `0x038285A8` and `0x03828600` | `ENUI:Wiki` label ID 235 and start of the 28-byte placement records. Entries 44, 337, 450 and 460 cover the two button states in each movie |
| `0x0141D85A` and `0x0132A343` | Flag hit testing and page change |
| `0x01072047` → `0x01361F88` | Change view, reset spell state, clear list scroll and select the first row |
| `0x01071FED` and `0x0107417E` | Select a card and select its action, respectively |
| `0x0132A71E` and `0x0132B4EE` | Route Controls keyboard input and handle the Key Bindings subview |
| `0x0132B341` and `0x0132B1EA` | Key Bindings mouse handler and Apply commit path |
| `0x0141DE63` and `0x0136264D` | Imladris extra nodes and general spellbook click handler |
| `0x01072085`, `0x0107209C` and `0x01361440` | Back, return to hub and Apply |
| `0x01071625` and `0x010716B5` | Calculate opacity and start closing |
| `0x010727C5` and `0x01073962` | Before and after frame presentation |
| `0x01073A52` and `0x0107154C` | Timer update and overlay cleanup |
| `0x014446CA` → `0x0091B061` | Check saved owner and call `RevealAllButtons` on the menu movie |

The visibility flag is at `0x010AC9E0`. Read phase at `0x010B14B8`, start time at `0x010B14A4`, sampled exit opacity at `0x010B14A0` and the first-presentation flag at `0x010B14B4`. The selected action and pending key target are separate signed values at `0x010AC9D4` and `0x010AC9D0`. The Controls subview flag is at `0x0132C040`.

Several generations of tables coexist in `.wikidat`, `.wikiidx`, `.wikirng` and `.wikisor`. The last section also contains unrelated changes. Follow the pointers used by the renderer. Searching for the first occurrence of a name can find an older record.

### Decode the active records

All offsets in the next table are relative to the beginning of each record. Pointers are little-endian 32-bit virtual addresses. String pointers can be null. Field names are descriptive names inferred from the data and code.

| Table | Base VA | Layout in this build |
|---|---|---|
| Hub | `0x0140B548` | 14 page pointers. Flag texture IDs are 14 bytes at `0x0140B580` |
| Page | Follow a hub pointer | `0x48` bytes. Name and two info keys at `+0x00/04/08`. Four card array pointers at `+0x10`, their four counts at `+0x24` and five art slots at `+0x34` |
| Card | Follow a category pointer | `0x64` bytes. Name, description and group at `+0x00/04/08`. Icon and portrait indices at `+0x0C/10`. Optional spell TGA pointer at `+0x14`. Total, primary and secondary row counts at `+0x18/1C/20`. Up to 32 unsigned 16-bit row IDs at `+0x24` |
| Action | `0x01547D84` | 2,177 records of `0x20` bytes. Command, command label, name, description and requirements pointers at `+0x00/04/08/0C/10`. Image index, fallback letter and signed mode at `+0x14/18/1C` |
| Mapped image | `0x0155A72C` | 2,316 records of `0x10` bytes. The image name pointer is at `+0x08` |
| Direct TGA | `0x01113D0C` | 96 path pointers. The 19 additional overrides come from spell cards |
| Spell tree | `0x01361C10` | 11 records of `0x10` bytes. A page pointer followed by 12 one-byte card indices |
| Spell text | `0x01362830` | 11 pointers to arrays of body, cooldown and usage key triples |
| Wild headings | `0x013E51E0` | Three label pointers indexed by `rowID - 0xFFFC` for the three observed special IDs |

Category arrays use indices 0 through 3 for Spellbook, Heroes, Units and Buildings. The screen state uses 0 for the hub, 1 through 4 for those categories and 5 for Info. The current page pointer, screen state and selected row live at `0x010AC9D8`, `0x010B14E4` and `0x010B14E0` respectively.

To verify the Gandalf example manually, read hub pointer 2 at `0x0140B550`. It points to `0x01306014`. Its Heroes pointer at `+0x14` leads to `0x014BB78C`. The first card’s name pointer resolves to `WIKI:Ennorath.Men.1.1.Name`. Its first action ID is zero, a valid index. Always use the stored count to read the list.

</details>

## Test in the game

The archive checks and C++ example run offline. The converter commands, Windows build and in-game behavior still need testing on your installation. Use a Windows installation with the matching mod to verify the actual UI.

- [ ] Verify which movie loads. Move the pointer across the wiki button and away again. Check both captions, release over the button, then try pressing and dragging off before release.
- [ ] Open regular Settings and Advanced Settings. Confirm both still work.
- [ ] Open Wikipedia twice in succession. Confirm a single menu receives input.
- [ ] On Controls, press Enter to open Key Bindings. Use Esc to return to the hub. Verify that cancelling a pending capture uses a separate Esc.
- [ ] Select Gondor, inspect Gandalf and open Wizard Blast. Confirm the list icon, portrait and power icon appear in their own places.
- [ ] Click the power twice. The detail should remain visible. Press Back once to see Gondor’s covers. Press Back again during the fade. Check that the menu becomes interactive only once.
- [ ] Switch to Buildings and test both upgrades and recruitment. Open Neutrals and confirm only two covers appear.
- [ ] Check the spell trees for Imladris and Mordor. Check group headings in the Wild buildings list.
- [ ] Try a second resolution and switch between fullscreen and windowed mode. Verify the pointer hits the visible flags, covers and Back button.
- [ ] Close with Back and Escape, reopen, then return to the main menu. Check for input reaching controls behind the wiki.
- [ ] If key editing is enabled, test a conflict, cancel a capture, save a change, restart and restore defaults.

| Symptom | First check |
|---|---|
| An edit to `EnnoMenu` has no effect | Check the 92 `EnFront` paths. If complete, edit `ENMenu6` in `EnFront.apt`. |
| No wiki button | Check the active movie’s root placement, sprite layers and loaded BIG. A stock `MainMenu` can differ from this custom one. |
| Highlight is missing or shows another label | Check `hi`, the hover handlers and `135.ru`. Match `198 → 7` for EnFront or `96 → 4` for MainMenu. |
| The main menu stays hidden or restarts its animation | Check the close timer, saved menu owner, idle state and one-time `RevealAllButtons` call. |
| Clicking opens Settings | Inspect the command and argument as a pair. Check the executable fingerprint and the exact casing of `ETWikipedia`. |
| Button caption works but the page says `MISSING` | Check `WIKI:Title` and the card keys in the active language table. Check `ENUI:Wiki` or `APT:ETWikipedia` separately for the active button. |
| Purple or blank cover | Look for an extra directory prefix, a missing TGA or an unexpected image header. |
| Cover works but the portrait is missing | Trace the card’s portrait ID through the image table and check the external mapped-image resources. |
| A new translation never appears in the list | Confirm that a card in the selected category actually references that key. |
| Clicks land beside the controls | Compare the rendering viewport and the inverse input transform. |

To roll back a test, restore the matching executable, menu archives and language pack together. Keep local extracts and generated catalogues outside the files you publish.
