from pathlib import Path
import copy
import hashlib
import json
import plistlib
import shutil
import zipfile

root = Path(__file__).resolve().parent.parent
directory = root / 'work' / 'release-0.7.4'
source = directory / 'QQ-9.1.25.607-TieTie-0.7.4-needs-signing.ipa'
target = directory / 'QQ-9.1.25.607-TieTie-0.7.4-com.tencent.mqq.9125test-needs-signing.ipa'
temporary = root / 'work' / 'bundle074-9125test.tmp.ipa'
old_id = 'com.tencent.mqq'
new_id = 'com.tencent.mqq.9125test'
main_plist = 'Payload/QQ.app/Info.plist'
original_hash = json.loads((root / 'work' / 'integration074.json').read_text(encoding='utf8'))['sha256']

def digest_stream(stream):
    result = hashlib.sha256()
    while chunk := stream.read(2**20):
        result.update(chunk)
    return result.hexdigest()

def digest_file(path):
    with path.open('rb') as stream:
        return digest_stream(stream)

assert digest_file(source) == original_hash
assert not target.exists(), 'The output already exists. Preserve it before rerunning.'
changes = {}
with zipfile.ZipFile(source, 'r') as archive:
    assert len(set(archive.namelist())) == len(archive.infolist()) == 13127
    for item in archive.infolist():
        name = item.filename
        if name != main_plist and not name.endswith('.appex/Info.plist'):
            continue
        original = archive.read(item)
        values = plistlib.loads(original)
        identifier = values['CFBundleIdentifier']
        if name == main_plist:
            assert identifier == old_id
            updated = new_id
        else:
            assert identifier.startswith(old_id + '.')
            updated = new_id + identifier[len(old_id):]
        values['CFBundleIdentifier'] = updated
        fmt = plistlib.FMT_BINARY if original.startswith(b'bplist00') else plistlib.FMT_XML
        modified = plistlib.dumps(values, fmt=fmt, sort_keys=False)
        assert plistlib.loads(modified) == {**plistlib.loads(original), 'CFBundleIdentifier': updated}
        changes[name] = {'before': identifier, 'after': updated, 'bytes': modified}
    assert len(changes) == 6
    print('Updating the application identifier and five extension identifiers.', flush=True)
    with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=4) as output:
        output.comment = archive.comment
        for item in archive.infolist():
            info = copy.copy(item)
            info._compresslevel = 4
            if item.filename in changes:
                output.writestr(info, changes[item.filename]['bytes'])
            else:
                with archive.open(item, 'r') as input_file, output.open(info, 'w') as output_file:
                    shutil.copyfileobj(input_file, output_file, 2**20)

print('Checking all entries and preserving executable, plugin and resource content.', flush=True)
with zipfile.ZipFile(source) as original, zipfile.ZipFile(temporary) as modified:
    assert modified.namelist() == original.namelist()
    assert modified.testzip() is None
    assert modified.comment == original.comment
    for item in original.infolist():
        name = item.filename
        new_item = modified.getinfo(name)
        assert new_item.external_attr == item.external_attr
        assert new_item.date_time == item.date_time
        if name in changes:
            before = plistlib.loads(original.read(item))
            after = plistlib.loads(modified.read(name))
            assert after.pop('CFBundleIdentifier') == changes[name]['after']
            before.pop('CFBundleIdentifier')
            assert before == after
        else:
            assert new_item.CRC == item.CRC and new_item.file_size == item.file_size
            with original.open(item) as before, modified.open(name) as after:
                assert digest_stream(before) == digest_stream(after), name
    assert plistlib.loads(modified.read(main_plist))['CFBundleIdentifier'] == new_id
    for name in ['Payload/QQ.app/QQ', 'Payload/QQ.app/QQHookByX.dylib', 'Payload/QQ.app/Frameworks/TieTieQQ.dylib']:
        assert modified.getinfo(name).external_attr >> 16 & 0o111

assert digest_file(source) == original_hash
checksum = digest_file(temporary)
temporary.replace(target)
sidecar = target.with_suffix('.ipa.sha256')
sidecar.write_text(checksum + '  ' + target.name + chr(10), encoding='utf-8')
report = {
    'source': str(source),
    'sourceSHA256': original_hash,
    'output': str(target),
    'sha256': checksum,
    'changedFiles': {name: {key: value for key, value in details.items() if key != 'bytes'} for name, details in changes.items()},
    'unchangedFilesVerifiedBySHA256': 13127 - len(changes),
    'requiresResigning': True,
    'physicalDeviceVerified': False,
}
(root / 'work' / 'bundle074-9125test.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + chr(10), encoding='utf-8')
print('PASS. Only six CFBundleIdentifier values changed. All other file contents match.', flush=True)
print(target, target.stat().st_size, checksum, sep=chr(10))
