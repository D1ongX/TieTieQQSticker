"""Small UIKit view-tree double for the compiled host code in verify-arm64.py."""
import struct
from unicorn.arm64_const import UC_ARM64_REG_D0 as D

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
    'UIWindow':'UIView','UIButton':'UIControl','UIControl':'UIView','UIImageView':'UIView',
    'UITableView':'UIView','UICollectionView':'UIView','WKWebView':'UIView','UITextView':'UIView',
    PAD_BAR:BAR,BAR:'UIView',ICON:'UIView','QQInputbar':'UIView',
    GROUP:'AIOLib.AIOBaseChatViewController',C2C:'AIOLib.AIOBaseChatViewController',
    'AIOLib.AIOBaseChatViewController':'UIViewController',
    'QQGroupChatViewController':'QQBaseChatViewController','QQBaseChatViewController':'UIViewController',
    CONTAINER:'UIViewController',FLOW:'UIViewController',FACE:'UIViewController',PLUS:'UIViewController',
}

class UI:
    def __init__(self,vm,box,get):
        self.vm,self.box,self.get=vm,box,get
        self.enabled=False
        self.classes={};self.views={};self.controllers={};self.layers=set();self.window=0

    def cls(self,name):
        if name not in self.classes:self.classes[name]=self.box(('class',name))
        return self.classes[name]

    def view(self,typ='UIView',frame=(0,0,0,0),parent=0,**kwargs):
        o=self.box(('view',typ))
        node=dict(typ=typ,frame=frame,children=[],parent=0,owner=0,enabled=True,hidden=False,clips=False)
        node.update(kwargs);self.views[o]=node
        if parent:self.attach(o,parent)
        return o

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
        if isinstance(v,tuple) and v[0]=='class':
            typ=v[1]
            if typ=='UIButton' and sel=='initWithFrame:':return self.view(typ,self.numbers(4))
            if typ=='UIImage' and sel=='imageWithData:scale:':return 0
            if typ=='UIColor':return self.box(('color',sel))
        if o in self.layers:
            assert sel.startswith('set'),sel
            return 0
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
            return {'viewIfLoaded':node['view'],'parentViewController':node['parent'],
                    'presentedViewController':node.get('presented',0),'isBeingDismissed':0,
                    'isMovingFromParentViewController':0}[sel]
        if sel=='window':return self.window if self.descends(o,self.window) else 0
        if sel=='nextResponder':return node['owner'] or node['parent']
        if sel=='superview':return node['parent']
        if sel=='subviews':return self.box(node['children'][:])
        if sel=='controller':return node.get('controller',0)
        if sel=='respondsToSelector:':return 1
        if sel=='bounds':return self.return_numbers(0,0,*node['frame'][2:])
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
        if sel in ('stopLoading','endEditing:','addTarget:action:forControlEvents:') or sel.startswith('set'):return 0
        raise AssertionError((typ,sel))

def check_layouts(ui,run,syms,methods,state,host,alloc,q):
    ui.enabled=True
    tick=lambda:run(methods['tick'],host,0)
    live=lambda:bool(run(methods['live'],host,0))
    wall=ui.view
    def scene(w,h,split,tablet=True,legacy=False):
        ui.window=ui.view('UIWindow',(0,0,w,h),safe=(24,0,15,0))
        wrapper=wall('UIView',(0,0,w,h),ui.window)
        chat=ui.view('UIView',(split,24,w-split,h-24),wrapper,clips=True)
        owner=ui.controller('QQGroupChatViewController' if legacy else GROUP,chat)
        if split:wall('UIView',(0,0,split,h),wrapper)
        parent=wrapper if tablet else chat
        bar=ui.view('QQInputbar' if legacy else (PAD_BAR if tablet else BAR),
                    (split if tablet else 0,h-92-(0 if tablet else 24),w-split,72),parent,passthrough=tablet)
        if not legacy:flow=ui.controller(FLOW,bar,owner)
        else:ui.views[bar]['controller']=owner;flow=0
        input=ui.view('UITextView',(12,1,w-split-24,32),bar)
        state.update(usingPad=int(tablet),waitUntil=0.,bar=0,owner=0,button=0,modal=0,web=0,
                     outside=0,card=0,line=0,grip=0,keyboardY=0.,keyboardFrame=(0,0,0,0),
                     timestamp=0.,pinned=0,fx=1.,fy=1.)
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
    panel_chat=ui.controller(GROUP,chat)
    assert run(syms['_padOwner'],bar,ui.window)==panel_chat
    state['owner']=panel_chat
    assert live()
    other=wall('UIView',(375,24,459,1170),wrapper);ui.controller(C2C,other)
    assert not live()
    tick();assert state['button']==0

    _,chat,owner,bar,_,_=scene(1194,834,375,legacy=True)
    faces(bar,620,774,legacy=True)
    tick();check_button(1017,1127,797)
    veil=wall('UIView',(0,0,1194,834),ui.window)
    tick();assert state['button']==0

    _,chat,owner,bar,_,_=scene(393,852,0,tablet=False)
    faces(bar,280,351)
    tick();b=check_button(300,331,815)
    assert ui.views[b]['parent']==chat
    print('UIKit mock: linked and sibling iPad chat panes, landscape, portrait, occupied gap, legacy bar, keyboard, hidden modal, and original iPhone anchor.')
