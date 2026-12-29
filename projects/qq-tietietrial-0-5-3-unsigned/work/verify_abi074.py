"""Compare both plugin import maps with the supplied QQ executable."""
from pathlib import Path
import hashlib
import json
import struct
import lief
from metadata import Image

root = Path(__file__).resolve().parent

def linkage(image, expected):
    position = 32
    dependencies = []
    result = {}
    for command in image.flags:
        length = struct.unpack_from('<I', image.d, position + 4)[0]
        if command in (12, 0x80000018, 0x8000001f, 0x80000023):
            dependencies.append(image.d[position + 24:position + length].rstrip(bytes(1)).decode())
        elif command == 2:
            symbols, count, strings, size = struct.unpack_from('<4I', image.d, position + 8)
        elif command == 11:
            first, undefined_count = struct.unpack_from('<2I', image.d, position + 24)
        position += length
    for position in range(symbols + first * 16, symbols + (first + undefined_count) * 16, 16):
        offset, kind, section, description = struct.unpack_from('<IBBH', image.d, position)
        start = strings + offset
        name = image.d[start:image.d.find(bytes(1), start)].decode()
        ordinal = (description >> 8) - 1
        if name in expected and 0 <= ordinal < len(dependencies):
            result[name] = dependencies[ordinal]
    return result

reports = {}
for scheme, suffix in [('rootless', ''), ('roothide', '-roothide')]:
    path = root / 'release-0.7.4' / ('TieTieQQ' + suffix + '.dylib')
    binary = json.loads((root / 'v074' / ('binary' + suffix + '.json')).read_text(encoding='utf8'))
    expected = set(binary['imports'])
    checksum = hashlib.sha256(path.read_bytes()).hexdigest()
    assert checksum == binary['sha256']
    host = linkage(Image(root / 'samples' / 'QQ'), expected)
    plugin = linkage(Image(path), expected)
    assert host == plugin and set(plugin) == expected
    container = lief.MachO.parse(str(path))
    layout, reason = lief.MachO.check_layout(container.at(0))
    assert layout, reason
    reports[scheme] = dict(sha256=checksum, qq=host, plugin=plugin, layout=True)
    print(scheme, len(expected), 'matching system imports, Mach-O layout passed', checksum)

report = dict(reports['rootless'], rootHide=reports['roothide'], physicalDeviceVerified=False)
(root / 'abi074.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf8')
