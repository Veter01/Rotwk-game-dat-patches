import argparse
import base64
import hashlib
import json
from pathlib import Path
import struct
import zlib

BASE_SHA = "b70c58fd522efc81c3e25fed406f8b6d1c7a4158688e6fa501115b4236d81ed0"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def align(size, alignment):
    return ((size + alignment - 1) // alignment) * alignment


def read_manifest(path):
    encoded = path.read_text(encoding="utf-8")
    _, embedded, appendix = encoded.partition("\n## Patch data\n")
    if embedded:
        _, fence, block = appendix.partition("```text\n")
        if fence:
            encoded = block.partition("```")[0]
        else:
            encoded = path.with_name("patch-data.b64").read_text(encoding="utf-8")
    compressed = base64.b64decode("".join(encoded.split()), validate=True)
    return json.loads(zlib.decompress(compressed))


def resolve_groups(groups, requested):
    selected = set(groups if requested == ["all"] else requested)
    pending = list(selected)
    while pending:
        name = pending.pop()
        if name not in groups:
            raise ValueError(f"Unknown patch bundle: {name}")
        for dependency in groups[name]["requires"]:
            if dependency not in selected:
                selected.add(dependency)
                pending.append(dependency)
    return selected


def build(source, manifest, requested):
    if sha256(source) != BASE_SHA:
        raise ValueError("game.dat SHA-256 differs from the documented Original build")

    selected = resolve_groups(manifest["groups"], requested)
    ranges = {}
    section_names = set()
    for name in selected:
        group = manifest["groups"][name]
        ranges.update(group["ranges"])
        section_names.update(group["sections"])

    result = bytearray(source)
    for offset_hex, (before_hex, after_hex) in sorted(ranges.items()):
        offset = int(offset_hex, 16)
        before = bytes.fromhex(before_hex)
        after = bytes.fromhex(after_hex)
        if len(before) != len(after) or result[offset:offset + len(before)] != before:
            raise ValueError(f"Original bytes differ at file offset 0x{offset:08X}")
        result[offset:offset + len(after)] = after

    if section_names:
        append_sections(result, manifest["sections"], section_names)
    return result, selected, len(ranges)


def append_sections(result, sections, selected):
    def get(fmt, offset):
        return struct.unpack_from("<" + fmt, result, offset)[0]

    def put(fmt, offset, value):
        struct.pack_into("<" + fmt, result, offset, value)

    pe = get("I", 0x3C)
    optional = pe + 24
    section_table = optional + get("H", pe + 20)
    count = get("H", pe + 6)
    if get("H", optional) != 0x10B:
        raise ValueError("Expected a PE32 executable")
    section_alignment = get("I", optional + 32)
    file_alignment = get("I", optional + 36)
    old_image_size = get("I", optional + 56)
    code_size = get("I", optional + 4)
    data_size = get("I", optional + 8)
    if section_table + 40 * (count + len(selected)) > get("I", optional + 60):
        raise ValueError("No room in the PE headers for the section table")

    image_end = old_image_size
    for name in sorted(selected, key=lambda name: sections[name][0]):
        rva, virtual_size, flags, raw_size, encoded = sections[name]
        payload = base64.b64decode(encoded, validate=True)
        if len(payload) != raw_size or rva < image_end or rva % section_alignment:
            raise ValueError(f"Invalid layout for section {name}")
        raw_offset = align(len(result), file_alignment)
        result.extend(bytes(raw_offset - len(result)))
        result.extend(payload)
        struct.pack_into(
            "<8sIIIIIIHHI",
            result,
            section_table + 40 * count,
            name.encode("ascii"),
            virtual_size,
            rva,
            raw_size,
            raw_offset,
            0,
            0,
            0,
            0,
            flags,
        )
        count += 1
        code_size += raw_size if flags & 0x20 else 0
        data_size += raw_size if flags & 0x40 else 0
        image_end = align(rva + max(virtual_size, raw_size), section_alignment)

    put("H", pe + 6, count)
    put("I", optional + 4, code_size)
    put("I", optional + 8, data_size)
    put("I", optional + 56, image_end)
    put("I", optional + 64, 0)
    put("Q", optional + 96 + 4 * 8, 0)


def main():
    parser = argparse.ArgumentParser(description="Build a ROTWK patch from an exact Original game.dat")
    parser.add_argument("original", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("bundles", nargs="+")
    parser.add_argument("--readme", type=Path, help="read patch data from a README.md")
    args = parser.parse_args()
    try:
        data_path = args.readme or Path(__file__).with_name("patch-data.b64")
        manifest = read_manifest(data_path)
        image, selected, count = build(args.original.read_bytes(), manifest, args.bundles)
        with args.output.open("xb") as stream:
            stream.write(image)
    except (OSError, ValueError, IndexError, KeyError, zlib.error) as error:
        parser.exit(1, f"{error}\n")
    print(f"Bundles: {', '.join(sorted(selected))}")
    print(f"Patched byte ranges: {count}")
    print(f"SHA-256: {sha256(image)}")


if __name__ == "__main__":
    main()
