from pathlib import Path
p=Path('work/v074/verify-arm64.py');t=p.read_text(encoding='utf8')
t=t.replace('from verify_settings import Runtime,check_settings','from verify_runtime import Runtime,check_runtime')
t=t.replace("lib=Path('TieTieQQ.dylib');raw=lib.read_bytes();", "lib=Path(os.environ.get('TIETIE_VERIFY_LIB','TieTieQQ.dylib'));raw=lib.read_bytes();")
t=t.replace("Path('binary.json').read_text()", "Path('binary-roothide.json' if 'roothide' in lib.name else 'binary.json').read_text()")
t='\n'.join(s for s in t.split('\n') if "syms['_OBJC_CLASS_$_TTQQDiagnostics']" not in s and 'ui.native_methods=' not in s)
t=t.replace("if b==1:assert f in (docs/'TieTieQQ-diagnostics.json',docs/'TieTieQQ-0.7.3-report.json')", "if b==1:raise AssertionError('Unexpected diagnostic log write')")
a=t.index("state['web']=web;sent.clear();run(methods['showDiagnostics']");b=t.index("capture['sha256']",a)
t=t[:a]+'''check_runtime(runtime,run,syms,methods,state,host,queue)
assert not any('diagnostics' in str(path).lower() or 'report.json' in str(path) for path in disk)
assert all(name not in methods for name in ['showDiagnostics','diagnosticData','persistDiagnostics:','entryLongPress:','copyDiagnostics','shareDiagnostics'])
assert not any(name.startswith('_OBJC_CLASS_$_TTQQDiagnostics') for name in syms)
print('Removal PASS: no diagnostics methods, native diagnostic class, log writes or settings hooks.')
''' +t[b:]
p.write_text(t,encoding='utf8')
p=Path('work/v074/verify_pad.py');t=p.read_text(encoding='utf8')
t=t.replace('tick();assert check_button(705,751,1078)==b',"tick();assert state['button']==b and ui.views[b]['hidden'];ui.views[face]['frame']=(648,32,80,46);tick()")
t=t.replace("tick();assert state['button'] and state['owner']!=panel_chat", "tick();assert not state['button']")
t=t.replace(" and ui.get(state['diagnosticStatus'])=='waiting-for-chat-selection'",'')
a=t.index('    # The button remains usable when a known toolbar has an unknown owner.')
b=t.index('    # The bundled QQHookByX',a)
t=t[:a]+'''    # Unknown owners and unrecognized bars never create a backup floating entry.
    ui.controllers[owner]['typ']='UnknownPadChatController';tick()
    assert not state['button'] and not run(methods['currentChat'],host,0)
    ui.views[bar]['typ']='UnknownPadInputBar';tick();assert not state['button']
    run(syms['_ttHostChanged'],owner,1);tick()
    assert not state['button'] and not state['web']
    print('No floating entry PASS: occupied gaps hide the button, unknown owner or toolbar creates no backup entry.')

''' +t[b:]
t=t.replace('faces(bar,235,294);tick()','faces(bar,210,294);tick()')
t=t.replace('covered toolbar fallback','covered toolbar cleanup').replace('unknown owner/bar fallback','unknown owner/bar cleanup')
t=t.replace('button objects. A close pair moves the entry above the input bar.','button objects. A close pair hides the entry without a floating fallback.')
p.write_text(t,encoding='utf8')
old=Path('work/v073/verify_settings.py').read_text(encoding='utf8')
runtime=old[:old.index('def check_settings(')]
Path('work/v074/verify_runtime.py').write_text(runtime,encoding='utf8')
print('Adapted compiled-code checks for removed diagnostics and floating backup.')
