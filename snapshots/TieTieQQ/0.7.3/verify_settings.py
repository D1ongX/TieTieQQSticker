"""Runtime and QQ settings model doubles for compiled ARM64 integration checks."""
import struct
import json
from pathlib import Path
from unicorn.arm64_const import UC_ARM64_REG_PC as PC

class Runtime:
    def __init__(self,vm,ui,box,get,buf,q,put,cstr,imports):
        self.vm,self.ui,self.box,self.get,self.buf,self.q,self.put,self.cstr,self.imports=vm,ui,box,get,buf,q,put,cstr,imports
        self.methods={};self.original={};self.impl={};self.original_calls=[];self.results={}
        self.hardware='unknown';self.super_calls=[]

    def handle(self,name,r):
        if name=='_sysctlbyname':
            assert self.cstr(r[0])=='hw.machine';data=self.hardware.encode()+bytes(1)
            self.vm.mem_write(r[1],data);self.put(r[2],len(data));return True,0
        if name=='_NSStringFromSelector':return True,self.box(self.cstr(r[0]))
        if name=='_class_getInstanceMethod':
            if not r[0]:return True,0
            key=(self.get(r[0])[1],self.cstr(r[1]))
            if key not in self.methods:
                self.methods[key]=self.box(('method',key))
                address=0x100000+4*len(self.imports);self.imports[address]='_testoriginal:'+str(len(self.original))
                self.original[address]=key;self.vm.mem_write(address,bytes.fromhex('c0035fd6'));self.impl[key]=address
            return True,self.methods[key]
        if name=='_method_getImplementation':return True,self.impl[self.get(r[0])[1]]
        if name=='_method_getTypeEncoding':return True,self.buf(b'@16@0:8'+bytes(1))
        if name=='_class_addMethod':return True,0
        if name=='_method_setImplementation':
            key=self.get(r[0])[1];old=self.impl[key];self.impl[key]=r[1];return True,old
        if name.startswith('_testoriginal:'):
            key=self.original[next(k for k,v in self.imports.items()if v==name)]
            self.original_calls.append((key,tuple(r)))
            return True,self.results.get(key,0)
        if name=='_objc_msgSendSuper2':self.super_calls.append(self.cstr(r[1]));return True,0
        return False,0

def check_settings(runtime,run,syms,methods,state,host,queue):
    ui=runtime.ui;box,get,put,q=runtime.box,runtime.get,runtime.put,runtime.q
    def call_hook(key,*args):return run(runtime.impl[key],host,runtime.buf(key[1].encode()+bytes(1)),*args)
    keys=[('QQAuxiliaryFeatureSettingsProcessor','setUpFeatureSettingsSectionData'),
          ('NTQQGeneralSettingsAuxiliaryFunctionProcessor','setupAuxiliaryFunctionSectionModel')]
    callbacks=[]
    for key in keys:
        old=ui.model('existing-row',tag=41);section=ui.model('QUIListSectionModel',rows=box([old]),tag=7)
        runtime.results[key]=section
        assert call_hook(key)==section
        rows=get(ui.models[section]['rows']);assert len(rows)==2 and rows[0]==old
        row=rows[1];assert ui.models[row]['tag']==0x54544447
        assert ui.models[ui.models[row]['left']]['title']=='贴贴诊断'
        assert '0.7.3' in ui.models[ui.models[row]['right']]['title']
        callbacks.append(ui.models[row]['didSelectBlock'])
        assert call_hook(key)==section and len(get(ui.models[section]['rows']))==2
    key=('QQSettingsViewProvider','setupDataSource')
    old_sections=box([section]);runtime.results[key]=old_sections;new_sections=call_hook(key)
    assert len(get(old_sections))==1 and len(get(new_sections))==2
    runtime.results[key]=new_sections;assert call_hook(key)==new_sections
    assert all(c[0] in runtime.results for c in runtime.original_calls)
    print('Settings entry PASS: both QQ auxiliary model factories and main settings, original rows preserved, duplicate refresh avoided, callbacks installed.')

    # Start with the iPad conversation list, without an instantiated chat page.
    put(syms['_ttInstance'],host);state.update(io=queue,modal=0,web=0)
    run(methods['detach'],host,0)
    ui.window=ui.view('UIWindow',(0,0,1194,834),safe=(24,0,15,0),key=True)
    root_view=ui.view('UIView',(0,0,1194,834),ui.window)
    root=ui.controller('QQSplitViewController',root_view);ui.views[ui.window]['root']=root;ui.use_windows([ui.window])
    ui.view('UITableView',(0,0,375,834),root_view)
    run(syms['_ttHostChanged'],0,box('fixture-reset'),1)
    assert not state['button'] and get(state['diagnosticStatus'])=='waiting-for-chat-selection'
    cell=ui.view('QUIListSingleLineCell',(390,80,650,44),root_view,controller=root)
    def open_page():
        cb=callbacks[0];run(q(cb+16),cb,cell,0)
        page=ui.controllers[root]['presented'];assert ui.controllers[page]['typ']=='TTQQDiagnostics'
        run(ui.native_methods['viewDidLoad'],page,0)
        view=ui.controllers[page]['view'];ui.attach(view,ui.window)
        run(ui.native_methods['viewDidLayoutSubviews'],page,0)
        return page
    page=open_page()
    assert not state['button'] and len(get(ui.controllers[page]['actions']))==5
    run(ui.native_methods['startRecording'],page,0)
    run(ui.native_methods['dismissReport'],page,0)
    assert not ui.controllers[root]['presented']

    # The selection target is installed lazily and is absent from root.childViewControllers.
    nav_view=ui.view('UIView',(375,24,819,810))
    nav=ui.controller('QQNavigationController',nav_view)
    chat=ui.view('UIView',(0,0,819,810),nav_view)
    owner=ui.controller('GroupAIOChat.GroupAIOChatViewController',chat,nav)
    wrapper=ui.view('UICollectionView',(0,0,819,810),chat)
    bar=ui.view('NTAIOChat.NTAIOShortcutBarBaseView',(0,718,819,72),wrapper,passthrough=True)
    ui.controller('NTAIOChat.NTAIOShortcutBarFlowLayoutViewController',bar,owner)
    icon_views=[]
    for x,typ in [(620,'NTAIOChat.NTAIOShortcutBarItemEmotionViewController'),(774,'NTAIOChat.NTAIOShortcutBarItemPlusViewController')]:
        view=ui.view('AIOLib.AIOShortcutBarItemIconView',(x-20,32,40,46),bar)
        ui.controller(typ,view);ui.view('UIImageView',(9,12,22,22),view);icon_views.append(view)
    show_key=('QQSplitViewController','showViewController:forDisplayMode:animated:')
    call_hook(show_key,nav,2,1)
    assert not state['button'] and get(state['diagnosticStatus'])=='waiting-for-selected-chat'
    assert runtime.original_calls[-1][0]==show_key and runtime.original_calls[-1][1][2:5]==(nav,2,1)
    ui.attach(nav_view,root_view);run(methods['tick'],host,0)
    assert state['button'] and state['bar']==bar and state['owner']==owner
    before=ui.visible_frame(state['button'])
    assert 375<=before[0]<before[0]+before[2]<=1194
    assert ui.hit(ui.window,before[0]+before[2]/2,before[1]+before[3]/2)==state['button']
    ui.views[ui.window]['frame']=(0,0,834,1194);ui.views[root_view]['frame']=(0,0,834,1194)
    ui.views[nav_view]['frame']=(0,24,834,1170);ui.views[chat]['frame']=(0,0,834,1170)
    ui.views[wrapper]['frame']=(0,0,834,1170);ui.views[bar]['frame']=(0,1078,834,72)
    for view,x in zip(icon_views,[688,782]):ui.views[view]['frame']=(x-20,32,40,46)
    run(methods['tick'],host,0);after=ui.visible_frame(state['button'])
    assert after!=before and 0<=after[0]<after[0]+after[2]<=834 and after[1]>1000
    print('Lazy iPad selection PASS: no chat at launch, real split hook preserves arguments, detached target waits, selected controller traversal reaches a nested toolbar, portrait relocation.')
    ui.controllers[root]['split']={'2':nav}
    run(syms['_ttHostChanged'],0,box('restored-split'),1)
    assert state['bar']==bar and state['owner']==owner and state['button']
    print('Restored split PASS: QQ viewControllersDict exposes the active pane without an observed selection hook or standard root containment.')

    # Native diagnostics remains usable after returning to settings, including file export.
    page=open_page();run(ui.native_methods['refresh'],page,0)
    for width,height in [(393,852),(834,1194),(1194,834)]:
        ui.views[ui.controllers[page]['view']]['frame']=(0,0,width,height)
        run(ui.native_methods['viewDidLayoutSubviews'],page,0)
        for action in get(ui.controllers[page]['actions']):
            x,y,w,h=ui.views[action]['frame'];assert 0<=x<x+w<=width and 0<=y<y+h<=height
    report=json.loads(get(ui.controllers[page]['data']))
    assert report['loaded'] and report['plugin']=='0.7.3'
    assert any(e['event']=='recording-started'for e in report['events'])
    assert any(e['event']=='split-selected'for e in report['events'])
    widths={w['frame'][2]for snap in report['snapshots']for w in snap['windows']}
    assert {1194,834}<=widths
    assert all(h['installed']for h in report['hooks'])
    run(ui.native_methods['copyReport'],page,0)
    copied=get(ui.models[ui.clipboard]['items']);assert copied
    export_button=get(ui.controllers[page]['actions'])[3]
    run(ui.native_methods['exportReport:'],page,0,export_button)
    share=ui.controllers[page]['presented'];assert ui.controllers[share]['typ']=='UIActivityViewController'
    popover=ui.models[ui.controllers[share]['popover']];assert popover['sourceView']==export_button
    Path('native-diagnostics.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    assert all(s not in json.dumps(report,ensure_ascii=False)for s in ['Mock Chat','peerUid','peerUin','00 传图测试'])
    print('Native diagnostics PASS: opens without a chat entry, record/close/reopen, settings and selection hooks, landscape and portrait history, clipboard copy, anchored iPad JSON export.')
    # Hardware identity remains useful when the host changes all UIKit type hints.
    runtime.hardware='iPad14,3';put(syms['_ttHardware.value'],0)
    ui.device_idiom=0;ui.device_model='iPhone';ui.views[ui.window]['idiom']=0
    assert run(syms['_padDevice'],0)
    print('Hardware detection PASS: hw.machine selects iPad despite phone idiom, model and window traits.')
