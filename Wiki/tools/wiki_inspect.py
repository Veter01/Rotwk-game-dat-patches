#!/usr/bin/env python3
"""Read the Ennorath reference build, print a card or export its catalogue.

Inputs are read as bytes only. No game installation or third-party modules needed.
All addresses below are preferred virtual addresses in the identified PE32 build.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import struct
import zipfile

MOD = "e59b6f9d4f111d48f0613efb09630ee83ff1a9ac142163c4d793afa03102b984"
BASE = "b70c58fd522efc81c3e25fed406f8b6d1c7a4158688e6fa501115b4236d81ed0"
BIG = "ca436be44bc94a3590186e90c6cdc72d00f6ac9ccda4dfa074fa2a6ac06750aa"
TABS = ("spellbook", "heroes", "units", "buildings")
HUB, FLAGS, TEXTURES = 0x0140B548, 0x0140B580, 0x01113D0C
IMAGES, ACTIONS, HEADINGS = 0x0155A72C, 0x01547D84, 0x013E51E0
TREES, SPELLS = 0x01361C10, 0x01362830
MAX_SIZE = 160 * 1024 * 1024


def check(ok, message):
    if not ok:
        raise ValueError(message)


def norm(name):
    return name.replace("\\", "/").lower()


def load(path, suffix):
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as z:
            files = [f for f in z.infolist() if not f.is_dir()
                     and norm(f.filename).rsplit("/", 1)[-1].endswith(suffix)]
            check(len(files) == 1, f"{path} must contain one {suffix} file")
            check(files[0].file_size <= MAX_SIZE, "ZIP member too large")
            return z.read(files[0])
    check(path.stat().st_size <= MAX_SIZE, "Input too large")
    return path.read_bytes()


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def u32(blob, pos):
    return struct.unpack_from("<I", blob, pos)[0]


def cstring(blob, pos):
    end = blob.index(b"\0", pos, pos + 512)
    # Lossless display of non-ASCII bytes as literal \xNN, without guessing a locale.
    return blob[pos:end].decode("ascii", "backslashreplace")


class Image:
    def __init__(self, path, expected):
        self.raw = b = load(path, "game.dat")
        check(digest(b) == expected, f"Unsupported game.dat in {path} (SHA-256 {digest(b)})")
        pe = u32(b, 60)
        check(b[pe:pe + 4] == b"PE\0\0" and u32(b, pe + 52) == 0x400000, "Unexpected PE")
        count = struct.unpack_from("<H", b, pe + 6)[0]
        table = pe + 24 + struct.unpack_from("<H", b, pe + 20)[0]
        self.sections = []
        for i in range(count):
            rva, size, offset = struct.unpack_from("<III", b, table + i * 40 + 12)
            if size:
                self.sections.append((0x400000 + rva, size, offset))
        self.sections.reverse()

    def pos(self, va):
        for start, size, offset in self.sections:
            if 0 <= va - start < size:
                return offset + va - start
        raise ValueError(f"No file-backed section for {va:#x}")

    def read(self, va, fmt="I"):
        return struct.unpack_from("<" + fmt, self.raw, self.pos(va))

    def text(self, ptr):
        return cstring(self.raw, self.pos(ptr)) if ptr else None

    def target(self, va):
        return va + 5 + self.read(va + 1, "i")[0]


def check_menu(p):
    check(p.text(0xBFD52C) == "EnnoMenu.apt", "Menu name mismatch")
    check(p.target(0x91AF18) == 0x1074A6A and p.text(0x10AC9BC) == "ETWikipedia",
          "Options route mismatch")
    check(p.target(0x1074A85) == 0x14446A0 and p.target(0x14446AC) == 0x107446E,
          "Opening path mismatch")
    print("Requested movie before loader selection: EnnoMenu.apt")
    print("Native route: AptMainMenu::Options / ETWikipedia -> wiki")


def catalogue(p):
    textures = [p.text(x) for x in p.read(TEXTURES, "96I")]
    images = [p.text(p.read(IMAGES + 16 * i + 8)[0]) for i in range(2316)]
    actions = []
    for i in range(2177):
        cmd, key, title, body, req, art, letter, mode = p.read(ACTIONS + i * 32, "5IiIi")
        check(-1 <= art < len(images), f"Invalid action image in {i}")
        actions.append(dict(command=p.text(cmd), command_key=p.text(key), name=p.text(title),
                            description=p.text(body), requirements=p.text(req),
                            image=art if art >= 0 else None, default_key=chr(letter) if letter else None,
                            mode=mode))
    headings = {0xFFFC + i: p.text(k) for i, k in enumerate(p.read(HEADINGS, "3I"))}
    trees = {}
    for i in range(11):
        owner, *slots = p.read(TREES + i * 16, "I12B")
        trees[owner] = (slots, p.read(SPELLS + 4 * i)[0], 24 + i)
    pages = {}
    totals = collections.Counter()
    for pos, address in enumerate(p.read(HUB, "14I")):
        row = p.read(address, "18I")
        name, info, body = map(p.text, row[:3])
        page_id = name.split(".")[1]
        flag = p.read(FLAGS + pos, "B")[0]
        page = dict(name=name, info_title=info, info_description=body, flag=flag,
                    art_slots=list(row[13:18]), categories={})
        pages[page_id] = page
        if address in trees:
            slots, spells, background = trees[address]
            check(max(slots) < row[9], f"Invalid spell tree in {page_id}")
            page.update(tree_slots=slots, tree_background=background)
        for tab, start, count in zip(TABS, row[4:8], row[9:13]):
            cards = []
            page["categories"][tab] = cards
            totals[tab] += count
            for i in range(count):
                title, desc, group, icon, portrait, override, n, first, second, *ids = p.read(
                    start + i * 100, "9I32H")
                check(n == first + second and n <= 32, f"Bad row counts in {page_id}/{tab}/{i}")
                check(max(icon, portrait) < len(images), "Invalid card image")
                check(all(x < len(actions) or x in headings for x in ids[:n]), "Unknown action ID")
                card = dict(name=p.text(title), description=p.text(desc), group=p.text(group),
                            icon=icon, portrait=portrait, texture=p.text(override),
                            primary=ids[:first], secondary=ids[first:n])
                if tab == "spellbook" and address in trees:
                    a, b, c = map(p.text, p.read(spells + i * 12, "3I"))
                    card.update(spell_body=a, cooldown=b, usage=c)
                cards.append(card)
    check(list(totals.values()) == [138, 161, 370, 247], "Unexpected card totals")
    print(f"{len(pages)} hub entries, {sum(totals.values())} cards, {len(actions)} actions, "
          f"{len(images)} image records")
    print(", ".join(f"{n} {tab}" for tab, n in totals.items()))
    return dict(build_sha256=MOD, pages=pages, actions=actions, headings=headings,
                images=images, textures=textures)


def big_directory(b, total):
    check(b[:4] == b"BIGF" and u32(b, 4) == total, "Expected a BIGF archive")
    count, end = struct.unpack_from(">II", b, 8)
    check(count <= 10000 and 16 <= end <= len(b), "Invalid directory")
    entries, cursor = {}, 16
    for _ in range(count):
        offset, size = struct.unpack_from(">II", b, cursor)
        key = norm(cstring(b, cursor + 8))
        cursor = b.index(0, cursor + 8) + 1
        check(cursor <= end <= offset and offset + size <= total, f"Bad entry {key}")
        check(key not in entries, f"Duplicate path {key}")
        entries[key] = (offset, size)
    return entries


def image_paths(path):
    """Read only the BIG directory, even when the image archive is inside a ZIP."""
    def read_directory(stream, size):
        header = stream.read(16)
        end = struct.unpack_from(">I", header, 12)[0]
        check(16 <= end <= min(1024 * 1024, size), "Invalid image BIG directory")
        return set(big_directory(header + stream.read(end - 16), size))

    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as z:
            matches = [f for f in z.infolist() if norm(f.filename).endswith("ennorath_interface_images.big")]
            check(len(matches) == 1, "Expected one Ennorath interface images BIG")
            with z.open(matches[0]) as stream:
                return read_directory(stream, matches[0].file_size)
    with path.open("rb") as stream:
        return read_directory(stream, path.stat().st_size)


def trace_button(movie, files):
    """Follow placements and action pointers in the two reference ENMenu6 layouts."""
    b, const, dat = (files[movie.lower() + ext] for ext in (".apt", ".const", ".dat"))
    root = u32(const, 20)
    check(u32(b, root) == 9, f"{movie}: invalid movie root")
    table = u32(b, root + 24)

    def character(index):
        check(index < u32(b, root + 20), "Invalid character index")
        return u32(b, table + 4 * index)

    def frame(sprite):
        count, array = struct.unpack_from("<II", b, u32(b, sprite + 12))
        check(count <= 4096, "Unexpected first frame size")
        return [u32(b, array + 4 * i) for i in range(count)]

    def string_at(pointer):
        return cstring(b, u32(b, pointer))

    def placements(items):
        return {u32(b, p + 8): p for p in items if u32(b, p) == 3}

    root_items = placements(frame(root))
    placement = root_items[276]
    check(string_at(placement + 52) == "ENMenu6" and u32(b, placement + 12) == 139,
          f"{movie}: expected ENMenu6 at depth 276, character 139")
    xy = struct.unpack_from("<ff", b, placement + 32)
    items = frame(character(139))
    layers = placements(items)
    check([u32(b, layers[d] + 12) for d in (1, 3, 5)] == [134, 138, 137] and
          string_at(layers[3] + 52) == "hi" and
          u32(b, placements(frame(character(138)))[1] + 12) == 135, "Unexpected button layers")
    btn = character(137)
    check(u32(b, btn) == 4 and struct.unpack_from("<II", b, u32(b, btn + 48)) == (8, 136),
          "Unexpected hit shape")
    count, ptr = struct.unpack_from("<II", b, btn + 52)
    check(count == 3, "Expected three button handlers")
    events = dict(struct.unpack_from("<II", b, ptr + 8 * i) for i in range(count))
    init = [u32(b, item + 4) for item in items if u32(b, item) == 1]

    def highlight(at, visible):
        return (string_at(at + 4) == "hi" and string_at(at + 12) == "_visible"
                and b[at + 16:at + 18] == (b"\x73\x4f" if visible else b"\x74\x4f"))

    check(len(init) == 1 and highlight(init[0], False) and b[init[0] + 18] == 7 and
          highlight(events[0x25], True) and highlight(events[0x112], False),
          "Unexpected initial or hover behavior")
    release = events[8]
    names = [string_at(release + off) for off in (20, 28, 36, 44, 52, 60, 68)]
    check(highlight(release, False) and names == [
        "_root", "SoloPane", "_visible", "ETWikipedia", "Options", "_root", "GameCode"
    ] and b[release + 40:release + 42] == b"\x74\x4f" and
          b[release + 56:release + 58] == b"\xb5\x02" and b[release + 72] == 0x5D,
          "Unexpected ENMenu6 release sequence")
    check([cstring(const, u32(const, 36 + i * 8)) for i in (40, 41, 46, 139)] ==
          ["CodePrefix", "::", "FSCommand:", "AptMainMenu"], "Unexpected root constants")
    check(b"RevealAllButtons\0" in b, "Missing menu return callback")
    mapping = {int(k): int(v) for k, v in re.findall(rb"(\d+)->(\d+)", dat)}
    art = []
    for shape in (134, 135):
        ru = files[f"{movie.lower()}_geometry/{shape}.ru"]
        tc = next((line for line in ru.splitlines() if line.startswith(b"s tc:")), None)
        check(tc is not None, f"Missing texture transform for shape {shape}")
        parts = tc.split(b":")
        tex = int(parts[5])
        art.append(f"{shape}.ru -> {tex} -> atlas {mapping[tex]}")
    print(f"{movie}: ENMenu6 @ {placement:#x} ({xy[0]:.1f}, {xy[1]:.3f}), sprite 139 / button 137")
    print(f"  release @ {release:#x}: _root.{names[6]}(\"{names[4]}\", \"{names[3]}\")")
    print("  " + ", ".join(art))


def trace_menus(p, apt_zip, wiki_paths, images):
    paths = set(wiki_paths)
    for movie, suffix in (("EnFront", "menuexport.big"), ("MainMenu", "mainmenu.big")):
        b = load(apt_zip, suffix)
        files = big_directory(b, len(b))
        paths.update(files)
        trace_button(movie, {k: b[start:start + size] for k, (start, size) in files.items()
                             if k.endswith((".apt", ".const", ".dat", ".ru"))})
    if images:
        paths.update(image_paths(images))
    pos = p.pos(0x026C5D00)
    geometry, textures, _ = p.raw[pos:pos + 128].split(b"\0", 2)
    check(len(geometry) == 82 and len(textures) == 7, "Unexpected loader checklist")
    required = {f"enfront.{ext}" for ext in ("apt", "const", "dat")}
    required.update(f"enfront_geometry/{n}.ru" for n in geometry)
    required.update(f"art/textures/apt_enfront_{n}.tga" for n in textures)
    missing = required - paths
    print(f"EnFront loader paths: {len(required) - len(missing)}/{len(required)}")
    if missing:
        print("  Missing: " + ", ".join(sorted(missing)))
    selected = ("EnFront" if not missing else "EnnoMenu" if "ennomenu.apt" in paths
                else "MainMenu" if "mainmenu.apt" in paths else "unresolved")
    print(f"Predicted movie for the supplied archive paths only: {selected}.apt")


def verify_big(path, catalog):
    b = load(path, ".big")
    entries = big_directory(b, len(b))
    geometry = (4, 6, 8, 11, 26, 29, 31, 33, 37, 44, 47, 49, 51, 53, 56, 59, 62, 89)
    required = {"ennomenu.apt", "ennomenu.const", "ennomenu.dat", "art/textures/apt_ennomenu_1.tga"}
    required.update(f"ennomenu_geometry/{i}.ru" for i in geometry)
    overrides = {norm(card["texture"]) for page in catalog["pages"].values()
                 for card in page["categories"]["spellbook"] if card["texture"]}
    paths = {norm(x) for x in catalog["textures"]} | overrides
    missing = (required | paths) - set(entries)
    check(not missing, "Absent from this BIG: " + ", ".join(sorted(missing)))
    start, size = entries["ennomenu.apt"]
    apt = b[start:start + size]
    check(b"$ETWikipedia\0" in apt and b"ETWikipedia\0" in apt and
          b"FSCommand:AptMainMenu::Options\0" in apt, "Missing APT wiki strings")
    exact = digest(b) == BIG
    if exact:
        label, command, argument = (cstring(apt, u32(apt, x)) for x in (0x140C4, 0x11EF8, 0x11EFC))
        check((label, command, argument) ==
              ("$ETWikipedia", "FSCommand:AptMainMenu::Options", "ETWikipedia"), "Bad APT link")
    for key in paths:
        off, size = entries[key]
        check(size >= 18, f"Truncated {key}")
        w, h, depth = struct.unpack_from("<HHB", b, off + 12)
        check(b[off + 2] in (2, 10) and 0 < min(w, h) <= max(w, h) <= 2048 and depth in (24, 32),
              f"Unexpected wiki TGA header in {key}")
    kind = "reference BIG and APT operands" if exact else "custom BIG, path/header/string checks only"
    print(f"{len(entries)} BIG entries, {len(paths)} wiki textures ({len(overrides)} overrides), {kind}")
    return set(entries)


def keys_for(p, catalog):
    # Collect table references, plus a small set of UI families used outside the card tables.
    raw = json.dumps(catalog)
    keys = set(re.findall(r'"((?:WIKI|OBJECT|CONTROLBAR):[^"]+)"', raw))
    keys.update(x.decode() for x in re.findall(
        rb'(?:WIKI:[A-Za-z]+|WIKI:Ennorath\.(?:Control|Spells)\.[A-Za-z]+|'
        rb'WIKI:Ennorath\.Control\.[A-Za-z]+\.[A-Za-z]+)(?=\x00)', p.raw))
    return sorted(keys | {"APT:ETWikipedia", "ENUI:Wiki"})


def scan_str(path, keys):
    raw = path.read_bytes()
    codec = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    text = raw.decode(codec)
    labels = re.findall(r"(?im)^[ \t]*((?:APT|ENUI|WIKI|CONTROLBAR|OBJECT):[^\s;\"]+)", text)
    counts = collections.Counter(x.lower() for x in labels)
    missing = [k for k in keys if k.lower() not in counts]
    duplicate = [k for k in keys if counts[k.lower()] > 1]
    print(f"Label scan: {len(missing)} candidates absent, {len(duplicate)} repeated")
    return {"absent.txt": missing, "repeated.txt": duplicate}


def show(catalog, ident):
    faction, tab, index = ident
    index = int(index)
    page = catalog["pages"].get(faction)
    check(page and tab in TABS, "Use a hub ID and a lowercase category, e.g. Men heroes 0")
    rows = page["categories"][tab]
    check(0 <= index < len(rows), f"No such slot. This list has {len(rows)} cards.")
    card = rows[index]
    print(json.dumps(card, indent=2))
    for role in ("icon", "portrait"):
        print(role, catalog["images"][card[role]])
    for idx in card["primary"] + card["secondary"]:
        if idx in catalog["headings"]:
            print(idx, catalog["headings"][idx])
            continue
        a = catalog["actions"][idx]
        icon = catalog["images"][a["image"]] if a["image"] is not None else "-"
        print(idx, a["command"], a["name"], icon)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path, help="Modified game.dat or Original.zip")
    parser.add_argument("--base", type=Path, help="Reference baseline game.dat or NewGameDat.zip")
    parser.add_argument("--big", type=Path, help="Wikipedia BIG or a ZIP with one BIG")
    parser.add_argument("--apt", type=Path, help="ZIP containing menuexport.big and mainmenu.big")
    parser.add_argument("--images", type=Path, help="Interface images BIG or merged ZIP (with --apt)")
    parser.add_argument("--card", nargs=3, metavar=("HUB", "TAB", "INDEX"))
    parser.add_argument("--strings", type=Path, help="Scan a UTF-8 or BOM-marked UTF-16 lotr.str")
    parser.add_argument("--out", type=Path, help="New directory for catalogue and key lists")
    a = parser.parse_args()
    try:
        p = Image(a.game, MOD)
        if a.base:
            q = Image(a.base, BASE)
            check(q.text(0xBFD52C) == "MainMenu.apt" and b"ETWikipedia" not in q.raw,
                  "Unexpected baseline menu")
            print("Baseline verified: MainMenu.apt")
        check_menu(p)
        catalog = catalogue(p)
        paths = verify_big(a.big, catalog) if a.big else set()
        if a.images and not a.apt:
            parser.error("--images requires --apt")
        if a.apt:
            trace_menus(p, a.apt, paths, a.images)
        if a.card:
            show(catalog, a.card)
        keys = keys_for(p, catalog)
        lists = {"keys.txt": keys}
        if a.strings:
            lists.update(scan_str(a.strings, keys))
        if a.out:
            a.out.mkdir(parents=True, exist_ok=False)
            (a.out / "catalog.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
            for name, items in lists.items():
                (a.out / name).write_text("".join(k + "\n" for k in items), encoding="utf-8")
            print(f"Wrote {a.out} with {len(keys)} candidate labels")
    except (KeyError, IndexError) as exc:
        parser.error(f"Reference movie layout or asset missing at {exc}")
    except (ValueError, OSError, RuntimeError, zipfile.BadZipFile, struct.error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
