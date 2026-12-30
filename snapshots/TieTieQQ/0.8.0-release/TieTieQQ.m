#if __has_include(<UIKit/UIKit.h>)
#import <UIKit/UIKit.h>
#import <ImageIO/ImageIO.h>
#import <WebKit/WebKit.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>
#import <objc/runtime.h>
#import <sys/sysctl.h>
#else
#import "Compat.h"
#endif
_Static_assert(sizeof(void *)==8,"arm64 only");
#import "Assets.inc"
#import "Library.inc"
#import "Catalog.inc"
#import "Import.inc"
#import "Host.inc"
#import "PadHost.inc"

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
@property(nonatomic,strong) id pinned;
@property(nonatomic,strong) UIButton *button;
@property(nonatomic,strong) UIControl *outside;
@property(nonatomic,strong) UIView *card,*grip,*line,*panelTint;
@property(nonatomic,strong) UIVisualEffectView *glass;
@property(nonatomic,strong) UIViewPropertyAnimator *blurAnimator;
@property(nonatomic,assign) BOOL blurDark;
@property(nonatomic,strong) WKWebView *web;
@property(nonatomic,strong) NSOperationQueue *io;
@property(nonatomic,strong) NSMutableDictionary *files,*book;
@property(nonatomic,strong) NSString *lastReport;
@property(nonatomic,strong) NSString *pending;
@property(nonatomic,strong) NSTimer *clock;
@property(nonatomic,weak) UIViewController *modal;
@property(nonatomic,strong) NSString *lastNotice;
@property(nonatomic,assign) NSUInteger epoch,scanID;
@property(nonatomic,assign) double fx,fy,keyboardY,lastAction,waitUntil;
@property(nonatomic,assign) CGRect keyboardFrame;
@property(nonatomic,assign) BOOL busy,importing,usingPad;
- (void)launch;
- (void)tick;
- (void)close;
- (void)layout;
- (void)scan:(NSString*)message;
- (void)openFiles:(BOOL)folder;
- (void)act:(NSString*)mode key:(NSString*)key url:(NSURL*)file data:(NSData*)data;
@end
static TTQQ607 *ttInstance;
@implementation TTQQ607
#import "Appearance.inc"
- (void)launch {
    self.io=[NSOperationQueue new];self.io.maxConcurrentOperationCount=1;
    self.usingPad=[UIDevice currentDevice].userInterfaceIdiom==UIUserInterfaceIdiomPad;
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
- (UIView*)canvas {return self.usingPad?self.bar.window:self.owner.viewIfLoaded;}
- (id)currentChat {
    if(self.usingPad&&padOwner(self.bar,self.bar.window)!=self.owner)return nil;
    return displayedChat(self.owner);
}
- (BOOL)live {
    UIView *bar=self.bar;UIViewController *vc=self.owner;UIWindow *w=keyWindow();
    if(!vc||!bar||!w||vc.viewIfLoaded.window!=w||vc.isBeingDismissed||vc.isMovingFromParentViewController||vc.presentedViewController)return NO;
    if(self.usingPad)return padOwner(bar,w)==vc&&padBarExposed(bar,w,vc);
    return [bar isDescendantOfView:vc.viewIfLoaded]&&chatOwner(bar)==vc&&exposed(bar,w);
}
- (void)detach {
    [self close];[self.button removeFromSuperview];self.button=nil;self.owner=nil;self.bar=nil;self.fx=1;self.fy=1;
}
- (void)tick {
    @try{
        if(now()<self.waitUntil||(self.modal&&(self.modal.viewIfLoaded.window||self.modal.isBeingDismissed)))return;
        UIWindow *w=keyWindow();if(!w){if(self.button)[self detach];return;}
        if(![self live]){
            if(self.button)[self detach];
            UIViewController *owner=nil;
            UIView *bar=self.usingPad?padVisibleBar(w,&owner):visibleBar(w);
            if(!self.usingPad)owner=chatOwner(bar);
            if(!owner||!bar)return;
            self.owner=owner;self.bar=bar;if(![self live])return;
        }
        if(!self.button){
            UIButton *b=[[UIButton alloc] initWithFrame:R(0,0,38,38)];
            UIImage *icon=[UIImage imageWithData:[NSData dataWithBytes:ttIcon length:sizeof(ttIcon)] scale:3];
            if(icon)[b setImage:icon forState:0];else{[b setTitle:@"贴" forState:0];[b setTitleColor:[UIColor systemBlueColor] forState:0];}
            b.accessibilityLabel=@"贴贴，本地表情包";b.accessibilityHint=@"轻点开关贴纸浮窗";
            [b addTarget:self action:@selector(toggle) forControlEvents:UIControlEventTouchUpInside];
            [[self canvas] addSubview:b];self.button=b;
        }
        if(self.web&&self.pinned&&[self currentChat]!=self.pinned)[self close];
        [self layout];
    }@catch(NSException *e){[self detach];}
}
- (void)layout {
    UIView *canvas=[self canvas];UIView *bar=self.bar;UIButton *b=self.button;
    if(!bar||!canvas||!b)return;
    BOOL above=NO,tablet=self.usingPad;
    CGRect br=[bar convertRect:bar.bounds toView:canvas],pane=R(0,0,0,0),f;
    double left,end,top,y=br.origin.y-4;
    if(tablet){
        UIWindow *w=bar.window;
        pane=padChatBounds(padSafeFrame(w),padRect(self.owner.viewIfLoaded,w),padRect(bar,w));
        left=pane.origin.x;end=right(pane);top=pane.origin.y+4;
        BOOL wasEnabled=b.userInteractionEnabled;b.userInteractionEnabled=NO;
        f=padAnchor(bar,self.owner.viewIfLoaded,w,b,pane,br,&above);
        b.userInteractionEnabled=wasEnabled;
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
        if(self.glass)self.glass.frame=R(0,0,width,height);
        if(self.panelTint)self.panelTint.frame=R(0,0,width,height);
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
    self.epoch++;self.pinned=nil;self.pending=nil;self.files=nil;self.book=nil;self.busy=NO;self.keyboardY=0;
    self.web.navigationDelegate=nil;[self.web endEditing:YES];[self.web stopLoading];
    [self resetBlur];self.glass=nil;self.panelTint=nil;
    [self.card removeFromSuperview];[self.outside removeFromSuperview];self.card=nil;self.grip=nil;self.line=nil;self.outside=nil;self.web=nil;
    self.button.hidden=NO;
}
- (void)toggle {
    if(self.web){[self close];return;}
    if(![self live]||self.modal)return;
    @try{
        UIView *host=[self canvas];CGRect barFrame=[self.bar convertRect:self.bar.bounds toView:host];
        double top=host.safeAreaInsets.top;
        if(self.usingPad)top=high(padRect(self.owner.viewIfLoaded,self.bar.window).origin.y,padSafeFrame(self.bar.window).origin.y);
        if(barFrame.origin.y-top<144){[self.bar endEditing:YES];hint(self.owner.viewIfLoaded,@"请先收起键盘或表情面板");return;}
        self.pinned=[self currentChat];self.epoch++;
        self.outside=[UIControl new];
        [self.outside addTarget:self action:@selector(close) forControlEvents:UIControlEventTouchDown];
        [host addSubview:self.outside];self.card=[UIView new];self.card.backgroundColor=[UIColor systemBackgroundColor];
        self.card.layer.cornerRadius=16;self.card.layer.shadowOffset=(CGSize){0,3};self.card.layer.shadowOpacity=.2;self.card.layer.shadowRadius=12;
        [host addSubview:self.card];
        self.glass=[[UIVisualEffectView alloc] initWithEffect:nil];self.glass.userInteractionEnabled=NO;
        self.glass.layer.cornerRadius=16;self.glass.clipsToBounds=YES;[self.card addSubview:self.glass];
        self.panelTint=[UIView new];self.panelTint.userInteractionEnabled=NO;self.panelTint.layer.cornerRadius=16;
        [self.card addSubview:self.panelTint];self.grip=[UIView new];self.grip.accessibilityLabel=@"拖动贴纸浮窗";
        self.line=[UIView new];self.line.backgroundColor=[UIColor systemGray3Color];self.line.layer.cornerRadius=2;
        [self.grip addSubview:self.line];[self.card addSubview:self.grip];
        [self.grip addGestureRecognizer:[[UIPanGestureRecognizer alloc] initWithTarget:self action:@selector(pan:)]];
        WKWebViewConfiguration *config=[WKWebViewConfiguration new];
        [config.userContentController addScriptMessageHandler:self name:@"library"];
        self.web=[[WKWebView alloc] initWithFrame:R(0,24,280,300) configuration:config];self.web.navigationDelegate=self;
        self.web.scrollView.contentInsetAdjustmentBehavior=2;[self.web.scrollView setScrollEnabled:NO];
        self.web.opaque=NO;self.web.backgroundColor=[UIColor clearColor];
        self.web.scrollView.backgroundColor=[UIColor clearColor];self.web.underPageBackgroundColor=[UIColor clearColor];
        self.web.layer.cornerRadius=15;self.web.clipsToBounds=YES;[self.card addSubview:self.web];
        [self layout];[self.web loadHTMLString:[NSString stringWithUTF8String:(const char*)ttPage] baseURL:nil];
    }@catch(NSException *e){[self close];hint(self.owner.viewIfLoaded,@"本次无法打开贴贴");}
}
- (void)webViewWebContentProcessDidTerminate:(WKWebView *)view {
    if(view==self.web){[self close];hint(self.owner.viewIfLoaded,@"贴纸窗口已关闭，请重新打开");}
}

- (void)scan:(NSString*)message {
    if(!self.web||self.busy||self.pending)return;
    if(self.importing){webEvent(self.web,@{@"kind":@"progress",@"text":@"正在处理，请稍候…"});return;}
    self.busy=YES;NSUInteger e=self.epoch,g=++self.scanID;
    BOOL refresh=self.files!=nil;NSString *report=self.lastReport;
    NSString *n=message?:self.lastNotice;self.lastNotice=nil;
    [self.io addOperationWithBlock:^{@autoreleasepool{
        NSMutableDictionary *book=[NSMutableDictionary new];NSDictionary *snapshot=nil;
        @try{snapshot=scanPacks(g,book,n,refresh);}@catch(NSException *exc){}
        mainBlock(^{
            if(e!=self.epoch||!self.web)return;
            self.files=[NSMutableDictionary new];self.book=book;self.busy=NO;
            webEvent(self.web,snapshot?:@{@"kind":@"hint",@"text":@"读取失败，请刷新"});
            if(report&&snapshot){self.lastReport=nil;webEvent(self.web,@{@"kind":@"showReport",@"id":report});}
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
                NSString *fmt=start?@"":imageFormat(data);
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
#import "LibraryActions.inc"
- (void)userContentController:(WKUserContentController*)controller didReceiveScriptMessage:(WKScriptMessage*)m {
    if(!self.web||m.webView!=self.web||![m.frameInfo isMainFrame]||![m.body isKindOfClass:[NSDictionary class]])return;
    NSDictionary *req=m.body;NSString *action=req[@"action"],*key=req[@"id"];
    if(![action isKindOfClass:[NSString class]])return;
    if([action isEqual:@"appearance"]){[self applyAppearance:req];return;}
    if([action isEqual:@"about"]){[self about];return;}
    if([action isEqual:@"project"]){[self openProject];return;}
    if([action isEqual:@"close"]){[self close];return;}
    if([action isEqual:@"recent"]||[action isEqual:@"cols"]){
        NSString *s=req[@"value"];if([s isKindOfClass:[NSString class]]&&s.length<=1024*1024)[prefs() setObject:s forKey:[action isEqual:@"cols"]?TTColumns:recentKey()];return;
    }
    if([action isEqual:@"settings"]){
        NSString *value=req[@"value"];
        if([value isKindOfClass:[NSString class]]&&value.length){
            [prefs() setObject:value forKey:TTOptions];
        }else webEvent(self.web,@{@"kind":@"hint",@"text":@"未能保存面板设置"});
        return;
    }
    if([action isEqual:@"location"]){[self setStorage:req];return;}
    if([action isEqual:@"page"]){[self fetchPage:req];return;}
    if([action isEqual:@"deletePack"]){[self removePack:req];return;}
    if([action isEqual:@"logs"]){[self loadLog:req];return;}
    if([action isEqual:@"readError"]){
        NSString *why=req[@"reason"];if(![key isKindOfClass:[NSString class]]||![why isKindOfClass:[NSString class]]||why.length>150)return;
        NSDictionary *item=self.files[key];if(item)[self.io addOperationWithBlock:^{@autoreleasepool{recordReadError(item,why);}}];return;
    }
    if([action isEqual:@"path"]){
        NSString *path=req[@"value"];if(![path isKindOfClass:[NSString class]])return;
        if(self.modal||self.pending||self.busy||self.importing||![self live]){
            webEvent(self.web,@{@"kind":@"hint",@"text":@"正在处理，请稍后再试"});return;
        }
        [self beginImport:nil path:path];return;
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
                if(![self live]||self.modal||self.pinned!=[self currentChat]){[self finish:key status:@"changed"];return;}
                [self act:action key:key url:url data:data];
            }@catch(NSException *exception){[self finish:key status:@"unknown"];}
        });
    }}];
}
- (void)openFiles:(BOOL)folder {
    if(![self live]||self.busy||self.pending||self.importing||self.modal)return;
    UTType *type=[UTType typeWithIdentifier:folder?@"public.folder":@"public.data"];
    if(!type){webEvent(self.web,@{@"kind":@"hint",@"text":@"无法打开文件选择器"});return;}
    UIDocumentPickerViewController *picker=[[UIDocumentPickerViewController alloc] initForOpeningContentTypes:@[type] asCopy:NO];
    picker.allowsMultipleSelection=YES;picker.delegate=self;self.modal=picker;
    [self.web endEditing:YES];[self.owner presentViewController:picker animated:YES completion:nil];
}
- (void)documentPickerWasCancelled:(UIDocumentPickerViewController*)picker {
    if(picker==self.modal){self.waitUntil=now()+.5;self.modal=nil;webEvent(self.web,@{@"kind":@"hint",@"text":@"已取消导入"});}
}
- (void)documentPicker:(UIDocumentPickerViewController*)picker didPickDocumentsAtURLs:(NSArray*)urls {
    if(picker!=self.modal||self.importing)return;
    self.waitUntil=now()+.5;self.modal=nil;
    [self beginImport:urls path:nil];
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
        [self.web endEditing:YES];self.modal=sheet;[self.owner presentViewController:sheet animated:YES completion:nil];return;
    }
    BOOL paste=[mode isEqual:@"paste"];UITextView *input=paste?visibleInput(self.bar):nil;
    if(paste&&(!input||!input.editable||input.hasText||![input respondsToSelector:@selector(paste:)])){
        [self finish:key status:@"draft"];return;
    }
    NSString *type=@{@"png":@"public.png",@"gif":@"com.compuserve.gif",@"jpeg":@"public.jpeg",@"webp":@"org.webmproject.webp"}[imageFormat(data)];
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
__attribute__((constructor)) static void ttStart(void){
    @autoreleasepool{
        mainBlock(^{
            NSBundle *app=[NSBundle mainBundle];
            if(ttInstance||![app.bundleIdentifier isEqual:@"com.tencent.mqq"]||![[app objectForInfoDictionaryKey:@"CFBundleVersion"] isEqual:@"9.1.25.607"]||![[app objectForInfoDictionaryKey:@"CFBundleShortVersionString"] isEqual:@"9.1.25"])return;
            ttInstance=[TTQQ607 new];[ttInstance launch];
        });
    }
}
