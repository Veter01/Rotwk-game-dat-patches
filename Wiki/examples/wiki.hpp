#pragma once
// A small, read-only host example. Call tick() with a monotonic millisecond clock.
#include <cstdint>
#include <string_view>
#include <vector>

namespace example {
using Text = std::string_view;
using Time = std::uint32_t;

struct Rect {
    int x, y, w, h;
    bool contains(int px, int py) const {
        return px >= x && px < x + w && py >= y && py < y + h;
    }
};
enum class Kind { label, button, texture, mapped_image };
struct Item {
    Kind kind;
    Rect box;
    Text key;
};

class Wiki {
    enum class Page { closed, hub, controls, heroes };
    enum class Phase { steady, opening, closing };
    Page page = Page::closed;
    Phase phase = Phase::steady;
    bool gondor = false, presented = false, capture = false;
    int action = -1;
    Time now = 0, start = 0;
    unsigned exit_alpha = 0;
    static constexpr Rect control_flag{173, 70, 53, 80};
    static constexpr Rect men_flag{289, 70, 53, 80};
    static constexpr Rect bindings{176, 223, 800, 273};
    static constexpr Rect heroes{300, 223, 252, 318};
    static constexpr Rect blast{796, 150, 236, 60};
    static constexpr Rect key_cell{1040, 150, 62, 60};
    static constexpr Rect back{35, 605, 149, 36};

    void enter(Page next) {
        page = next;
        action = -1;
        capture = false;
        phase = next == Page::hub ? Phase::opening : Phase::steady;
        start = now - 15;
    }

public:
    bool visible() const { return page != Page::closed; }
    bool capturing() const { return capture; }

    // True exactly once when the exit fade finishes. Restore the live menu at that point.
    bool tick(Time ms) {
        now = ms;
        if (phase == Phase::closing && now - start >= 180) {
            enter(Page::closed);
            return true;
        }
        if (phase == Phase::opening && presented && now - start >= 220)
            phase = Phase::steady;
        return false;
    }

    unsigned alpha() const {
        if (!visible()) return 0;
        Time t = now - start; // Unsigned elapsed time works across a clock wrap.
        if (phase == Phase::opening) {
            if (!presented) t = 15;
            if (t >= 220) return 255;
            return 255 - 255 * (220 - t) * (220 - t) / (220 * 220);
        }
        if (phase == Phase::closing) return t >= 180 ? 0 : exit_alpha * (180 - t) / 180;
        return 255;
    }

    // Call only after a frame containing the overlay was successfully displayed.
    void on_presented() {
        if (!visible() || presented || phase == Phase::closing) return;
        presented = true;
        start = now - 15;
    }

    // Return true to consume the command. Forward all others to the existing menu.
    bool command(Text name, Text argument) {
        if (name != "AptMainMenu::Options" || argument != "ETWikipedia") return false;
        if (!visible()) {
            gondor = presented = false;
            enter(Page::hub);
        }
        return true;
    }

    bool go_back() {
        if (!visible()) return false;
        if (phase == Phase::closing) return true;
        if (capture) capture = false;
        else if (page != Page::hub) enter(Page::hub);
        else {
            exit_alpha = alpha();
            start = now;
            phase = Phase::closing;
        }
        return true;
    }

    bool click(int mouse_x, int mouse_y, int client_w, int client_h) {
        if (!visible()) return false;
        if (phase == Phase::closing || client_w <= 0 || client_h <= 0 ||
            mouse_x < 0 || mouse_y < 0 || mouse_x >= client_w || mouse_y >= client_h)
            return true;
        const int x = int(std::int64_t(mouse_x) * 1152 / client_w);
        const int y = int(std::int64_t(mouse_y) * 648 / client_h);
        if (back.contains(x, y)) return go_back();
        if (page == Page::hub) {
            if (control_flag.contains(x, y)) gondor = false;
            else if (men_flag.contains(x, y)) gondor = true;
            else if (gondor && heroes.contains(x, y)) enter(Page::heroes);
            else if (!gondor && bindings.contains(x, y)) enter(Page::controls);
        } else if (page == Page::heroes) {
            if (key_cell.contains(x, y)) capture = true; // Demonstrate cancellation only.
            else if (blast.contains(x, y) && !capture) action = 0;
        }
        return true; // Keep clicks outside controls from reaching the game.
    }

    std::vector<Item> draw_list() const {
        if (!visible()) return {};
        std::vector<Item> list;
        if (gondor)
            list.push_back({Kind::texture, {0, 0, 1152, 648}, page == Page::hub ?
                "art/textures/wikipedia/gondor/hub_header.tga" :
                "art/textures/wikipedia/gondor/hub_footer.tga"});
        list.push_back({Kind::label, {280, 20, 592, 42}, "WIKI:Title"});
        list.push_back({Kind::button, back, "WIKI:Back"});
        if (page == Page::hub) {
            list.push_back({Kind::texture, control_flag, "art/textures/wikipedia/controls/hub_flag.tga"});
            list.push_back({Kind::texture, men_flag, "art/textures/wikipedia/gondor/hub_flag.tga"});
            list.push_back({Kind::label, {280, 160, 592, 48},
                            gondor ? "WIKI:Ennorath.Men.Name" : "WIKI:Ennorath.Control.Name"});
            if (gondor) {
                list.push_back({Kind::texture, heroes, "art/textures/wikipedia/gondor/cover_heroes.tga"});
                list.push_back({Kind::button, heroes, "WIKI:Heroes"});
            } else {
                list.push_back({Kind::texture, bindings, "art/textures/wikipedia/controls/cover_keybindings.tga"});
                list.push_back({Kind::button, bindings, "WIKI:Ennorath.Control.Card"});
            }
        } else if (page == Page::controls) {
            list.push_back({Kind::label, {280, 160, 592, 48}, "WIKI:Ennorath.Control.Card"});
        } else {
            list.push_back({Kind::mapped_image, {40, 152, 64, 64}, "HIGandalfgood"});
            list.push_back({Kind::label, {114, 152, 244, 64}, "WIKI:Ennorath.Men.1.1.Name"});
            list.push_back({Kind::mapped_image, {396, 150, 288, 220}, "HPGandalf"});
            list.push_back({Kind::label, {360, 390, 360, 146}, "WIKI:Ennorath.Men.1.1.Description"});
            list.push_back({Kind::mapped_image, {731, 150, 60, 60}, "HSGandalfWizardBlast"});
            list.push_back({Kind::button, blast, "WIKI:Ennorath.Action.0.Name"});
            list.push_back({Kind::button, key_cell, "DEMO:WizardKey"});
            if (action == 0)
                list.push_back({Kind::label, {735, 235, 366, 246}, "WIKI:Ennorath.Action.0.Description"});
            if (capture)
                list.push_back({Kind::label, {735, 490, 366, 90}, "WIKI:CaptureKey"});
        }
        return list;
    }
};
} // namespace example
