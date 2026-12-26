// Build from the repository root. This console test has no dependency on game files.
#include "wiki.hpp"
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>

using example::Kind;
using example::Text;

// Reads just the three-line entries used in wiki.en.str.
std::map<std::string, std::string> load_example(const char* path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("Run from the repository root or pass the example STR path");
    std::map<std::string, std::string> entries;
    std::string line, key, value;
    while (std::getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        if (key.empty()) key = line;
        else if (value.empty() && line.size() >= 2 && line.front() == '"' && line.back() == '"')
            value = line.substr(1, line.size() - 2);
        else if (line == "END" && !value.empty() && entries.emplace(key, value).second) {
            key.clear();
            value.clear();
        } else throw std::runtime_error("Unexpected sample format near " + line);
    }
    if (!key.empty()) throw std::runtime_error("Unfinished sample entry");
    return entries;
}

void expect(bool pass) {
    if (!pass) throw std::runtime_error("Menu state test failed");
}

int main(int argc, char** argv) try {
    const auto strings = load_example(argc > 1 ? argv[1] : "examples/wiki.en.str");
    example::Wiki wiki;
    auto frame = [&](Text required) {
        bool seen = false;
        for (auto item : wiki.draw_list()) {
            if (item.kind == Kind::label || item.kind == Kind::button) {
                std::cout << strings.at(std::string(item.key)) << " | ";
                seen = seen || item.key == required;
            }
        }
        expect(seen);
        std::cout << "OK\n";
    };
    constexpr Text options = "AptMainMenu::Options";
    expect(!wiki.command(options, "Settings") && !wiki.visible());
    expect(!wiki.command(options, "etwikipedia"));
    expect(!wiki.command("Other", "ETWikipedia"));
    expect(wiki.command(options, "ETWikipedia"));
    frame("WIKI:Ennorath.Control.Name");
    expect(!wiki.tick(1000) && wiki.alpha() == 34); // Still waiting for the first frame.
    wiki.on_presented();
    expect(!wiki.tick(1095) && wiki.alpha() == 192);
    expect(!wiki.tick(1205) && wiki.alpha() == 255);
    auto click = [&](int x, int y) { return wiki.click(x, y, 1152, 648); };
    expect(click(400, 300) && wiki.go_back()); // Key Bindings -> Controls.
    frame("WIKI:Ennorath.Control.Name");
    expect(wiki.click(520, 180, 1920, 1080)); // Logical (312, 108), the Gondor flag.
    frame("WIKI:Heroes");
    expect(wiki.click(700, 540, 1920, 1080) && wiki.alpha() == 255);
    expect(wiki.command(options, "ETWikipedia")); // A second open preserves the current page.
    frame("WIKI:Ennorath.Men.1.1.Name");
    expect(click(900, 180) && click(900, 180)); // Repeated clicks keep action 0 selected.
    frame("WIKI:Ennorath.Action.0.Description");
    expect(click(1050, 180) && wiki.capturing());
    frame("WIKI:CaptureKey");
    expect(wiki.go_back() && !wiki.capturing());
    frame("WIKI:Ennorath.Action.0.Description");
    expect(click(65, 617) && wiki.alpha() == 34);
    frame("WIKI:Heroes"); // Back skips the action detail and preserves Gondor.
    expect(!wiki.tick(1300) && wiki.alpha() == 192);
    expect(wiki.go_back() && wiki.visible() && wiki.alpha() == 192);
    expect(!wiki.tick(1390) && wiki.alpha() == 96);
    expect(click(420, 324) && wiki.go_back() && wiki.command(options, "ETWikipedia"));
    frame("WIKI:Heroes"); // No input leaks and the close clock keeps running.
    expect(!wiki.tick(1479) && wiki.visible());
    expect(wiki.tick(1480) && !wiki.visible() && wiki.alpha() == 0);
    expect(!wiki.tick(1481) && wiki.draw_list().empty() && !wiki.go_back());
    expect(!click(420, 324));
    expect(wiki.command(options, "ETWikipedia"));
    frame("WIKI:Ennorath.Control.Name");
    std::cout << "Routing, scaling, text, navigation, fades and reopening passed.\n";
    return 0;
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
