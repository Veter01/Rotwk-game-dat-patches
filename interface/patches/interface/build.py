from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from struct import pack
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from sage_apt.aptfile import apt_bytes_to_xml, xml_bytes_to_apt
from sage_patch.utils import allocate_section, apply_byte_patch, call_rel32, file_offset, jmp_rel32, read_bytes
from patches.big_archive import big_index, entry_data, patch_big

HERE = Path(__file__).resolve().parent
PRESETS = (0x8ebc54, 0x5aadf0, 0xda6657, 0xe8bb55, 0xb186df, 0x56c6b3, 0xe18bc4, 0xc1cbd7)
BASE_HASH = '9562f81e6e71de72cb78e01501aba1dcf4d58db9bf2e33091e320dae624433e9'
TABLE = 0xf52264
HOOKS = (
    (0xf4c73a, 'e8ddf8ffff', 'read_display_preferences', call_rel32),
    (0xf23007, 'e8bb9c0200', 'interface_gadget', call_rel32),
    (0xf350c6, 'e8157b0100', 'sync_interface_page', call_rel32),
    (0xf3d002, 'e852fc0000', 'clear_interface_gadget', call_rel32),
    (0xf4cf9e, 'e894f8ffff', 'interface_choice', call_rel32),
    (0xf2302e, 'e8ec9d0200', 'save_interface', call_rel32),
    (0xf4cfb6, 'e8dff8ffff', 'cancel_interface', call_rel32),
    (0xf3d015, 'e86efc0000', 'reset_interface', call_rel32),
    (0xaf5eb8, 'e8b3a00000', 'draw_shape_with_theme', call_rel32),
    (0xaf5a79, '8bcfe8a0b5ffff', 'capture_custom_clip', lambda a, b: jmp_rel32(a, b) + b'\x90\x90'),
    (0xaf5ab5, 'ff1504d5df00', 'draw_custom_with_theme', lambda a, b: call_rel32(a, b) + b'\x90'),
    (0xaf5ba0, 'ff15d0d4df00', 'draw_text_with_theme', lambda a, b: call_rel32(a, b) + b'\x90'),
    (0x4a8ad5, 'd9052019bd00', 'apt_color_with_theme', lambda a, b: jmp_rel32(a, b) + b'\x90'),
    (0x4a1fd2, 'ff9608010000', 'draw_combo_value_image', lambda a, b: call_rel32(a, b) + b'\x90'),
    (0x4a270b, 'ff9208010000', 'draw_list_value_image', lambda a, b: call_rel32(a, b) + b'\x90'),
    (0x505d9e, 'e89df60400', 'draw_gadget_sentence', call_rel32),
    (0x505de2, 'e859f60400', 'draw_gadget_sentence', call_rel32),
    (0x505e3d, 'e8fef50400', 'draw_gadget_sentence', call_rel32),
    (0x6e7ac2, '3bc6756c53', 'localize_interface_if_missing', jmp_rel32),
)
NATIVE = {
    'stock_read_display_pref': 0xf4c01c,
    'stock_write_display_pref': 0xf4c09f,
    'native_save_display': 0xf4ce1f,
    'native_cancel_display': 0xf4c89a,
    'native_reset_display': 0xf4cc88,
    'select_native_page': 0xf3d00e,
    'initialize_native_options': 0xf3d000,
    'native_option_gadget': 0xf4ccc7,
    'native_sync_page': 0xf4cbe0,
    'native_clear_gadgets': 0xf4cc59,
    'native_display_choice': 0xf4c837,
    'native_get_apt_value': 0xaf1020,
    'native_custom_clip_resume': 0xaf5a80,
    'native_draw_sentence': 0x555440,
    'native_apt_color_resume': 0x4a8adb,
    'native_text_found': 0x6e7b32,
    'native_text_resume': 0x6e7ac7,
}
NEW_COMMANDS = (
    ('AptOptions::ETPage7', 'select_interface'),
)


def patch_game(stock, work):
    assert sha256(stock).hexdigest() == BASE_HASH
    image = bytearray(stock)
    cfile, asfile, elf, raw, layout = [work / name for name in
                                      ('interface.o', 'hooks.o', 'interface.elf',
                                       'interface.bin', 'interface.ld')]
    palette = work / 'palette.h'
    palette.write_text('#define LOBBY_PRESET_COLORS ' + ', '.join(hex(rgb) for rgb in PRESETS) + '\n')
    run(['gcc', '-include', palette, '-m32', '-Os', '-std=c11', '-ffreestanding', '-fno-pic', '-fno-pie',
         '-fno-stack-protector', '-fno-asynchronous-unwind-tables', '-fno-unwind-tables',
         '-fno-ident', '-msse2', '-mfpmath=sse', '-mpreferred-stack-boundary=2',
         '-mincoming-stack-boundary=2', '-Wall', '-Wextra', '-Werror',
         '-c', HERE / 'interface.c', '-o', cfile], check=True)
    run(['as', '--32', HERE / 'interface.s', '-o', asfile], check=True)
    layout.write_text('''
SECTIONS {
    . = PATCH_ADDRESS;
    .patch : { *(.text*) *(.rodata*) *(.data*) *(.bss*) BYTE(0) }
    /DISCARD/ : { *(.note*) *(.comment*) }
}
''')
    symbols = {}

    def payload(address):
        definitions = {'PATCH_ADDRESS': address, **NATIVE}
        run(['ld', '-m', 'elf_i386', '--no-warn-rwx-segments', '-z', 'noexecstack',
             '-T', layout, *[f'--defsym={name}={value:#x}' for name, value in definitions.items()],
             '-o', elf, cfile, asfile], check=True)
        for line in check_output(['nm', '--defined-only', elf], text=True).splitlines():
            addr, _, label = line.split()
            symbols[label] = int(addr, 16)
        run(['objcopy', '-O', 'binary', '-j', '.patch', elf, raw], check=True)
        block = bytearray(raw.read_bytes())
        block.extend(bytes(-len(block) % 4))
        symbols['commands'] = table = address + len(block)
        block.extend(read_bytes(stock, TABLE, 12 * 8))
        strings = bytearray()
        string_base = table + (12 + len(NEW_COMMANDS)) * 8
        for name, label in NEW_COMMANDS:
            block.extend(pack('<II', string_base + len(strings), symbols[label]))
            strings.extend(name.encode('ascii') + b'\0')
        return bytes(block + strings)

    allocate_section(image, '.iface', payload, 0xe0000060)
    for address, before, name, branch in HOOKS:
        apply_byte_patch(image, file_offset(image, address), bytes.fromhex(before),
                         branch(address, symbols[name]), name)

    # Preserve the displaced push in the missing-text path's own frame.
    assert read_bytes(stock, NATIVE['native_text_resume'] - 1, 2) == bytes.fromhex('5389')
    table = symbols['commands']
    for address, before, after in (
        (0xf237d8, pack('<I', TABLE + 4), pack('<I', table + 4)),
        (0xf237f2, pack('<I', TABLE), pack('<I', table)),
        (0xf23823, b'\x0c', bytes((12 + len(NEW_COMMANDS),))),
    ):
        apply_byte_patch(image, file_offset(image, address), before, after, 'Options commands')
    return bytes(image), symbols


def operations(xml):
    return list(ET.fromstring(f'<ops>{xml}</ops>'))


def visibility(name, navigation=False):
    path = '<pushstring str="Navigation"/><getmember/>' if navigation else ''
    return operations(f'''
        <getstringvar str="_root"/><pushstring str="Main"/><getmember/>{path}
        <pushstring str="{name}"/><getmember/><pushstring str="_visible"/>
        <getstringvar str="page"/><pushbyte val="7"/><newequals/><setmember/>
    ''')


def callback(name):
    return operations(f'''
        <pushstring str="{name}"/><pushbyte val="1"/><getstringvar str="_root"/>
        <pushstring str="GameCode"/><noarg action="82"/><pop/>
    ''')


def place(frame, depth, character, x, y, name=None, scale=1):
    node = ET.SubElement(frame, 'placeobject', {
        'depth': str(depth), 'character': str(character),
        'rotm00': str(scale), 'rotm01': '0', 'rotm10': '0', 'rotm11': '1',
        'tx': str(x), 'ty': str(y), 'red': '255', 'green': '255', 'blue': '255', 'alpha': '255',
        'ratio': '0', 'clipdepth': '-1', 'unknown': '0',
    })
    ET.SubElement(node, 'poflags', value='HasCharacter|HasMatrix' + ('|HasName' if name else ''))
    if name:
        ET.SubElement(node, 'poname', name=name)
    return node


def read_movie(archive, name):
    entries = big_index(archive)
    raw_apt = entry_data(archive, entries[f'{name}.apt'])
    raw_const = entry_data(archive, entries[f'{name}.const'])
    return ET.fromstring(apt_bytes_to_xml(raw_apt, raw_const))


def write_movie(archive, name, tree):
    # Use the numeric spelling during encoding so the tool keeps a literal
    # space hotkey when it trims flag strings.
    for action in tree.findall(".//buttonaction[@flags='Key: ']"):
        action.set('flags', 'Key:32')
    apt, const = xml_bytes_to_apt(ET.tostring(tree, encoding='utf-8'))
    entries = big_index(archive)
    changes = {key: value for key, value in ((f'{name}.apt', apt), (f'{name}.const', const))
               if value != entry_data(archive, entries[key])}
    out = patch_big(archive, changes)
    return out, read_movie(out, name)


def patch_options(archive):
    root = read_movie(archive, 'Options')
    old = deepcopy(root)

    def character(number):
        node = root.find(f"./*[@id='{number}']")
        assert node is not None
        return node

    def frame(number, index=0):
        node = character(number).find(f"./frames/frame[@id='{index}']")
        assert node is not None
        return node

    def clone(number, dest):
        assert root.find(f"./*[@id='{dest}']") is None
        node = deepcopy(character(number))
        node.set('id', str(dest))
        root.append(node)
        return node

    def label(number, dest, key, **attributes):
        node = clone(number, dest)
        node.attrib.update(attributes)
        node.find('ettext').set('text', '$' + key)

    nav = frame(347)
    for depth, previous in ((20, '392'), (21, '392'), (22, '404')):
        item = nav.find(f"./placeobject[@depth='{depth}']")
        assert item.get('ty') == previous
        item.set('ty', str(int(previous) + 60))

    tab = clone(370, 379)
    tab.find('buttonactions/buttonaction/pushbyte').set('val', '7')
    label(371, 380, 'ETInterface')
    place(nav, 23, 379, 0, 392, 'Tab7')
    place(nav, 24, 335, 0, 392, 'Selected7')
    place(nav, 25, 380, 14, 404)

    label(372, 381, 'ETInterface')
    title = clone(299, 382)
    title.find('ettext').set('text', '$ETMenuThemeColor')

    panel = ET.SubElement(root, 'sprite', id='383')
    contents = ET.SubElement(ET.SubElement(panel, 'frames'), 'frame', id='0')
    contents.append(deepcopy(frame(376).find('action')))
    place(contents, 1, 381, 0, 0)
    place(contents, 2, 382, 0, 53)

    border = deepcopy(frame(302).find("placeobject/poname[@name='Border_Resolution']/.."))
    border.set('depth', '3')
    border.find('poname').set('name', 'Border_MenuThemeColor')
    contents.append(border)

    gadgets = frame(353)
    combo = deepcopy(gadgets.find("placeobject/poname[@name='Options::Resolution']/.."))
    assert int(combo.get('depth')) == 29
    combo.set('depth', '36')
    combo.find('poname').set('name', 'Options::MenuThemeColor')
    gadgets.append(combo)
    place(frame(175), 1750, 383, 206, -30, 'InterfacePage')
    frame(175, 19).insert(0, ET.Element('removeobject', depth='1750'))
    select = root.find(".//definefunction[@name='ETSelectPage']/body")
    select[:0] = visibility('InterfacePage') + visibility('Selected7', navigation=True)
    assert select[-3].get('str') == 'ETSyncSoundTips'
    index = len(select) - 5
    branch = operations('''
        <getstringvar str="page"/><pushbyte val="7"/><newequals/><logicalnot/>
        <branchiftrue target="InterfacePageDone"/>
    ''')
    select[index:index] = branch + callback('ETPage7') + operations('<pushzero anchor="InterfacePageDone"/><pop/>')

    out, actual = write_movie(archive, 'Options', root)
    for node in old:
        if node.tag == 'movieclip' or (node.tag == 'sprite' and node.get('id') in ('175', '347', '353')):
            continue
        candidate = next(x for x in actual if x.tag == node.tag and x.get('id') == node.get('id'))
        ET.indent(node)
        ET.indent(candidate)
        assert ET.tostring(node).strip() == ET.tostring(candidate).strip(), node.attrib
    return out


def tag_untitled(placement, name):
    flags = placement.find('poflags')
    assert placement.find('poname') is None and 'HasName' not in flags.get('value')
    flags.set('value', flags.get('value') + '|HasName')
    ET.SubElement(placement, 'poname', name=name)


def mark_chrome(tree, sprites):
    for sprite, characters in sprites.items():
        node = tree.find(f"./sprite[@id='{sprite}']")
        assert node is not None
        for character in characters:
            placements = node.findall(f"./frames/frame/placeobject[@character='{character}']")
            assert placements, (sprite, character)
            for placement in placements:
                if placement.find('poname') is None:
                    tag_untitled(placement, f'ThemeChrome{sprite}_{character}_{placement.get("depth")}')


def patch_game_setup(archive):
    root = read_movie(archive, 'MpGameSetup')
    movie = root.find('movieclip')
    for character, scope in (('188', 'LobbyTintRulesLegacy'), ('235', 'LobbyTintRulesStrategic')):
        [placement] = movie.findall(f".//placeobject[@character='{character}']")
        tag_untitled(placement, scope)

    # The unnamed selected-tab art, the panels and their chat borders use the
    # same character types as map previews, so mark their individual placements.
    mark_chrome(root, {
        278: (252, 242, 11, 19, 20, 241, 253, 258, 263, 266, 269, 275, 144),
        323: (11, 280, 295),
        370: (11, 280, 365),
        188: (80, 23, 11, 19, 20, 148, 22, 153, 158, 161, 165, 170, 144),
        235: (211, 194, 11, 19, 20, 193, 148, 218, 223, 226, 232, 144),
        16: (14,),
        117: (99, 102, 105, 113, 114, 116),
        66: (30, 48, 557),
        77: (71, 68, 75),
        299: (11, 280, 297),
        369: (11, 280, 367),
        285: (11, 284),
    })
    return write_movie(archive, 'MpGameSetup', root)[0]


def patch_lan_openplay(archive):
    root = read_movie(archive, 'LanOpenPlay')
    mark_chrome(root, {93: (47, 49), 94: (93, 13), 97: (13, 7), 102: (13, 101)})
    return write_movie(archive, 'LanOpenPlay', root)[0]


def patch_online_openplay(archive):
    root = read_movie(archive, 'OnlineOpenPlay')
    mark_chrome(root, {87: (22, 85, 86), 101: (94, 97, 100)})
    return write_movie(archive, 'OnlineOpenPlay', root)[0]


def patch_save_load(archive):
    root = read_movie(archive, 'SaveLoad')
    summary = root.find("./sprite[@id='118']")
    for placement in summary.findall('./frames/frame/placeobject'):
        name = placement.find('poname')
        if name is None and int(placement.get('character')) > 0:
            tag_untitled(placement, 'ThemeChromeSaveLoad' + placement.get('depth'))
    return write_movie(archive, 'SaveLoad', root)[0]


def patch_shared_shell(archive):
    root = read_movie(archive, 'MenuExport')
    shell = {int(node.get('character')) for node in root.findall("./movieclip/exports/export[@name='Pattern_shell']")}
    assert shell == {380}
    mark_chrome(root, {380: (376, 378, 379)})
    return write_movie(archive, 'MenuExport', root)[0]


def patch_pause(archive):
    root = read_movie(archive, 'QuitMenu')
    mark_chrome(root, {
        3: (2,),
        21: (4, 9, 10, 16, 18, 19, 20),
        9: (5, 8),
        18: (15,),
        34: (27,),
    })
    return write_movie(archive, 'QuitMenu', root)[0]


def patch_timeline(archive):
    root = read_movie(archive, 'Timeline')
    mark_chrome(root, {
        233: (71, 72, 122, 184),
        75: (74,),
        85: (81, 84),
        102: (80, 81, 87, 90, 97, 100, 101),
        182: (81,),
    })
    return write_movie(archive, 'Timeline', root)[0]


def patch_player_tribute(archive):
    root = read_movie(archive, 'PlayerTribute')
    mark_chrome(root, {
        84: (11, 13, 83),
        61: (45, 58, 60),
        69: (62, 63, 64, 66),
        77: (74, 63, 64, 76),
    })
    return write_movie(archive, 'PlayerTribute', root)[0]


EXTRA_ASSETS = {
    'apt/lanopenplay.big': patch_lan_openplay,
    'apt/onlineopenplay.big': patch_online_openplay,
    'apt/menuexport.big': patch_shared_shell,
    'apt/saveload.big': patch_save_load,
    'apt/menuframeandbg.big': bytes,
    'apt/quitmenu.big': patch_pause,
    'apt/timeline.big': patch_timeline,
}


def main():
    parser = ArgumentParser(description="Build the ROTWK Options color picker and themed interface.")
    parser.add_argument("baseline", type=Path, help="ZIP with the baseline game.dat and Options APT assets")
    parser.add_argument("apt_assets", type=Path, help="ZIP with the additional apt/*.big assets")
    parser.add_argument("output", type=Path, help="destination ZIP")
    args = parser.parse_args()
    if args.output.resolve() in (args.baseline.resolve(), args.apt_assets.resolve()):
        parser.error("Choose a destination different from the two input archives.")
    args.output.parent.mkdir(parents=True, exist_ok=True)

    with ZipFile(args.baseline) as source, ZipFile(args.apt_assets) as apt, TemporaryDirectory() as folder:
        engine, _ = patch_game(source.read('game.dat'), Path(folder))
        replacements = {
            'game.dat': engine,
            'apt/options.big': patch_options(source.read('apt/options.big')),
            'apt/mpgamesetup.big': patch_game_setup(source.read('apt/mpgamesetup.big')),
            'apt/playertribute.big': patch_player_tribute(source.read('apt/playertribute.big')),
        }
        extra = {name: patch(apt.read(name)) for name, patch in EXTRA_ASSETS.items()}
        with ZipFile(args.output, 'w', compression=ZIP_DEFLATED) as archive:
            archive.comment = source.comment
            for member in source.infolist():
                name = member.filename
                archive.writestr(member, replacements[name] if name in replacements else source.read(name))
            for name, data in extra.items():
                archive.writestr(name, data)
    with ZipFile(args.output) as archive, ZipFile(args.baseline) as source:
        assert archive.testzip() is None
        assert archive.namelist() == source.namelist() + list(EXTRA_ASSETS)
        assert {name for name in source.namelist() if archive.read(name) != source.read(name)} == set(replacements)
    print(args.output)


if __name__ == '__main__':
    main()
