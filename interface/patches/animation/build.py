from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from sage_patch.utils import allocate_section, apply_byte_patch, call_rel32, file_offset

HERE = Path(__file__).resolve().parent
BASE_HASH = 'ed060fbfb89a22eb9ccf9eb28069c94e1cbf144677b4f5d19d68c46c1e751ad2'
HOOKS = (
    (0x402cb9, 'e8f2162400', 'start_game_with_backdrops'),
    (0x75e2c3, 'e864e1efff', 'set_main_menu_background'),
    (0x645c7d, 'e8aa670100', 'set_loading_background'),
    (0x65d050, 'e8d4f4ffff', 'draw_native_background'),
    (0x65cff0, 'e8def5ffff', 'draw_native_background_fade'),
    (0x645cdc, 'ff15b403bd00', 'loading_screen_sleep'),
    (0xf4cfd0, 'e87be20000', 'tick_video_cleanup'),
)


def patch_image(base, work):
    assert sha256(base).hexdigest() == BASE_HASH
    image = bytearray(base)
    objects = []
    for source in ('menu.c', 'decode.c'):
        obj = work / (Path(source).stem + '.o')
        run(['gcc', '-m32', '-O2', '-std=gnu11', '-ffreestanding', '-fno-pic', '-fno-pie',
             '-fno-stack-protector', '-fno-asynchronous-unwind-tables', '-fno-unwind-tables',
             '-fno-tree-loop-distribute-patterns', '-fno-ident', '-msse2', '-mfpmath=sse',
             '-mpreferred-stack-boundary=2', '-mincoming-stack-boundary=2',
             '-Wall', '-Wextra', '-Werror', '-c', HERE / source, '-o', obj], check=True)
        objects.append(obj)
    hooks = work / 'hooks.o'
    run(['as', '--32', HERE / 'hooks.s', '-o', hooks], check=True)
    layout = work / 'layout.ld'
    layout.write_text('''
SECTIONS {
    . = PATCH_ADDRESS;
    .patch : { *(.text*) *(.rodata*) *(.data*) *(.bss*) BYTE(0) }
    /DISCARD/ : { *(.note*) *(.comment*) }
}
''')
    symbols = {}

    def payload(addr):
        target, raw = work / 'video.elf', work / 'video.bin'
        run(['ld', '-m', 'elf_i386', '--no-warn-rwx-segments', '-z', 'noexecstack',
             '-T', layout, f'--defsym=PATCH_ADDRESS={addr:#x}', '--defsym=stock_game_main=0x6443b0',
             '--defsym=stock_display_tick=0xf5b250', '-o', target, *objects, hooks], check=True)
        for line in check_output(['nm', '--defined-only', target], text=True).splitlines():
            address, _, symbol = line.split()
            symbols[symbol] = int(address, 16)
        run(['objcopy', '-O', 'binary', '-j', '.patch', target, raw], check=True)
        return raw.read_bytes()

    allocate_section(image, '.menuav', payload, 0xe0000060)
    for address, expected, hook in HOOKS:
        before = bytes.fromhex(expected)
        call = call_rel32(address, symbols[hook])
        apply_byte_patch(image, file_offset(image, address), before,
                         call + b'\x90' * (len(before) - len(call)), hook)
    return bytes(image), symbols


def main():
    parser = ArgumentParser(description="Add animated main-menu and startup backdrops to the themed build.")
    parser.add_argument("baseline", type=Path, help="ZIP created by the interface patch")
    parser.add_argument("output", type=Path, help="destination ZIP")
    parser.add_argument("--main-menu", type=Path, help="optional GIF or MP4 to package for the main menu")
    parser.add_argument("--loading-screen", type=Path, help="optional GIF or MP4 to package for the startup title")
    args = parser.parse_args()
    if args.output.resolve() == args.baseline.resolve():
        parser.error("Choose a destination different from the input archive.")

    media = {}
    for stem, file in (("main-menu", args.main_menu), ("loading-screen", args.loading_screen)):
        if file is None:
            continue
        extension = file.suffix.lower()
        if extension not in (".gif", ".mp4") or not file.is_file():
            parser.error(f"Supply an existing GIF or MP4 file for --{stem}.")
        media[f"media/{stem}{extension}"] = file.read_bytes()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.baseline) as source, TemporaryDirectory() as folder:
        game, _ = patch_image(source.read("game.dat"), Path(folder))
        if set(media) & set(source.namelist()):
            parser.error("The input archive already contains a supplied media filename.")
        with ZipFile(args.output, "w", compression=ZIP_DEFLATED) as archive:
            for info in source.infolist():
                archive.writestr(info, game if info.filename == "game.dat" else source.read(info))
            for name, data in media.items():
                archive.writestr(name, data)

    with ZipFile(args.output) as archive, ZipFile(args.baseline) as base:
        assert archive.testzip() is None
        assert archive.namelist() == base.namelist() + list(media)
        assert all(archive.read(k) == base.read(k) for k in base.namelist() if k != "game.dat")
    print(args.output)


if __name__ == "__main__":
    main()
