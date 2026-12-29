from pathlib import Path
root=Path(__file__).resolve().parent
for file in [root/'v072/build.py',root/'v072/Panel.html',root/'v072/README.md',root/'v072/panel-test.cjs',
             root/'abi_check-072.py',root/'integrate_sample-072.py',root/'release-072.py',root/'guide072.html']:
    s=file.read_text(encoding='utf8').replace('0.7.1','0.7.2').replace('v071','v072').replace('abi071','abi072').replace('integration071','integration072').replace('guide071','guide072').replace('packaged-071','packaged-072')
    file.write_text(s,encoding='utf8')
