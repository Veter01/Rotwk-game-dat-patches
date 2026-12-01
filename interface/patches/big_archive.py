from dataclasses import dataclass
from struct import pack_into, unpack_from


@dataclass(frozen=True)
class BigEntry:
    header: int
    offset: int
    length: int


def big_index(blob):
    assert blob[:4] == b'BIGF' and unpack_from('<I', blob, 4)[0] == len(blob)
    count, data_start = unpack_from('>II', blob, 8)
    cursor = 16
    entries = {}
    for _ in range(count):
        offset, size = unpack_from('>II', blob, cursor)
        end = blob.index(0, cursor + 8)
        name = blob[cursor + 8:end].decode('ascii')
        assert name not in entries and offset >= data_start and offset + size <= len(blob)
        entries[name] = BigEntry(cursor, offset, size)
        cursor = end + 1
    assert cursor <= data_start
    return entries


def entry_data(blob, entry):
    return bytes(blob[entry.offset:entry.offset + entry.length])


def patch_big(blob, changes):
    before = big_index(blob)
    out = bytearray(blob)
    for name, data in changes.items():
        entry = before[name]
        if len(data) == entry.length:
            out[entry.offset:entry.offset + entry.length] = data
        else:
            pack_into('>II', out, entry.header, len(out), len(data))
            out.extend(data)
    pack_into('<I', out, 4, len(out))
    after = big_index(out)
    assert list(after) == list(before)
    modified = {name for name in before if entry_data(blob, before[name]) != entry_data(out, after[name])}
    assert modified == set(changes)
    return bytes(out)

