"""Small UIKit view-tree double for the compiled host code in verify-arm64.py."""
import struct
from unicorn.arm64_const import UC_ARM64_REG_D0 as D
from unicorn.arm64_const import UC_ARM64_REG_PC as PC

GROUP='GroupAIOChat.GroupAIOChatViewController'
C2C='C2CAIOChat.C2CAIOChatViewController'
FLOW='NTAIOChat.NTAIOShortcutBarFlowLayoutViewController'
CONTAINER='AIOLib.AIOShortcutBarContainerViewController'
FACE='NTAIOChat.NTAIOShortcutBarItemEmotionViewController'
PLUS='NTAIOChat.NTAIOShortcutBarItemPlusViewController'
BAR='AIOLib.AIOShortcutBarBaseView'
PAD_BAR='NTAIOChat.NTAIOShortcutBarBaseView'
ICON='AIOLib.AIOShortcutBarItemIconView'

PARENTS={
    'QQSplitViewController':'QQViewController','QQViewController':'UIViewController','QQNavigationController':'UIViewController',
    'TTQQDiagnostics':'UIViewController','UIActivityViewController':'UIViewController','QUIListSingleLineCell':'UIView',
    'UIWindow':'UIView','UIButton':'UIControl','UIControl':'UIView','UIImageView':'UIView',
    'UITableView':'UIView','UICollectionView':'UIView','WKWebView':'UIView','UITextView':'UIView',
    PAD_BAR:BAR,BAR:'UIView',ICON:'UIView','QQInputbar':'UIView',
    GROUP:'NTAIOChat.NTAIOChatViewController',C2C:'NTAIOChat.NTAIOChatViewController',
    'NTAIOChat.NTAIOChatViewController':'NTBaseAIO.NTAIOChatBaseViewController',
    'NTBaseAIO.NTAIOChatBaseViewController':'AIOLib.AIOBaseChatViewController',
    'UIScrollView':'UIView',
    'AIOLib.AIOBaseChatViewController':'UIViewController',
    'QQGroupChatViewController':'QQBaseChatViewController','QQBaseChatViewController':'UIViewController',
    CONTAINER:'UIViewController',FLOW:'UIViewController',FACE:'UIViewController',PLUS:'UIViewController',
}

class UI:
    def __init__(self,vm,box,get):
        self.vm,self.box,self.get=vm,box,get
        self.enabled=False
        self.classes={};self.views={};self.controllers={};self.layers=set();self.window=0
        self.scenes={};self.foreground=[];self.legacy=[];self.app_state=0
        self.device_idiom=1;self.device_model='iPad';self.version='9.1.25';self.build='9.1.25.608'
        self.bundle_id='com.tencent.mqq';self.executable='QQ';self.launches=0
        self.application=self.box(('application','UIApplication'));self.device=self.box(('device','UIDevice'))
        self.bundle=self.box(('bundle','NSBundle'));self.notifications=self.box(('notifications','NSNotificationCenter'))
        self.suppress_tick=False;self.timer_active=False
        self.contexts={};self.html='';self.models={};self.native_methods={}

    def model(self,typ,**kwargs):
        o=self.box(('model',typ));self.models[o]=dict(typ=typ,**kwargs);return o

    def cls(self,name):
        if name not in self.classes:self.classes[name]=self.box(('class',name))
        return self.classes[name]

    def view(self,typ='UIView',frame=(0,0,0,0),parent=0,**kwargs):
        o=self.box(('view',typ))
        node=dict(typ=typ,frame=frame,children=[],parent=0,owner=0,enabled=True,hidden=False,clips=False)
        node.update(kwargs);self.views[o]=node
        if parent:self.attach(o,parent)
        return o

    def use_windows(self,windows,additional=None):
        self.foreground=[];self.legacy=windows[:]
        for group in [windows]+(additional or []):
            scene=self.box(('scene','UIWindowScene'))
            self.scenes[scene]=dict(windows=group[:],activation=0)
            self.foreground.append(scene)
            for w in group:self.views[w]['scene']=scene

    def window_of(self,o):
        while o:
            if self.views[o]['typ']=='UIWindow':return o
            o=self.views[o]['parent']
        return 0

    def attach(self,o,parent):
        v=self.views[o]
        if v['parent']:self.views[v['parent']]['children'].remove(o)
        v['parent']=parent
        if parent:self.views[parent]['children'].append(o)

    def controller(self,typ,v=0,parent=0,responds=True):
        o=self.box(('controller',typ))
        self.controllers[o]=dict(typ=typ,view=v,parent=parent)
        if v and responds:self.views[v]['owner']=o
        return o

    def descends(self,v,parent):
        while v:
            if v==parent:return True
            v=self.views[v]['parent']
        return False

    def origin(self,v):
        x=y=0
        while v:
            r=self.views[v]['frame'];x+=r[0];y+=r[1]
            v=self.views[v]['parent']
        return x,y

    def visible_frame(self,v):
        return (*self.origin(v),*self.views[v]['frame'][2:])

    def return_numbers(self,*nums):
        for i,n in enumerate(nums):self.vm.reg_write(D+i,struct.unpack('<Q',struct.pack('<d',n))[0])
        return 0

    def numbers(self,n):
        return tuple(struct.unpack('<d',struct.pack('<Q',self.vm.reg_read(D+i)))[0] for i in range(n))

    def hit(self,v,x,y):
        a=self.views[v];bx,by,w,h=self.visible_frame(v)
        if a['hidden'] or not a['enabled'] or not (bx<=x<bx+w and by<=y<by+h):return 0
        for u in reversed(a['children']):
            match=self.hit(u,x,y)
            if match:return match
        return 0 if a.get('passthrough') else v

    def dispatch(self,o,sel,a,b):
        v=self.get(o)
        if o==self.application:
            if sel=='applicationState':return self.app_state
            if sel=='connectedScenes':return self.box(('set',self.foreground[:]))
            if sel=='windows':return self.box(self.legacy[:])
            if sel=='keyWindow':return next((w for w in self.legacy if self.views[w].get('key')),0)
        if o==self.device:
            if sel=='userInterfaceIdiom':return self.device_idiom
            if sel=='model':return self.box(self.device_model)
            if sel=='systemVersion':return self.box('16.1.1')
        if o==self.bundle:
            if sel=='bundleIdentifier':return self.box(self.bundle_id)
            if sel=='objectForInfoDictionaryKey:':return self.box({'CFBundleVersion':self.build,'CFBundleShortVersionString':self.version,'CFBundleExecutable':self.executable}.get(self.get(a)))
        if o==self.notifications and sel=='addObserver:selector:name:object:':return 0
        if isinstance(v,tuple) and v[0]=='set' and sel=='allObjects':return self.box(v[1])
        if isinstance(v,tuple) and v[0]=='traits' and sel=='userInterfaceIdiom':return v[1]
        if isinstance(v,tuple) and v[0]=='gesture':
            if sel=='state':return v[1]
        if isinstance(v,tuple) and v[0]=='configuration' and sel=='userContentController':return self.box(('contentController','WKUserContentController'))
        if isinstance(v,tuple) and v[0]=='contentController' and sel=='addScriptMessageHandler:name:':return 0
        if o in self.contexts:
            if sel=='class':return self.cls('AIOChatParameter.AIOChatContext')
            if sel=='isKindOfClass:':return int(self.get(a)[1]=='AIOChatParameter.AIOChatContext')
            if sel=='respondsToSelector:':return 1
            if sel=='chatType':return 1
            if sel=='chatTitle':return self.box('Mock Chat')
        if o in self.scenes:
            node=self.scenes[o]
            if sel=='isKindOfClass:':return int(self.get(a)[1]=='UIWindowScene')
            if sel=='activationState':return node['activation']
            if sel=='windows':return self.box(node['windows'][:])
            if sel=='keyWindow':return next((w for w in node['windows'] if self.views[w].get('key')),0)
        if isinstance(v,tuple) and v[0]=='class':
            typ=v[1]
            if typ=='UIApplication' and sel=='sharedApplication':return self.application
            if typ=='UIDevice' and sel=='currentDevice':return self.device
            if typ=='NSBundle' and sel=='mainBundle':return self.bundle
            if typ=='NSNotificationCenter' and sel=='defaultCenter':return self.notifications
            if typ in ('UILongPressGestureRecognizer','UIPanGestureRecognizer') and sel=='initWithTarget:action:':return self.box(('gesture',1))
            if typ in ('UIView','UIControl') and sel=='new':return self.view(typ)
            if typ in ('UIButton','UITextView') and sel=='new':return self.view(typ)
            if typ=='TTQQDiagnostics' and sel=='new':return self.controller(typ)
            if typ=='UIActivityViewController' and sel=='initWithActivityItems:applicationActivities:':
                o=self.controller(typ);self.controllers[o]['items']=self.get(a);return o
            if typ=='QUIListSectionModel' and sel=='new':return self.model(typ,rows=self.box([]),tag=0)
            if typ=='QUILeftTextStyle' and sel=='styleWithTitle:':return self.model(typ,title=self.get(a))
            if typ=='QUIRightTextStyle' and sel=='styleWithDetailText:showRedPoint:showArrow:':return self.model(typ,title=self.get(a))
            if typ=='QUIListSingleLineConfig' and sel=='configWithLeftStyle:rightStyle:':return self.model(typ,left=a,right=b,tag=0)
            if typ.startswith('QUI') and sel=='respondsToSelector:':return 1
            if typ=='UIFont':return self.box(('font',sel))
            if typ=='UIPasteboard' and sel=='generalPasteboard':
                if not hasattr(self,'clipboard'):self.clipboard=self.model('pasteboard')
                return self.clipboard
            if typ=='WKWebViewConfiguration' and sel=='new':return self.box(('configuration',typ))
            if typ=='WKWebView' and sel=='initWithFrame:configuration:':return self.view(typ,self.numbers(4))
            if typ=='UIButton' and sel=='initWithFrame:':return self.view(typ,self.numbers(4))
            if typ=='UIImage' and sel=='imageWithData:scale:':return 0
            if typ=='UIColor':return self.box(('color',sel))
            if typ=='NSTimer' and sel=='scheduledTimerWithTimeInterval:repeats:block:':
                self.timer_active=True;return self.box(('timer','NSTimer'))
        if o in self.layers:
            assert sel.startswith('set'),sel
            return 0
        if o in self.models:
            node=self.models[o]
            if sel=='setItems:options:':node['items']=a;return 0
            if sel=='respondsToSelector:':return 1
            if sel=='rowModelArray':return node['rows']
            if sel=='tag':return node.get('tag',0)
            if sel.startswith('set'):
                key=sel[3].lower()+sel[4:-1];node['rows'if key=='rowModelArray'else key]=a;return 0
            raise AssertionError((node['typ'],sel))
        node=self.views.get(o) or self.controllers.get(o)
        if node is None:return None
        typ=node['typ']
        if sel=='class':return self.cls(typ)
        if sel=='isKindOfClass:':
            expected=self.get(a)[1]
            while typ:
                if typ==expected:return 1
                typ=PARENTS.get(typ)
            return 0
        if o in self.controllers:
            if sel=='respondsToSelector:':return 1
            if sel=='viewControllersDict':return self.box(node.get('split',{}))
            if typ=='TTQQDiagnostics':
                if sel in ('instructions','report','actions','data'):return node.get(sel,0)
                if sel.startswith('set'):
                    node[sel[3].lower()+sel[4:-1]]=a;return 0
                if sel in self.native_methods:self.vm.reg_write(PC,self.native_methods[sel]);return o
            if sel=='view':
                if not node['view']:node['view']=self.view('UIView',(0,0,640,700),owner=o)
                return node['view']
            if sel=='presentViewController:animated:completion:':
                node['presented']=a;self.controllers[a]['presenting']=o;return 0
            if sel=='dismissViewControllerAnimated:completion:':
                parent=node.get('presenting',0)
                if parent:self.controllers[parent]['presented']=0
                if node['view']:self.attach(node['view'],0)
                return 0
            if sel=='popoverPresentationController':
                if not node.get('popover'):node['popover']=self.model('popover')
                return node['popover']
            return {'viewIfLoaded':node['view'],'parentViewController':node['parent'],
                    'childViewControllers':self.box([c for c,n in self.controllers.items() if n['parent']==o]),
                    'presentedViewController':node.get('presented',0),'isBeingDismissed':0,
                    'isMovingFromParentViewController':0}[sel]
        if sel=='window':return self.window_of(o)
        if sel=='rootViewController':return node.get('root',0)
        if sel=='windowScene':return node.get('scene',0)
        if sel=='windowLevel':return self.return_numbers(node.get('level',0))
        if sel=='isKeyWindow':return int(node.get('key',False))
        if sel=='traitCollection':return self.box(('traits',node.get('idiom',self.device_idiom)))
        if sel=='nextResponder':return node['owner'] or node['parent']
        if sel=='superview':return node['parent']
        if sel=='subviews':return self.box(node['children'][:])
        if sel=='controller':return node.get('controller',0)
        if sel=='viewController':return node.get('controller',node.get('owner',0))
        if sel=='addTarget:action:forControlEvents:':node['target']=a;node['action']=b;return 0
        if sel=='text':return node.get('text',0)
        if sel=='setText:':node['text']=a;return 0
        if sel=='scrollView':
            if not node.get('scroll'):node['scroll']=self.view('UIScrollView')
            return node['scroll']
        if sel=='loadHTMLString:baseURL:':self.html=self.get(a);return 0
        if sel=='evaluateJavaScript:completionHandler:':return None
        if sel=='respondsToSelector:':return 1
        if sel=='bounds':return self.return_numbers(0,0,*node['frame'][2:])
        if sel=='frame':return self.return_numbers(*node['frame'])
        if sel=='safeAreaInsets':return self.return_numbers(*node.get('safe',(0,0,0,0)))
        if sel=='alpha':return self.return_numbers(1)
        if sel=='isHidden':return int(node['hidden'])
        if sel=='clipsToBounds':return int(node.get('clips',False))
        if sel=='isUserInteractionEnabled':return int(node['enabled'])
        if sel=='isDescendantOfView:':return int(self.descends(o,a))
        if sel=='accessibilityLabel':return self.box(node.get('label'))
        if sel=='hitTest:withEvent:':
            x,y=self.numbers(2);ax,ay=self.origin(o);return self.hit(o,x+ax,y+ay)
        if sel in ['convertRect:toView:','convertRect:fromView:']:
            x,y,w,h=self.numbers(4);ax,ay=self.origin(o);bx,by=self.origin(a)
            s=1 if sel.endswith('toView:') else -1
            return self.return_numbers(x+s*(ax-bx),y+s*(ay-by),w,h)
        if sel=='layer':
            layer=self.box(('layer','CALayer'));self.layers.add(layer);return layer
        if sel in ('addSubview:','bringSubviewToFront:'):self.attach(a,o);return 0
        if sel=='removeFromSuperview':self.attach(o,0);return 0
        if sel=='setFrame:':node['frame']=self.numbers(4);return 0
        if sel=='setHidden:':node['hidden']=bool(a);return 0
        if sel=='setUserInteractionEnabled:':node['enabled']=bool(a);return 0
        if sel in ('stopLoading','endEditing:','addTarget:action:forControlEvents:','addGestureRecognizer:') or sel.startswith('set'):return 0
        raise AssertionError((typ,sel))

def check_layouts(ui,run,syms,methods,state,host,alloc,q):
    ui.enabled=True
    tick=lambda:run(methods['tick'],host,0)
    live=lambda:bool(run(methods['live'],host,0))
    wall=ui.view
    def scene(w,h,split,tablet=True,legacy=False):
        run(syms['_ttHostChanged'],0,ui.box('fixture-reset'),1)
        ui.device_idiom=int(tablet);ui.device_model='iPad' if tablet else 'iPhone'
        ui.window=ui.view('UIWindow',(0,0,w,h),safe=(24,0,15,0),key=True)
        ui.use_windows([ui.window])
        wrapper=wall('UIView',(0,0,w,h),ui.window)
        root=ui.controller('UIViewController',wrapper);ui.views[ui.window]['root']=root
        chat=ui.view('UIView',(split,24,w-split,h-24),wrapper,clips=True)
        owner=ui.controller('QQGroupChatViewController' if legacy else GROUP,chat,root)
        if split:wall('UIView',(0,0,split,h),wrapper)
        parent=wrapper if tablet else chat
        bar=ui.view('QQInputbar' if legacy else (PAD_BAR if tablet else BAR),
                    (split if tablet else 0,h-92-(0 if tablet else 24),w-split,72),parent,passthrough=tablet)
        if not legacy:flow=ui.controller(FLOW,bar,owner)
        else:ui.views[bar]['controller']=owner;flow=0
        input=ui.view('UITextView',(12,1,w-split-24,32),bar)
        state.update(usingPad=int(tablet),waitUntil=0.,bar=0,owner=0,button=0,modal=0,web=0,
                     outside=0,card=0,line=0,grip=0,keyboardY=0.,keyboardFrame=(0,0,0,0),
                     timestamp=0.,pinned=0,fx=1.,fy=1.,entryWindow=0,fallback=0,supported=1)
        return wrapper,chat,owner,bar,flow,input

    def faces(bar,left,right,legacy=False,wide=False):
        result=[]
        for pos,typ in [(left,FACE),(right,PLUS)]:
            width=80 if wide else 40
            item=wall('UIButton' if legacy else ICON,(pos-width/2,32,width,46),bar)
            if not legacy:ui.controller(typ,item)
            wall('UIImageView',((width-22)/2,12,22,22),item)
            result.append(item)
        ui.views[bar].update(zip(('face','plus'),result))
        return result

    def check_button(lo,hi,y,inset=True):
        b=state['button'];assert b and not ui.views[b]['hidden'] and live()
        x,by,w,h=ui.visible_frame(b)
        assert lo<=x<=x+w<=hi and abs(by+h/2-y)<1,(lo,hi,y,ui.visible_frame(b))
        assert ui.hit(ui.window,x+w/2,by+h/2)==b
        return b

    # Corresponds to the supplied 977 x 691 split screenshot. The center of
    # the bar falls in a gap and the bar is a sibling of the chat view.
    wrapper,chat,owner,bar,flow,input=scene(977,691,305)
    face,plus=faces(bar,821-305,942-305,wide=True)
    assert ui.hit(ui.window,641,635)!=bar
    assert run(syms['_padOwner'],bar,ui.window)==owner
    tick();b=check_button(843,920,654)
    tick();assert check_button(843,920,654)==b
    assert ui.descends(ui.hit(ui.window,821,654),face) and ui.descends(ui.hit(ui.window,942,654),plus)
    assert ui.views[b]['parent']==ui.window

    # Check the compiled panel frame and a docked keyboard within that pane.
    outside=wall('UIControl',(0,0,0,0),ui.window);card=wall('UIView',(0,0,0,0),ui.window)
    grip=wall('UIView',(0,0,0,0),card);line=wall('UIView',(0,0,0,0),grip);web=wall('WKWebView',(0,0,0,0),card)
    state.update(outside=outside,card=card,grip=grip,line=line,web=web,keyboardFrame=(0,410,977,281))
    run(methods['layout'],host,0)
    x,y,width,height=ui.visible_frame(card)
    assert 305<=x and x+width<=977 and y+height<=405 and live(),ui.visible_frame(card)
    for o in (outside,card):ui.attach(o,0)
    state.update(outside=0,card=0,web=0,grip=0,line=0,keyboardFrame=(0,0,0,0))

    # Rotate to a full-width portrait chat while keeping the same toolbar and
    # button objects. A close pair moves the entry above the input bar.
    ui.views[ui.window]['frame']=ui.views[wrapper]['frame']=(0,0,834,1194)
    ui.views[chat]['frame']=(0,24,834,1170)
    ui.views[bar]['frame']=(0,1102,834,72)
    ui.views[input]['frame']=(12,1,810,32)
    ui.views[face]['frame']=(648,32,80,46);ui.views[plus]['frame']=(742,32,80,46)
    tick();assert check_button(710,760,1157)==b
    ui.views[face]['frame']=(690,32,80,46)
    tick();assert check_button(705,751,1078)==b

    # A known toolbar container can pass the exposure check via its icon,
    # even without the usual concrete bar subclass.
    ui.views[bar]['typ']='UIView';ui.controllers[flow]['typ']=CONTAINER
    assert live()

    # Without parent ownership, a well-aligned single pane may show the panel.
    # A wide chat host containing a pane must not displace the smaller pane.
    # Equal-sized competing chats remain ineligible.
    ui.controllers[flow]['parent']=0
    assert run(syms['_padOwner'],bar,ui.window)==owner
    assert live()
    ui.controllers[owner]['view']=wall('UIView',(0,24,834,1170),wrapper,clips=True)
    ui.views[ui.controllers[owner]['view']]['owner']=owner
    ui.views[chat]['owner']=0;ui.views[chat]['frame']=(375,24,459,1170);ui.attach(bar,wrapper)
    ui.attach(chat,wrapper);ui.attach(bar,wrapper)
    panel_chat=ui.controller(GROUP,chat)
    assert run(syms['_padOwner'],bar,ui.window)==panel_chat
    state['owner']=panel_chat
    assert live()
    other=wall('UIView',(375,24,459,1170),wrapper);ui.controller(C2C,other)
    tick();assert state['button'] and state['owner']!=panel_chat

    _,chat,owner,bar,_,_=scene(1194,834,375,legacy=True)
    faces(bar,620,774,legacy=True)
    tick();check_button(1017,1127,797)
    veil=wall('UIView',(0,0,1194,834),ui.window)
    tick();assert not state['button'] and ui.get(state['diagnosticStatus'])=='waiting-for-chat-selection'

    _,chat,owner,bar,_,_=scene(393,852,0,tablet=False)
    faces(bar,280,351)
    tick();b=check_button(300,331,815)
    assert ui.views[b]['parent']==chat
    print('UIKit mock: linked and sibling iPad chat panes, landscape, portrait, occupied gap, legacy bar, keyboard, covered toolbar fallback, and original iPhone anchor.')

    # Run window discovery in the compiled plugin, with no keyWindow hook.
    wrapper,chat,owner,bar,flow,_=scene(1194,834,375)
    faces(bar,620,774)
    content=ui.window;ui.views[content].update(key=False,level=.5)
    overlay=wall('UIWindow',(0,0,1194,834),key=True,level=1001)
    overlay_view=wall('UIView',(0,0,1194,834),overlay)
    ui.views[overlay]['root']=ui.controller('UIViewController',overlay_view)
    ui.use_windows([content,overlay]);tick()
    assert state['entryWindow']==content and state['button'] and state['bar']==bar
    assert not run(syms['_keyWindow'])

    # Two foreground scenes no longer make the tablet entry disappear.
    second=wall('UIWindow',(0,0,834,1194),key=True)
    second_view=wall('UIView',(0,0,834,1194),second)
    ui.views[second]['root']=ui.controller('UIViewController',second_view)
    ui.views[content].update(key=True,level=0)
    ui.use_windows([content],[[second]]);tick()
    assert state['entryWindow']==content and state['bar']==bar

    # The button remains usable when a known toolbar has an unknown owner.
    ui.controllers[owner]['typ']='UnknownPadChatController';tick()
    assert state['bar']==bar and state['owner']==0 and state['button'] and live()
    assert not run(methods['currentChat'],host,0)

    # An entirely unknown toolbar gets a visible, hittable library entry.
    ui.views[bar]['typ']='UnknownPadInputBar';tick()
    assert not state['button']
    run(syms['_ttHostChanged'],owner,ui.box('split-selected'),1);tick()
    assert state['fallback'] and state['bar']==0 and state['owner']==0
    b=state['button'];x,y,w,h=ui.visible_frame(b)
    assert ui.hit(content,x+w/2,y+h/2)==b and 0<=x<x+w<=1194 and 24<=y<y+h<=819
    assert not run(methods['currentChat'],host,0)
    run(methods['toggle'],host,0)
    assert state['web'] and state['card'] and live() and '贴贴 0.7.3' in ui.html
    card=ui.visible_frame(state['card'])
    assert 0<=card[0]<card[0]+card[2]<=1194 and 24<=card[1]<card[1]+card[3]<=819
    run(methods['close'],host,0)
    assert not state['web']

    # The bundled QQHookByX installs a userInterfaceIdiom replacement.
    # An iPad model must still select tablet layout if both the device
    # idiom and the window traits report phone, including before a window exists.
    wrapper,chat,owner,bar,flow,_=scene(1194,834,375)
    faces(bar,620,774);state['usingPad']=0
    ui.device_idiom=0;ui.device_model='iPad';ui.views[ui.window]['idiom']=0
    tick();assert state['usingPad'] and state['bar']==bar and state['button']
    assert run(syms['_padDevice'],0)

    # Detect tablet traits even if UIDevice reports a phone.
    wrapper,chat,owner,bar,flow,_=scene(834,1194,0)
    faces(bar,688,782);state['usingPad']=0
    ui.device_idiom=0;ui.device_model='iPhone';ui.views[ui.window]['idiom']=1
    tick();assert state['usingPad'] and state['bar']==bar

    # Controller containment reaches a toolbar under a list-like wrapper.
    ui.views[wrapper]['typ']='UICollectionView'
    ui.views[chat]['owner']=0
    tick();assert state['bar']==bar and state['owner']==owner
    PARENTS['DerivedGroupController']=GROUP
    ui.controllers[owner]['typ']='DerivedGroupController'
    tick();assert state['owner']==owner

    # Legacy app windows remain available without a UIWindowScene.
    ui.foreground=[];ui.views[ui.window]['scene']=0;tick()
    assert state['button'] and state['entryWindow']==ui.window
    ui.app_state=1;tick();assert not state['button']
    ui.app_state=0;ui.device_idiom=1;ui.device_model='iPad'
    tick();assert state['button']
    # A narrow multitasking pane can be covered almost entirely by our card.
    # The plugin's overlay must not make its own verified chat disappear.
    _,chat,owner,bar,_,_=scene(320,590,0)
    faces(bar,235,294);tick()
    ctx=ui.box(('context','AIOChatParameter.AIOChatContext'));ui.contexts[ctx]={}
    ui.controllers[owner]['ctx']=ctx
    run(methods['toggle'],host,0);assert state['web'] and state['pinned']==ctx
    tick();assert state['web'] and state['pinned']==ctx and state['owner']==owner
    run(methods['close'],host,0)
    print('iPad entry PASS: real compiled window selection, non-key content, nonzero level, multiple scenes, unknown owner/bar fallback, tablet traits, controller traversal, subclass and inactive cleanup.')
