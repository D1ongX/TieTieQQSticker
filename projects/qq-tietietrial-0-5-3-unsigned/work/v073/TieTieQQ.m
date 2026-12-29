#if __has_include(<UIKit/UIKit.h>)
#import <UIKit/UIKit.h>
#import <WebKit/WebKit.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>
#import <objc/runtime.h>
#else
#import "Compat.h"
#endif
_Static_assert(sizeof(void *)==8,"arm64 only");
#import "Assets.inc"
#import "Library.inc"
#import "Host.inc"
#import "Runtime.inc"
#import "PadHost.inc"
#import "PadWindow.inc"
#import "Diagnostics.inc"

// The only values interpolated into a script are Foundation-generated Base64
// strings. Keep the image bytes separate so they are encoded exactly once.
static NSString *webCall(NSDictionary *body,NSData *bytes){
    NSData *bin=[NSJSONSerialization dataWithJSONObject:body options:0 error:0];if(!bin)return nil;
    return [NSString stringWithFormat:@"ttReceive('%@','%@')",[bin base64EncodedStringWithOptions:0],bytes?[bytes base64EncodedStringWithOptions:0]:@""];
}
static void webEvent(WKWebView *web,NSDictionary *body){
    if(!web)return;
    NSString *call=webCall(body,nil);if(call)[web evaluateJavaScript:call completionHandler:nil];
}
static void hint(UIView *view,NSString *message){
    if(!view.window)return;
    double width=low(340,view.bounds.size.width-16);
    UIButton *label=[[UIButton alloc] initWithFrame:R((view.bounds.size.width-width)/2,view.safeAreaInsets.top+52,width,42)];
    label.userInteractionEnabled=NO;label.backgroundColor=[UIColor colorWithWhite:0.13 alpha:0.93];label.layer.cornerRadius=14;
    [label setTitle:message forState:0];[view addSubview:label];
    [NSTimer scheduledTimerWithTimeInterval:2.3 repeats:NO block:^(NSTimer *timer){[label removeFromSuperview];}];
}
@interface TTQQ607 : NSObject <WKNavigationDelegate,WKScriptMessageHandler,UIDocumentPickerDelegate>
@property(nonatomic,weak) UIView *bar;
@property(nonatomic,weak) UIViewController *owner;
@property(nonatomic,weak) UIWindow *entryWindow;
@property(nonatomic,strong) id pinned;
@property(nonatomic,strong) UIButton *button;
@property(nonatomic,strong) UIControl *outside;
@property(nonatomic,strong) UIView *card,*grip,*line;
@property(nonatomic,strong) WKWebView *web;
@property(nonatomic,strong) NSOperationQueue *io;
@property(nonatomic,strong) NSDictionary *files;
@property(nonatomic,strong) NSString *pending;
@property(nonatomic,strong) NSTimer *clock;
@property(nonatomic,weak) UIViewController *modal;
@property(nonatomic,strong) NSString *lastNotice;
@property(nonatomic,strong) NSString *diagnosticStatus,*lastDiagnosticStatus,*lastException;
@property(nonatomic,assign) NSUInteger epoch,scanID;
@property(nonatomic,assign) double fx,fy,keyboardY,lastAction,waitUntil;
@property(nonatomic,assign) double diagnosticTime;
@property(nonatomic,assign) CGRect keyboardFrame;
@property(nonatomic,assign) BOOL busy,importing,usingPad,supported,fallback,wantsDiagnostics;
- (void)launch;
- (void)tick;
- (void)close;
- (void)layout;
- (void)scan:(NSString*)message;
- (void)openFiles:(BOOL)folder;
- (void)act:(NSString*)mode key:(NSString*)key url:(NSURL*)file data:(NSData*)data;
- (void)persistDiagnostics:(BOOL)force;
- (void)showDiagnostics;
- (void)attachEntry;
- (void)recordEntryState;
@end
__attribute__((used)) static TTQQ607 *ttInstance;
@implementation TTQQ607
- (void)launch {
    ttInstallHooks();
    self.io=[NSOperationQueue new];self.io.maxConcurrentOperationCount=1;
    self.usingPad=padDevice(nil);
    self.supported=[[[NSBundle mainBundle] objectForInfoDictionaryKey:@"CFBundleShortVersionString"] isEqual:@"9.1.25"];
    self.diagnosticStatus=@"launched";[self persistDiagnostics:YES];
    self.fx=1;self.fy=1;
    NSNotificationCenter *center=[NSNotificationCenter defaultCenter];
    [center addObserver:self selector:@selector(active:) name:UIApplicationDidBecomeActiveNotification object:nil];
    [center addObserver:self selector:@selector(inactive:) name:UIApplicationWillResignActiveNotification object:nil];
    [center addObserver:self selector:@selector(keyboard:) name:UIKeyboardWillChangeFrameNotification object:nil];
    [center addObserver:self selector:@selector(hideKey:) name:UIKeyboardWillHideNotification object:nil];
    [self active:nil];
}
- (void)active:(NSNotification*)notification {
    if(self.clock||[UIApplication sharedApplication].applicationState!=UIApplicationStateActive)return;
    self.clock=[NSTimer scheduledTimerWithTimeInterval:0.55 repeats:YES block:^(NSTimer *t){[self tick];}];
    [self tick];
}
- (void)inactive:(NSNotification*)note {
    [self.clock invalidate];self.clock=nil;self.keyboardY=0;
    self.keyboardFrame=R(0,0,0,0);
    if(self.modal&&[self.modal isKindOfClass:[UIDocumentPickerViewController class]])return;
    [self detach];
}
- (void)keyboard:(NSNotification*)note {
    if(!self.web&&!self.usingPad)return;
    NSValue *value=note.userInfo[UIKeyboardFrameEndUserInfoKey];if(!value)return;
    CGRect screen=value.CGRectValue;
    if(self.usingPad){self.keyboardFrame=screen;[self layout];return;}
    UIWindow *w=self.bar.window;
    CGRect r=[self.owner.viewIfLoaded convertRect:[w convertRect:screen fromView:nil] fromView:w];
    self.keyboardY=r.size.width>self.owner.viewIfLoaded.bounds.size.width*.65?r.origin.y:0;
    [self layout];
}
- (void)hideKey:(NSNotification*)note {self.keyboardY=0;self.keyboardFrame=R(0,0,0,0);[self layout];}
- (UIView*)canvas {return self.usingPad?self.entryWindow:self.owner.viewIfLoaded;}
- (UIViewController*)presenter {return self.usingPad?padPresenter(self.entryWindow):self.owner;}
- (id)currentChat {
    if(!self.supported)return nil;
    if(!self.usingPad)return displayedChat(self.owner);
    // Our own library overlay may cover every body sample in a narrow pane.
    // Keep QQ's views and presentations in the hit-test path.
    UIView *card=self.card,*outside=self.outside;BOOL c=card.userInteractionEnabled,o=outside.userInteractionEnabled;
    card.userInteractionEnabled=NO;outside.userInteractionEnabled=NO;
    @try{
        if(!self.owner||!padOwnerReady(self.owner,self.entryWindow)||padOwner(self.bar,self.entryWindow)!=self.owner)return nil;
        return displayedChat(self.owner);
    }@finally{card.userInteractionEnabled=c;outside.userInteractionEnabled=o;}
}
- (BOOL)live {
    if(self.usingPad){
        UIWindow *w=self.entryWindow;
        if([UIApplication sharedApplication].applicationState!=UIApplicationStateActive||!padWindowUsable(w))return NO;
        return !self.bar||padBarExposed(self.bar,w,nil);
    }
    UIView *bar=self.bar;UIViewController *vc=self.owner;UIWindow *w=keyWindow();
    if(!vc||!bar||!w||vc.viewIfLoaded.window!=w||vc.isBeingDismissed||vc.isMovingFromParentViewController||vc.presentedViewController)return NO;
    return [bar isDescendantOfView:vc.viewIfLoaded]&&chatOwner(bar)==vc&&exposed(bar,w);
}
- (void)detach {
    [self close];[self.button removeFromSuperview];self.button=nil;self.owner=nil;self.bar=nil;self.entryWindow=nil;self.fx=1;self.fy=1;
}
- (void)attachEntry {
    if(self.button||![self canvas])return;
    UIButton *b=[[UIButton alloc] initWithFrame:R(0,0,38,38)];
    UIImage *icon=self.fallback?nil:[UIImage imageWithData:[NSData dataWithBytes:ttIcon length:sizeof(ttIcon)] scale:3];
    if(icon)[b setImage:icon forState:0];else{[b setTitle:self.fallback?@"贴贴":@"贴" forState:0];[b setTitleColor:[UIColor systemBlueColor] forState:0];}
    b.accessibilityLabel=@"贴贴，本地表情包 0.7.3";b.accessibilityHint=@"轻点开关贴纸浮窗，长按查看本机诊断";
    [b addTarget:self action:@selector(toggle) forControlEvents:UIControlEventTouchUpInside];
    [b addGestureRecognizer:[[UILongPressGestureRecognizer alloc] initWithTarget:self action:@selector(entryLongPress:)]];
    [[self canvas] addSubview:b];self.button=b;
}
- (void)tick {
    @try{
        ttInstallHooks();
        if(now()<self.waitUntil||(self.modal&&(self.modal.viewIfLoaded.window||self.modal.isBeingDismissed)))return;
        NSArray *windows=padWindows();
        if(!self.usingPad&&padDevice(windows)){[self detach];self.usingPad=YES;}
        if(self.usingPad){
            UIViewController *owner=nil;UIView *bar=nil;UIWindow *w=nil;
            UIView *card=self.card,*outside=self.outside;BOOL c=card.userInteractionEnabled,o=outside.userInteractionEnabled;
            card.userInteractionEnabled=NO;outside.userInteractionEnabled=NO;
            @try{w=padSelectWindow(windows,self.entryWindow,&bar,&owner);}
            @finally{card.userInteractionEnabled=c;outside.userInteractionEnabled=o;}
            if(!w){if(self.button)[self detach];self.diagnosticStatus=ttSelectedController?@"waiting-for-selected-chat":@"no-content-window";[self recordEntryState];[self persistDiagnostics:NO];return;}
            if(!bar&&!owner&&ttSelectedController.viewIfLoaded.window!=w){
                if(self.button)[self detach];self.diagnosticStatus=@"waiting-for-chat-selection";
                [self recordEntryState];[self persistDiagnostics:NO];return;
            }
            if(w!=self.entryWindow||bar!=self.bar||owner!=self.owner){
                [self detach];self.entryWindow=w;self.bar=bar;self.owner=owner;
            }
            self.fallback=!bar;
            self.diagnosticStatus=!self.supported?@"unsupported-qq-version":(!bar?@"fallback-entry":(!owner?@"toolbar-without-owner":@"toolbar-entry"));
        }else{
            UIWindow *w=keyWindow();if(!w){if(self.button)[self detach];self.diagnosticStatus=@"iphone-no-key-window";[self recordEntryState];[self persistDiagnostics:NO];return;}
            if(![self live]){
                if(self.button)[self detach];
                UIView *bar=visibleBar(w);UIViewController *owner=chatOwner(bar);
                if(!owner||!bar){self.diagnosticStatus=@"iphone-waiting-for-chat";[self recordEntryState];[self persistDiagnostics:NO];return;}
                self.owner=owner;self.bar=bar;if(![self live])return;
            }
            self.fallback=NO;self.diagnosticStatus=@"iphone-entry";
        }
        [self attachEntry];
        if(self.web&&[self currentChat]!=self.pinned)[self close];
        [self layout];
        [self recordEntryState];
        [self persistDiagnostics:NO];
    }@catch(NSException *e){
        self.lastException=diagClass(e);self.diagnosticStatus=@"entry-exception";[self detach];
        // Keep diagnostics reachable even if a host-specific view query throws.
        if(self.usingPad){@try{
            self.entryWindow=padWindows().firstObject;self.fallback=YES;[self attachEntry];[self layout];
        }@catch(NSException *ignored){}}
        [self persistDiagnostics:NO];
    }
}
- (void)recordEntryState {
    NSDictionary *entry=@{@"status":self.diagnosticStatus?:@"unknown",@"tablet":@(self.usingPad),
        @"window":diagClass(self.entryWindow?:self.bar.window),@"bar":diagClass(self.bar),@"owner":diagClass(self.owner),
        @"selected":diagClass(ttSelectedController),@"attached":@(self.button.superview!=nil),
        @"button":diagRect(self.button?self.button.frame:R(0,0,0,0))};
    if(![entry isEqual:ttLastEntryState]){ttLastEntryState=entry;ttTrace(@"entry-state",entry);[self persistDiagnostics:YES];}
}
- (void)layout {
    UIView *canvas=[self canvas];UIView *bar=self.bar;UIButton *b=self.button;
    if(!canvas||!b||(!bar&&!self.usingPad))return;
    BOOL above=NO,tablet=self.usingPad;
    CGRect br=bar?[bar convertRect:bar.bounds toView:canvas]:R(0,0,0,0),pane=R(0,0,0,0),f;
    double left,end,top,y=br.origin.y-4;
    if(tablet){
        UIWindow *w=self.entryWindow;
        pane=padFallbackPane(w,self.owner);
        if(bar)pane=padChatBounds(pane,pane,padRect(bar,w));
        else br=R(pane.origin.x,bottom(pane),pane.size.width,0);
        left=pane.origin.x;end=right(pane);top=pane.origin.y+4;
        if(bar){
            BOOL wasEnabled=b.userInteractionEnabled;b.userInteractionEnabled=NO;
            f=padAnchor(bar,self.owner.viewIfLoaded,w,b,pane,br,&above);
            b.userInteractionEnabled=wasEnabled;
        }else{above=YES;f=padRescueFrame(pane);}
        y=br.origin.y-4;
        CGRect keyboard=self.keyboardFrame;
        if(hasArea(keyboard)){
            keyboard=[w convertRect:keyboard fromView:nil];
            CGRect x=overlap(pane,R(keyboard.origin.x,pane.origin.y,keyboard.size.width,pane.size.height));
            if(x.size.width>=pane.size.width*.65&&bottom(keyboard)>=bottom(pane)-8)y=low(y,keyboard.origin.y-5);
        }
    }else{
        f=anchor(bar,canvas,&above);
        left=high(br.origin.x,canvas.safeAreaInsets.left);end=low(right(br),canvas.bounds.size.width-canvas.safeAreaInsets.right);
        top=canvas.safeAreaInsets.top+4;if(self.keyboardY>0)y=low(y,self.keyboardY-5);
    }
    b.frame=f;b.layer.cornerRadius=above?19:10;
    b.backgroundColor=above?[UIColor systemBackgroundColor]:[UIColor clearColor];
    b.layer.shadowOpacity=above?.16:0;b.layer.shadowRadius=4;b.layer.shadowOffset=(CGSize){0,2};
    if(tablet)y=low(y,bottom(pane)-3);
    if(self.web){
        double maxW=end-left-16,maxH=y-top-4;
        if(maxW<195||maxH<128){[self close];return;}
        double width=low(410,clamp((end-left)*((end-left)<365?.89:.82),low(maxW,296),maxW));
        double height=low(540,clamp(maxH*.77,low(maxH,318),maxH));
        self.outside.frame=R(left,top,end-left,y-top+3);
        double x=left+8+self.fx*(maxW-width),cy=top+self.fy*(maxH-height);
        self.card.frame=R(x,cy,width,height);
        self.grip.frame=R(0,0,width,24);self.line.frame=R((width-36)/2,9,36,4);
        self.web.frame=R(0,24,width,height-24);
        b.hidden=above||!hasArea(f);
        [canvas bringSubviewToFront:self.outside];[canvas bringSubviewToFront:self.card];
    }else b.hidden=!hasArea(f);
    [canvas bringSubviewToFront:b];
}
- (void)pan:(UIPanGestureRecognizer*)gesture {
    UIView *canvas=[self canvas];if(!self.web||!canvas)return;
    CGPoint d=[gesture translationInView:canvas];[gesture setTranslation:(CGPoint){0,0} inView:canvas];
    double w=self.outside.bounds.size.width-self.card.bounds.size.width-16,h=self.outside.bounds.size.height-self.card.bounds.size.height-7;
    if(w>0)self.fx=clamp(self.fx+d.x/w,0,1);if(h>0)self.fy=clamp(self.fy+d.y/h,0,1);[self layout];
}
- (void)close {
    self.epoch++;self.pinned=nil;self.pending=nil;self.files=nil;self.busy=NO;self.keyboardY=0;self.wantsDiagnostics=NO;
    self.web.navigationDelegate=nil;[self.web endEditing:YES];[self.web stopLoading];
    [self.card removeFromSuperview];[self.outside removeFromSuperview];self.card=nil;self.grip=nil;self.line=nil;self.outside=nil;self.web=nil;
    self.button.hidden=NO;
}
- (void)toggle {
    if(self.web){[self close];return;}
    if(![self live]||self.modal)return;
    @try{
        UIView *host=[self canvas];CGRect barFrame=self.bar?[self.bar convertRect:self.bar.bounds toView:host]:R(0,bottom(host.bounds),host.bounds.size.width,0);
        double top=host.safeAreaInsets.top;
        if(self.usingPad)top=padFallbackPane(self.entryWindow,self.owner).origin.y;
        if(barFrame.origin.y-top<144){[host endEditing:YES];hint(host,@"请先收起键盘或表情面板");return;}
        self.pinned=[self currentChat];self.epoch++;
        self.outside=[UIControl new];
        [self.outside addTarget:self action:@selector(close) forControlEvents:UIControlEventTouchDown];
        [host addSubview:self.outside];self.card=[UIView new];self.card.backgroundColor=[UIColor systemBackgroundColor];
        self.card.layer.cornerRadius=16;self.card.layer.shadowOffset=(CGSize){0,3};self.card.layer.shadowOpacity=.2;self.card.layer.shadowRadius=12;
        [host addSubview:self.card];self.grip=[UIView new];self.grip.accessibilityLabel=@"拖动贴纸浮窗";
        self.line=[UIView new];self.line.backgroundColor=[UIColor systemGray3Color];self.line.layer.cornerRadius=2;
        [self.grip addSubview:self.line];[self.card addSubview:self.grip];
        [self.grip addGestureRecognizer:[[UIPanGestureRecognizer alloc] initWithTarget:self action:@selector(pan:)]];
        WKWebViewConfiguration *config=[WKWebViewConfiguration new];
        [config.userContentController addScriptMessageHandler:self name:@"library"];
        self.web=[[WKWebView alloc] initWithFrame:R(0,24,280,300) configuration:config];self.web.navigationDelegate=self;
        self.web.scrollView.contentInsetAdjustmentBehavior=2;[self.web.scrollView setScrollEnabled:NO];
        self.web.layer.cornerRadius=15;self.web.clipsToBounds=YES;[self.card addSubview:self.web];
        [self layout];[self.web loadHTMLString:[NSString stringWithUTF8String:(const char*)ttPage] baseURL:nil];
    }@catch(NSException *e){self.lastException=diagClass(e);self.diagnosticStatus=@"panel-exception";[self close];[self persistDiagnostics:YES];hint([self canvas],@"本次无法打开贴贴，已记录本机诊断");}
}
- (void)entryLongPress:(UILongPressGestureRecognizer*)gesture {
    if(gesture.state!=1)return;
    if(self.web){[self showDiagnostics];return;}
    self.wantsDiagnostics=YES;[self toggle];
}
- (NSData*)diagnosticData {
    @try{return diagData(self.diagnosticStatus,self.lastException,self.entryWindow?:self.bar.window,self.bar,self.owner,self.button,self.usingPad,self.supported,[self currentChat]!=nil);}
    @catch(NSException *e){return [NSJSONSerialization dataWithJSONObject:@{@"plugin":@"0.7.3",@"loaded":@(YES),@"status":@"diagnostic-exception",@"exceptionClass":diagClass(e)} options:1 error:0];}
}
- (void)persistDiagnostics:(BOOL)force {
    if(!force&&[self.diagnosticStatus isEqual:self.lastDiagnosticStatus]&&now()-self.diagnosticTime<30)return;
    self.diagnosticTime=now();self.lastDiagnosticStatus=self.diagnosticStatus;
    @try{
        NSData *data=[self diagnosticData];NSURL *url=diagURL();
        if(data&&url)[self.io addOperationWithBlock:^{[data writeToURL:url options:1 error:0];}];
    }@catch(NSException *e){self.lastException=diagClass(e);}
}
- (void)showDiagnostics {
    self.wantsDiagnostics=NO;[self persistDiagnostics:YES];NSData *data=[self diagnosticData];
    NSString *text=data?[[NSString alloc] initWithData:data encoding:NSUTF8StringEncoding]:@"诊断生成失败";
    webEvent(self.web,@{@"kind":@"diagnostics",@"text":text?:@"诊断生成失败"});
}
- (void)copyDiagnostics {
    NSData *data=[self diagnosticData];if(!data)return;
    [[UIPasteboard generalPasteboard] setItems:@[@{@"public.utf8-plain-text":data}] options:@{UIPasteboardOptionLocalOnly:@(YES)}];
    webEvent(self.web,@{@"kind":@"hint",@"text":@"诊断已复制，剪贴板内容已替换"});
}
- (void)shareDiagnostics {
    if(self.modal||![self live])return;
    NSURL *url=diagURL();NSData *data=[self diagnosticData];
    if(!url||!data||![data writeToURL:url options:1 error:0]){webEvent(self.web,@{@"kind":@"hint",@"text":@"诊断保存失败，请用复制诊断"});return;}
    UIActivityViewController *sheet=[[UIActivityViewController alloc] initWithActivityItems:@[url] applicationActivities:nil];
    sheet.popoverPresentationController.sourceView=self.web;sheet.popoverPresentationController.sourceRect=R(12,12,1,1);
    sheet.completionWithItemsHandler=^(NSString *a,BOOL b,NSArray *c,NSError *d){mainBlock(^{self.waitUntil=now()+.5;self.modal=nil;});};
    self.modal=sheet;[[self presenter] presentViewController:sheet animated:YES completion:nil];
}
- (void)webViewWebContentProcessDidTerminate:(WKWebView *)view {
    if(view==self.web){[self close];hint(self.owner.viewIfLoaded,@"贴纸窗口已关闭，请重新打开");}
}

- (void)scan:(NSString*)message {
    if(!self.web||self.busy||self.pending)return;
    if(self.importing){webEvent(self.web,@{@"kind":@"hint",@"text":@"正在导入，请稍候"});return;}
    self.busy=YES;NSUInteger e=self.epoch,g=++self.scanID;
    NSString *n=message?:self.lastNotice;self.lastNotice=nil;
    [self.io addOperationWithBlock:^{@autoreleasepool{
        NSMutableDictionary *files=[NSMutableDictionary new];NSDictionary *snapshot=nil;
        @try{snapshot=scanPacks(g,files,n);}@catch(NSException *exc){}
        mainBlock(^{
            if(e!=self.epoch||!self.web)return;
            self.files=files;self.busy=NO;
            webEvent(self.web,snapshot?:@{@"kind":@"hint",@"text":@"读取失败，请刷新"});
            if(self.usingPad)webEvent(self.web,@{@"kind":@"host",@"fallback":@(self.fallback),@"canSend":@([self currentChat]!=nil),@"canPaste":@(visibleInput(self.bar)!=nil)});
            if(self.wantsDiagnostics)[self showDiagnostics];
        });
    }}];
}
// Serialize reads with imports. Send at most one 192 KiB part per request at
// a time. A closed panel, replaced index or discarded ticket ends the stream.
- (void)imagePart:(NSDictionary*)entry ticket:(NSNumber*)ticket bytes:(NSData*)buffer offset:(NSUInteger)start {
    NSString *key=entry[@"id"];NSUInteger e=self.epoch;
    [self.io addOperationWithBlock:^{@autoreleasepool{
        NSString *error=@"E07";
        @try{
            NSURL *file=nil;
            NSData *data=buffer?:readImage(entry,&file,&error);
            if(data.length>start){
                const NSUInteger part=192*1024;
                NSUInteger size=data.length-start;if(size>part)size=part;
                NSUInteger next=start+size;
                NSData *chunk=(start==0&&next==data.length)?data:[NSData dataWithBytes:(const unsigned char*)data.bytes+start length:size];
                NSString *fmt=start?@"":format(file);
                NSString *call=webCall(@{@"kind":@"image",@"id":key,@"ticket":ticket,@"offset":@(start),@"length":@(data.length),@"format":fmt},chunk);
                if(call){
                    mainBlock(^{
                        if(e!=self.epoch||!self.web||self.files[key]!=entry)return;
                        [self.web evaluateJavaScript:call completionHandler:^(id accepted,NSError *err){
                            if(e!=self.epoch||!self.web||self.files[key]!=entry)return;
                            if(err){webEvent(self.web,@{@"kind":@"image",@"id":key,@"ticket":ticket,@"error":@"E07"});return;}
                            if(next<data.length&&[accepted isEqual:@(YES)])
                                [self imagePart:entry ticket:ticket bytes:data offset:next];
                        }];
                    });
                    return;
                }
            }
        }@catch(NSException *exception){error=@"E07";}
        mainBlock(^{if(e==self.epoch&&self.web&&self.files[key]==entry)
            webEvent(self.web,@{@"kind":@"image",@"id":key,@"ticket":ticket,@"error":error?:@"E07"});});
    }}];
}
- (void)finish:(NSString*)key status:(NSString*)status {
    if(!self.web||![self.pending isEqual:key])return;
    self.pending=nil;webEvent(self.web,@{@"kind":@"result",@"id":key,@"status":status});
}
- (void)userContentController:(WKUserContentController*)controller didReceiveScriptMessage:(WKScriptMessage*)m {
    if(!self.web||m.webView!=self.web||![m.frameInfo isMainFrame]||![m.body isKindOfClass:[NSDictionary class]])return;
    NSDictionary *req=m.body;NSString *action=req[@"action"],*key=req[@"id"];
    if(![action isKindOfClass:[NSString class]])return;
    if([action isEqual:@"close"]){[self close];return;}
    if([action isEqual:@"diagnostics"]){[self showDiagnostics];return;}
    if([action isEqual:@"copyDiagnostics"]){[self copyDiagnostics];return;}
    if([action isEqual:@"shareDiagnostics"]){[self shareDiagnostics];return;}
    if([action isEqual:@"recent"]||[action isEqual:@"cols"]){
        NSString *s=req[@"value"];if([s isKindOfClass:[NSString class]]&&s.length<44000)[prefs() setObject:s forKey:[action isEqual:@"cols"]?TTColumns:TTHistory];return;
    }
    if([action isEqual:@"settings"]){
        NSString *value=req[@"value"];
        if([value isKindOfClass:[NSString class]]&&value.length&&value.length<3000000){
            [prefs() setObject:value forKey:TTOptions];
        }else webEvent(self.web,@{@"kind":@"hint",@"text":@"未能保存面板设置"});
        return;
    }
    if([action isEqual:@"path"]){
        NSString *path=req[@"value"];if(![path isKindOfClass:[NSString class]])return;
        if(self.modal||self.pending||self.busy||self.importing||![self live]){
            webEvent(self.web,@{@"kind":@"hint",@"text":@"正在处理，请稍后再试"});return;
        }
        self.importing=YES;[self.web endEditing:YES];
        webEvent(self.web,@{@"kind":@"hint",@"text":@"正在读取文件夹…"});
        [self.io addOperationWithBlock:^{@autoreleasepool{
            NSString *note=nil;@try{note=importPath(path);}@catch(NSException *exc){note=@"路径读取失败，请用「选文件夹」";}
            mainBlock(^{self.importing=NO;self.lastNotice=note;[self scan:nil];});
        }}];return;
    }
    if([action isEqual:@"scan"]){[self scan:self.files?@"已刷新贴纸包":nil];return;}
    if([action isEqual:@"image"]){
        NSNumber *ticket=req[@"ticket"];
        if(![key isKindOfClass:[NSString class]]||key.length>48||![ticket isKindOfClass:[NSNumber class]])return;
        NSDictionary *entry=self.files[key];
        if(!entry){webEvent(self.web,@{@"kind":@"image",@"id":key,@"ticket":ticket,@"error":@"E01"});return;}
        [self imagePart:entry ticket:ticket bytes:nil offset:0];return;
    }
    if([action isEqual:@"images"]||[action isEqual:@"folder"]){[self openFiles:[action isEqual:@"folder"]];return;}
    if(![action isEqual:@"send"]&&![action isEqual:@"copy"]&&![action isEqual:@"paste"]&&![action isEqual:@"share"])return;
    if(![key isKindOfClass:[NSString class]]||self.pending)return;
    self.pending=key;
    if(self.busy||self.importing||now()-self.lastAction<.45){[self finish:key status:@"busy"];return;}
    NSDictionary *entry=self.files[key];if(!entry){[self finish:key status:@"E01"];return;}
    self.lastAction=now();NSUInteger e=self.epoch;
    [self.io addOperationWithBlock:^{@autoreleasepool{
        NSURL *url=nil;NSString *error=nil;NSData *data=nil;
        @try{data=readImage(entry,&url,&error);}@catch(NSException *exception){error=@"E05";}
        mainBlock(^{
            if(e!=self.epoch||![self.pending isEqual:key])return;
            @try{
                if(!data.length||self.files[key]!=entry){[self finish:key status:error?:@"E01"];return;}
                BOOL needsChat=[action isEqual:@"send"]||[action isEqual:@"paste"];
                if(![self live]||self.modal||(needsChat&&self.pinned!=[self currentChat])){[self finish:key status:@"changed"];return;}
                [self act:action key:key url:url data:data];
            }@catch(NSException *exception){[self finish:key status:@"unknown"];}
        });
    }}];
}
- (void)openFiles:(BOOL)folder {
    if(![self live]||self.busy||self.pending||self.importing||self.modal)return;
    UTType *type=[UTType typeWithIdentifier:folder?@"public.folder":@"public.image"];
    if(!type){webEvent(self.web,@{@"kind":@"hint",@"text":@"无法打开文件选择器"});return;}
    UIDocumentPickerViewController *picker=[[UIDocumentPickerViewController alloc] initForOpeningContentTypes:@[type] asCopy:NO];
    picker.allowsMultipleSelection=YES;picker.delegate=self;self.modal=picker;
    [self.web endEditing:YES];[[self presenter] presentViewController:picker animated:YES completion:nil];
}
- (void)documentPickerWasCancelled:(UIDocumentPickerViewController*)picker {
    if(picker==self.modal){self.waitUntil=now()+.5;self.modal=nil;webEvent(self.web,@{@"kind":@"hint",@"text":@"已取消导入"});}
}
- (void)documentPicker:(UIDocumentPickerViewController*)picker didPickDocumentsAtURLs:(NSArray*)urls {
    if(picker!=self.modal||self.importing)return;
    self.importing=YES;self.waitUntil=now()+.5;self.modal=nil;
    webEvent(self.web,@{@"kind":@"hint",@"text":@"正在导入贴纸…"});
    [self.io addOperationWithBlock:^{@autoreleasepool{
        NSString *note=nil;@try{note=importFiles(urls);}@catch(NSException *e){note=@"部分图片无法读取，请刷新";}
        mainBlock(^{self.importing=NO;self.lastNotice=note;[self scan:nil];});
    }}];
}
// One deliberate tap submits one indexed file to the same visible chat.
// Re-check the pinned context after I/O and immediately before submission.
- (void)sendCurrent:(NSString*)key data:(NSData*)data {
    id ctx=[self currentChat];NSString *title=displayTitle(ctx);
    if(!ctx||!title||!self.pinned){[self finish:key status:@"unavailable"];return;}
    if(ctx!=self.pinned){[self finish:key status:@"changed"];return;}
    id<TT607Face> h=faceHandler();[h setContext:ctx];
    if(!h||[h context]!=ctx){[self finish:key status:@"unavailable"];return;}
    if(![self live]||self.modal||[self currentChat]!=ctx||self.pinned!=ctx||![displayTitle(ctx) isEqual:title]||!self.files[key]||![self.pending isEqual:key]){
        [self finish:key status:@"changed"];return;
    }
    [h sendWisdomPicWithImageData:data];
    [self finish:key status:@"submitted"];
}
- (void)act:(NSString*)mode key:(NSString*)key url:(NSURL*)file data:(NSData*)data {
    if([mode isEqual:@"send"]){[self sendCurrent:key data:data];return;}
    if([mode isEqual:@"share"]){
        UIActivityViewController *sheet=[[UIActivityViewController alloc] initWithActivityItems:@[file] applicationActivities:nil];
        UIPopoverPresentationController *anchor=sheet.popoverPresentationController;
        if(anchor){anchor.sourceView=self.web;anchor.sourceRect=R(self.web.bounds.size.width/2,self.web.bounds.size.height-24,1,1);}
        NSUInteger e=self.epoch;
        sheet.completionWithItemsHandler=^(NSString *activity,BOOL done,NSArray *items,NSError *error){
            mainBlock(^{if(self.epoch==e){self.waitUntil=now()+.5;self.modal=nil;[self finish:key status:error?@"shareError":(done?@"completed":@"cancelled")];}});
        };
        [self.web endEditing:YES];self.modal=sheet;[[self presenter] presentViewController:sheet animated:YES completion:nil];return;
    }
    BOOL paste=[mode isEqual:@"paste"];UITextView *input=paste?visibleInput(self.bar):nil;
    if(paste&&(!input||!input.editable||input.hasText||![input respondsToSelector:@selector(paste:)])){
        [self finish:key status:@"draft"];return;
    }
    NSString *type=@{@"png":@"public.png",@"gif":@"com.compuserve.gif",@"jpeg":@"public.jpeg",@"webp":@"org.webmproject.webp"}[format(file)];
    if(!type){[self finish:key status:@"missing"];return;}
    UIPasteboard *board=[UIPasteboard generalPasteboard];NSInteger before=board.changeCount;
    [board setItems:@[@{type:data}] options:@{UIPasteboardOptionLocalOnly:@(YES)}];
    NSInteger written=board.changeCount;
    if(written==before){[self finish:key status:@"copyError"];return;}
    if(!paste){[self finish:key status:@"copied"];return;}
    [self.web endEditing:YES];
    if((!input.isFirstResponder&&![input becomeFirstResponder])||![self live]||visibleInput(self.bar)!=input||input.hasText||!input.isFirstResponder||written!=board.changeCount){
        [self finish:key status:@"manual"];return;
    }
    [input paste:nil];[self finish:key status:@"pasted"];
    NSUInteger e=self.epoch;
    [NSTimer scheduledTimerWithTimeInterval:0.24 repeats:NO block:^(NSTimer *t){
        if(self.epoch==e){[self close];if([self live])hint(self.owner.viewIfLoaded,@"已请求粘贴，请检查 QQ 输入框");}
    }];
}
@end
#import "Settings.inc"
__attribute__((constructor)) static void ttStart(void){
    @autoreleasepool{
        mainBlock(^{
            NSBundle *app=[NSBundle mainBundle];
            if(ttInstance||(![app.bundleIdentifier isEqual:@"com.tencent.mqq"]&&![[app objectForInfoDictionaryKey:@"CFBundleExecutable"] isEqual:@"QQ"]))return;
            ttTrace(@"loaded",@{@"plugin":@"0.7.3",@"hardware":ttHardware()});
            ttInstallHooks();
            ttInstance=[TTQQ607 new];
            @try{[ttInstance launch];}@catch(NSException *e){
                ttTrace(@"launch-exception",@{@"class":diagClass(e)});
                ttInstance.lastException=diagClass(e);ttInstance.diagnosticStatus=@"launch-exception";[ttInstance persistDiagnostics:YES];
            }
        });
    }
}
