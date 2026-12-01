typedef unsigned int U32;
typedef unsigned short Wide;
typedef void *String;

#define PTR(type, address) (*(type *)(address))
#define THISCALL __attribute__((thiscall))
#define OPTION_OWNER PTR(void *, 0xf27674)
#define OPTION_PAGE PTR(int, 0xf2767c)

enum { INTERFACE_PAGE = 7, DEFAULT_COLOR = 0xffffffffu };

typedef void (THISCALL *StringCtor)(String *, const void *);
typedef void (THISCALL *StringDtor)(String *);
typedef void (THISCALL *StringAssign)(String *, const String *);
typedef void (THISCALL *SetWindowFlag)(void *, int);
typedef char *(THISCALL *MapFind)(void *, const String *);
typedef const String *(THISCALL *Fetch)(void *, const char *, unsigned char *);

extern void write_color_preference(void *map, const char *name, const char *value);
extern void select_native_page(int page);
extern void initialize_native_options(void *owner);
extern void native_save_display(void *owner, void *map);
extern void native_cancel_display(void *owner);
extern void native_reset_display(void);
extern void native_clear_gadgets(void);
extern void native_sync_page(void);
extern int native_option_gadget(void *owner, const char *name, void *gadget);
extern void native_display_choice(void *owner, void *gadget);

static const char preference[] = "LobbyButtonColor";
static U32 saved_color = DEFAULT_COLOR;
static U32 active_color = DEFAULT_COLOR;
static const U32 presets[] = { DEFAULT_COLOR, LOBBY_PRESET_COLORS };
enum { PRESET_COUNT = sizeof(presets) / sizeof(presets[0]) };
static U32 legacy_color = DEFAULT_COLOR;
static void *theme_owner;
static void *theme_combo;

static void set_color_choice(void);

static unsigned fold(unsigned c)
{
    return c >= 'A' && c <= 'Z' ? c + ('a'-'A') : c;
}

static int same(const char *a, const char *b)
{
    if (!a)
        return 0;
    while (*a && fold((unsigned char)*a) == fold((unsigned char)*b)) {
        ++a;
        ++b;
    }
    return fold((unsigned char)*a) == fold((unsigned char)*b);
}

static U32 parse_color(const char *text)
{
    if (!text || *text++ != '#')
        return DEFAULT_COLOR;
    U32 rgb = 0;
    for (int i = 0; i < 6; ++i) {
        unsigned c = fold((unsigned char)*text++);
        if (c >= '0' && c <= '9')
            c -= '0';
        else if (c >= 'a' && c <= 'f')
            c -= 'a' - 10;
        else
            return DEFAULT_COLOR;
        rgb = (rgb << 4) | c;
    }
    return *text == 0 ? rgb : DEFAULT_COLOR;
}

void load_lobby_color(void *map)
{
    String key = 0;
    ((StringCtor)0x4374e0)(&key, preference);
    const char *node = ((MapFind)0x456726)(map, &key);
    ((StringDtor)0x435d50)(&key);
    const char *value = node && node != PTR(const char *, map) ?
                       PTR(const char *, node + 0x14) : 0;
    saved_color = active_color = parse_color(value ? value + 8 : 0);
    legacy_color = active_color;
    for (int i = 0; i < PRESET_COUNT; ++i) {
        if (active_color == presets[i]) {
            legacy_color = DEFAULT_COLOR;
            break;
        }
    }
}

static void store_color(void *map)
{
    static const char digits[] = "0123456789ABCDEF";
    char encoded[8] = {'#', 0, 0, 0, 0, 0, 0, 0};
    if (active_color == DEFAULT_COLOR) {
        write_color_preference(map, preference, "Default");
    } else {
        for (int i = 0; i < 6; ++i)
            encoded[i+1] = digits[(active_color >> (20 - 4*i)) & 15];
        write_color_preference(map, preference, encoded);
    }
    saved_color = active_color;
}

void save_interface(void *owner, void *map)
{
    if (map && owner && owner == OPTION_OWNER)
        store_color(map);
    native_save_display(owner, map);
}

void cancel_interface(void *owner)
{
    if (owner && owner == OPTION_OWNER) {
        active_color = saved_color;
        set_color_choice();
    }
    native_cancel_display(owner);
}

void reset_interface(void)
{
    active_color = DEFAULT_COLOR;
    set_color_choice();
    native_reset_display();
}

void THISCALL select_interface(void *owner)
{
    if (owner != OPTION_OWNER)
        initialize_native_options(owner);
    select_native_page(INTERFACE_PAGE);
}

void interface_choice(void *owner, void *gadget)
{
    native_display_choice(owner, gadget);
    if (!gadget || gadget != theme_combo || !owner || owner != theme_owner ||
        owner != OPTION_OWNER || OPTION_PAGE != INTERFACE_PAGE)
        return;
    int row = -1;
    ((void (*)(void *, int *))0x724337)(gadget, &row);
    if ((unsigned)row < PRESET_COUNT)
        active_color = presets[row];
    else if (row == PRESET_COUNT && legacy_color != DEFAULT_COLOR)
        active_color = legacy_color;
}

static void set_color_choice(void)
{
    if (!theme_combo || theme_owner != OPTION_OWNER)
        return;
    int row = 0;
    while (row < PRESET_COUNT && presets[row] != active_color)
        ++row;
    if (row == PRESET_COUNT && active_color != legacy_color)
        row = 0;
    ((void (*)(void *, int, int))0x72437d)(theme_combo, row, 0);
}

static void show_theme_combo(void)
{
    if (!theme_combo)
        return;
    int hidden = OPTION_PAGE != INTERFACE_PAGE || theme_owner != OPTION_OWNER;
    if (hidden)
        ((void (*)(void *))0x724411)(theme_combo);
    ((SetWindowFlag)0x71552b)(theme_combo, hidden);
}

void sync_interface_page(void)
{
    native_sync_page();
    show_theme_combo();
}

void clear_interface_gadget(void)
{
    theme_combo = theme_owner = 0;
    native_clear_gadgets();
}

static const struct {
    const char *key;
    const Wide *english;
    const Wide *russian;
} labels[] = {
    {"APT:ETInterface", u"Interface", u"Интерфейс"},
    {"APT:ETOther", u"Other", u"Прочее"},
    {"APT:ETHelp", u"Help", u"Справка"},
    {"APT:ETMenuThemeColor", u"Interface color", u"Цвет интерфейса"},
    {"APT:ETThemeOriginal", u"Original", u"Исходный"},
    {"APT:ETThemeGreen", u"Green", u"Зелёный"},
    {"APT:ETThemeBlue", u"Blue", u"Синий"},
    {"APT:ETThemeRed", u"Red", u"Красный"},
    {"APT:ETThemeGold", u"Gold", u"Золотой"},
    {"APT:ETThemeViolet", u"Violet", u"Фиолетовый"},
    {"APT:ETThemeTeal", u"Teal", u"Бирюзовый"},
    {"APT:ETThemePink", u"Pink", u"Розовый"},
    {"APT:ETThemeSilver", u"Silver", u"Серебристый"},
    {"APT:ETThemeLegacy", u"Previously saved color", u"Ранее сохранённый цвет"},
};
static String fallback_text[2][sizeof(labels) / sizeof(labels[0])];

const String *interface_translation(const char *key, void *game_text)
{
    int index;
    for (index = 0; index < (int)(sizeof(labels)/sizeof(labels[0])); ++index)
        if (same(key, labels[index].key))
            break;
    if (index == (int)(sizeof(labels)/sizeof(labels[0])))
        return 0;
    unsigned char found = 0;
    // These stock menu strings are also present with a partial language pack.
    const String *graphic = game_text ? ((Fetch)0x6e7a63)(game_text, "APT:ETGraphics", &found) : 0;
    if (game_text && !found)
        graphic = ((Fetch)0x6e7a63)(game_text, "APT:Brightness", &found);
    const Wide *text = found && graphic && *graphic ?
                       (const Wide *)((const char *)*graphic + 8) : 0;
    int russian = 0;
    for (int i = 0; text && i < 40 && text[i]; ++i)
        if (text[i] >= 0x400 && text[i] <= 0x4ff) {
            russian = 1;
            break;
        }
    String *value = &fallback_text[russian][index];
    if (!*value)
        ((StringCtor)0x40514e)(value, russian ? labels[index].russian : labels[index].english);
    return value;
}

int interface_gadget(void *owner, const char *name, void *gadget)
{
    int handled = native_option_gadget(owner, name, gadget);
    if (handled || !owner || !gadget || !same(name, "Options::MenuThemeColor"))
        return handled;
    if (theme_owner == owner && theme_combo == gadget)
        return 1;

    static const char *const row_keys[] = {
        "APT:ETThemeOriginal", "APT:ETThemeGreen", "APT:ETThemeBlue", "APT:ETThemeRed",
        "APT:ETThemeGold", "APT:ETThemeViolet", "APT:ETThemeTeal", "APT:ETThemePink",
        "APT:ETThemeSilver", "APT:ETThemeLegacy"
    };
    _Static_assert(sizeof(row_keys) / sizeof(row_keys[0]) == PRESET_COUNT + 1, "color rows");
    theme_owner = owner;
    theme_combo = gadget;
    void *game_text = PTR(void *, 0xde4b04);
    int rows = PRESET_COUNT + (legacy_color != DEFAULT_COLOR);
    for (int i = 0; i < rows; ++i) {
        unsigned char found = 0;
        const String *text = game_text ? ((Fetch)0x6e7a63)(game_text, row_keys[i], &found) : 0;
        if (!found)
            text = interface_translation(row_keys[i], game_text);
        String value = 0;
        ((StringAssign)0x436a90)(&value, text);
        ((int (*)(void *, String, int))0x724811)(gadget, value, -1);
    }
    ((void (*)(void *, int))0x72414f)(gadget, 8);
    set_color_choice();
    show_theme_combo();
    return 1;
}

typedef const struct Clip Clip;
struct Clip {
    char pad[8];
    const char *name;
    char properties[0x48-0x0c];
    Clip *parent;
};

typedef struct { float mult[4], add[4]; } ColorTransform;
_Static_assert(__builtin_offsetof(Clip, name) == 8, "APT instance name");
_Static_assert(__builtin_offsetof(Clip, parent) == 0x48, "APT instance parent");

enum { KEEP_COLOR, THEME_COLOR };
enum { DRAW_ART = 1, DRAW_LABEL = 2, DRAW_GADGET = 3 };

static const char *clip_name(Clip *clip)
{
    return clip->name ? clip->name + 8 : 0;
}

static int begins(const char *name, const char *prefix)
{
    while (*prefix && fold((unsigned char)*name) == fold((unsigned char)*prefix)) {
        ++name;
        ++prefix;
    }
    return *prefix == 0;
}

static int among(const char *name, const char *const *names)
{
    for (; *names; ++names)
        if (same(name, *names))
            return 1;
    return 0;
}

static const char *const menubar[] = {
    "TutorialsNav", "SoloPlayNav", "MultiPlayNav", "OptionsNav", "MyHeroes", "QuitMainMenu", 0
};
static const char *const lobby_chrome[] = {
    "Title_Text", "MainButtons", "Toggles", "patternShell", "ProfileNav",
    "TopRightFrame", "LowerButtons_Host", "LowerButtons_Join",
    "OnSortName", "OnSortPlayers", "OnSortStatus", "OnSortMap", "MessengerButton",
    "EnterButton", "ReadyColumn", "ReadyCheckbox", "PlayersTab", "MapSearch", "MapInfo",
    "ArrowTab", "RuleComboBox", "RuleCheckBox", "AptTimeLine::StatsList",
    "overClipBar", "TimeKey", "StatHeader0", "StatHeader1", "StatsFrame0", "StatsFrame1",
    "StatsFills0", "StatsFills1", 0
};
static const char *const lobby_tabs[] = {
    "TabButtons", "TabMap", "TabRules", "TabChat", "TabClans",
    "MapTab", "RulesTab", "ChatTab", "ClansTab", "MapsTabSelected",
    "$UnitsTab", "$StructuresTab", "$ResourcesTab", "$TerritoriesTab", "$FinalScoreTab", 0
};
static const char *const options_groups[] = {
    "FrameRight", "FrameMiddle", "FrameLeft", "ScreenPage", "HotkeysPage", "Navigation",
    "OtherPage", "HelpPage", "InterfacePage", "PanelBack", "NativeGadgets", 0
};
static const char *const options_buttons[] = {
    "Accept", "Default", "DefaultAdvanced", "Cancel", "CancelAdvanced", "Done", 0
};
static const char *const input_controls[] = {
    "ComboBox", "ListBox", "TextEntry", "CheckBox", "HorzSlider", "VertSlider",
    "PushButton", "RadioButton", "UISlider", "MultiColumnListBox", 0
};
static const char *const data_art[] = {
    "CurrentMap", "MapPicture", "MapPreview", "ConnectionIcon", "Color", "TeamColor",
    "GridRender", "PlayerIcon", "ColoredItems", 0
};
static const char *const skirmish_buttons[] = {
    "MainMenu", "BackProfile", "StartGame", "Continue", 0
};

static const char *const content_labels[] = {
    "NickName", "ScreenHeader", "PlayerList", "RuleText", "GUIPlayer",
    "PlayerNameText", "LocalPlayerSlot", "LocalPlayerSlot1", "PlayerSlot0", "PlayerSlot1",
    "PlayerSlot2", 0
};

static int has_ancestor(Clip *clip, const char *name)
{
    for (unsigned depth = 0; clip && depth < 32; ++depth, clip = clip->parent)
        if (same(clip_name(clip), name))
            return 1;
    return 0;
}

static int classify_theme(Clip *clip, int is_text)
{
    if (active_color == DEFAULT_COLOR)
        return KEEP_COLOR;

    int rules_button = 0, skirmish_button = 0, refresh = 0;
    int option_group = 0, option_button = 0, target = KEEP_COLOR;
    int players_panel = 0;
    for (unsigned depth = 0; clip && depth < 32; ++depth, clip = clip->parent) {
        const char *name = clip_name(clip);
        if (!name || !*name)
            continue;
        if (among(name, data_art) || (is_text && among(name, content_labels)))
            return KEEP_COLOR;
        if (begins(name, "ThemeChrome") || begins(name, "Options::") || among(name, menubar) ||
            among(name, lobby_chrome) || among(name, lobby_tabs) ||
            same(name, "PlayerList") || same(name, "PopupMessage"))
            target = THEME_COLOR;
        if ((rules_button && (same(name, "LobbyTintRulesLegacy") ||
                              same(name, "LobbyTintRulesStrategic") || same(name, "Tabs") ||
                              same(name, "MpMapAndSettings"))) ||
            (skirmish_button && (same(name, "lobby") || same(name, "stats"))) ||
            (refresh && (same(name, "LobbyMain") || same(name, "Main"))) ||
            (option_group && same(name, "Main")) || (option_button && same(name, "Buttons")) ||
            (players_panel && same(name, "OuterFrame")) ||
            (!is_text && same(name, "Title")))
            target = THEME_COLOR;
        rules_button |= same(name, "Reset") || same(name, "Delete");
        players_panel |= same(name, "Pages");
        skirmish_button |= among(name, skirmish_buttons);
        option_group |= among(name, options_groups);
        option_button |= among(name, options_buttons);
        refresh |= same(name, "Refresh");
    }
    return target;
}

typedef void (THISCALL *DrawShape)(void *, ColorTransform *, int, void *);
typedef void (*DrawText)(void *, int);
typedef void (*DrawCustom)(const char *, const char *, int, const char *);

extern U32 stock_apt_color(U32 argb);
int render_theme;

static U32 channel(U32 rgb, int index)
{
    return (rgb >> (24 - index * 8)) & 255u;
}

U32 color_theme(U32 argb)
{
    U32 color = stock_apt_color(argb);
    U32 red = channel(color, 1), green = channel(color, 2), blue = channel(color, 3);
    if (red <= 16 && green <= 16 && blue <= 16)
        return color;
    U32 intensity = (red * 54u + green * 183u + blue * 19u + 128u) >> 8;
    U32 rgb = active_color;
    U32 peak = 48;
    for (int i = 1; i <= 3; ++i)
        if (channel(rgb, i) > peak)
            peak = channel(rgb, i);
    U32 result = color & 0xff000000u;
    for (int i = 1; i <= 3; ++i) {
        U32 component = channel(rgb, i);
        if (render_theme == DRAW_LABEL)
            component = (peak * 35u + component * 65u + 50u) / 100u;
        result |= ((intensity * component + peak / 2u) / peak) << (24 - i * 8);
    }
    return result;
}

void render_lobby_shape(void *shape, ColorTransform *ctx, int depth, void *matrix, Clip *clip)
{
    DrawShape draw = (DrawShape)0xafff70;
    if (clip && same(clip_name(clip), "LobbyTintFrameOverlay"))
        return;
    int old_theme = render_theme;
    render_theme = classify_theme(clip, 0) == THEME_COLOR ? DRAW_ART : 0;
    draw(shape, ctx, depth, matrix);
    render_theme = old_theme;
}

void render_lobby_text(void *text, int depth, Clip *clip)
{
    DrawText draw = PTR(DrawText, 0xdfd4d0);
    int old_theme = render_theme;
    render_theme = classify_theme(clip, 1) == THEME_COLOR ? DRAW_LABEL : 0;
    draw(text, depth);
    render_theme = old_theme;
}


static int save_load_list(const char *name)
{
    return name && name[0] && name[1] == '~' &&
           (same(name + 2, "GameList") || same(name + 2, "AutoSaveList") ||
            same(name + 2, "FileNameTextEntry"));
}

void render_lobby_gadget(const char *kind, const char *data, int unit,
                         const char *properties, Clip *clip)
{
    DrawCustom draw = PTR(DrawCustom, 0xdfd504);
    int old_theme = render_theme;
    render_theme = 0;
    if (active_color != DEFAULT_COLOR && among(kind, input_controls) && clip) {
        const char *name = clip_name(clip);
        int color_combo = same(kind, "ComboBox") && same(name, "Color") &&
                          has_ancestor(clip, "PlayerList");
        if (classify_theme(clip, 0) == THEME_COLOR || save_load_list(name) || color_combo)
            render_theme = DRAW_GADGET;
    }
    draw(kind, data, unit, properties);
    render_theme = old_theme;
}
