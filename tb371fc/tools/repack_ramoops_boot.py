#!/usr/bin/env python3
"""Reproduce the tested TB371FC R8 v5 ramoops boot image."""
import argparse
from hashlib import sha256
from pathlib import Path
import runpy
import struct

BASE_SHA = '6bec20e4f3ca4ae2dc2d47ed2a55f1f873f6d1f689ccda8ca13ce6081896af64'
RESULT_SHA = 'db3866e08bb3c1fc787819e4582a2dd0f588dcbf86641d26bff3aa2b88e05f97'

old_path = '/reserved-memory/ramoops@27e000000'
new_name = b'ramoops@aee00000\0'
new_path = '/reserved-memory/' + new_name[:-1].decode()
addr = 0xaee00000
room = 0x200000
magic = b'\xd0\x0d\xfe\xed'

def lookup(raw):
    _, size, pos, strings, _, _, _, _, names_size, struct_size = struct.unpack_from('>10I', raw)
    end = pos + struct_size
    stack = []
    found = {}
    while pos < end:
        offset = pos
        token, = struct.unpack_from('>I', raw, pos)
        pos += 4
        if token == 1:
            stop = raw.index(0, pos)
            stack.append(raw[pos:stop].decode())
            found['/'.join(stack) or '/'] = (offset, {})
            pos = (stop + 4) & ~3
        elif token == 2:
            stack.pop()
        elif token == 3:
            length, index = struct.unpack_from('>2I',raw,pos)
            pos += 8
            prop = raw[strings + index:raw.index(0, strings+index)]
            found['/'.join(stack) or '/'][1][prop] = (index, raw[pos:pos+length])
            pos = (pos+length+3) & ~3
        elif token == 9:
            assert pos == end and not stack
            break
        else:
            assert token == 4
    return found

def pad(value):
    return value.ljust((len(value)+3)&~3,b'\0')

def properties_only(entries):
    return {name: props for name, (_, props) in entries.items()}

def patch(blob):
    _, total, struct_off, strings_off, _, _, _, _, strings_len, struct_len = struct.unpack_from('>10I',blob)
    before=lookup(blob)
    assert new_path not in before
    root=before['/reserved-memory'][1]
    assert root[b'#address-cells'][1] == root[b'#size-cells'][1] == struct.pack('>I',2)
    old_offset, old=before[old_path]
    assert old[b'compatible'][1] == b'ramoops\0'
    assert old[b'reg'][1] == struct.pack('>QQ',0x27e000000,room)
    for name, (_, props) in before.items():
        if name.startswith('/reserved-memory/') and name.count('/') == 2 and b'reg' in props:
            for start, length in struct.iter_unpack('>QQ',props[b'reg'][1]):
                assert not (start<addr+room and addr<start+length),name
    # The original reservation remains intact but no longer binds ramoops.
    # Remove its compatible token, then insert a new sibling with the same properties.
    old_tag=struct.pack('>III',3,8,old[b'compatible'][0])+b'ramoops\0'
    prop_start=blob.index(old_tag,old_offset)
    assert prop_start<strings_off
    new=struct.pack('>I',1)+pad(new_name)
    for key,(index,value) in old.items():
        if key==b'reg':
            value=struct.pack('>QQ',addr,room)
        new+=struct.pack('>III',3,len(value),index)+pad(value)
    new+=struct.pack('>I',2)
    out=bytearray(blob[:old_offset]+new+blob[old_offset:prop_start]+blob[prop_start+len(old_tag):])
    delta=len(new)-len(old_tag)
    for offset, value in ((4,total+delta),(12,strings_off+delta),(36,struct_len+delta)):
        struct.pack_into('>I',out,offset,value)
    after=properties_only(lookup(bytes(out)))
    moved=after.pop(new_path)
    assert moved[b'reg'][1] == struct.pack('>QQ',addr,room)
    assert all(value==moved[key] for key,value in old.items() if key!=b'reg')
    expected=properties_only(before)
    del expected[old_path][b'compatible']
    assert after==expected
    return bytes(out)


def warm_reboot(blob):
    _, total, _, strings, _, _, _, _, strings_len, struct_len = struct.unpack_from('>10I', blob)
    assert strings + strings_len == total
    path = '/soc/restart@c264000'
    key = b'qcom,force-warm-reboot'
    before = lookup(blob)
    offset, props = before[path]
    assert props[b'compatible'][1] == b'qcom,pshold\0'
    assert key not in props
    insert = offset + 4 + len(pad(path.rsplit('/', 1)[1].encode() + b'\0'))
    token = struct.pack('>III', 3, 0, strings_len)
    names = pad(key + b'\0')
    out = bytearray(blob[:insert] + token + blob[insert:] + names)
    for field, value in (
        (4, len(out)),
        (12, strings + len(token)),
        (32, strings_len + len(names)),
        (36, struct_len + len(token)),
    ):
        struct.pack_into('>I', out, field, value)
    after = properties_only(lookup(bytes(out)))
    assert after[path].pop(key)[1] == b''
    assert after == properties_only(before)
    return bytes(out)


def repack(boot):
    if sha256(boot).hexdigest() != BASE_SHA:
        raise ValueError('Expected the official TB371FC R8 v5 boot image')
    patch_binding = runpy.run_path(
        str(Path(__file__).resolve().parents[1] / 'scripts' / 'p53-dtbfix.py')
    )['patch_dtb']
    off = 51867648
    size, = struct.unpack_from('<I', boot, 1648)
    table = boot[off:off + size]
    result = bytearray()
    cursor = 0
    for _ in range(3):
        start = table.index(magic, cursor)
        assert not any(table[cursor:start])
        result += table[cursor:start]
        total, = struct.unpack_from('>I', table, start + 4)
        result += patch(warm_reboot(patch_binding(table[start:start + total])))
        cursor = start + total
    assert not any(table[cursor:]) and not any(boot[off + size:])
    result += table[cursor:]
    final = bytearray(boot)
    struct.pack_into('<I', final, 1648, len(result))
    final[off:off + len(result)] = result
    assert len(final) == len(boot)
    assert sha256(final).hexdigest() == RESULT_SHA
    return final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('v5_boot', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_bytes(repack(args.v5_boot.read_bytes()))
    print(f'{RESULT_SHA}  {args.output}')


if __name__ == '__main__':
    main()
