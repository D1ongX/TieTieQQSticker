// Use an existing QQ content window. Never create a key window or change focus.
static BOOL padWindowUsable(UIWindow *w){
    if(!w||w.hidden||w.alpha<.05||!w.rootViewController||
       w.windowLevel<=-1000||w.windowLevel>=1000||
       w.bounds.size.width<195||w.bounds.size.height<144)return NO;
    UIWindowScene *scene=w.windowScene;
    return !scene||scene.activationState==UISceneActivationStateForegroundActive;
}
static void padAddWindow(NSMutableArray *windows,UIWindow *w){
    if(!padWindowUsable(w))return;
    for(NSUInteger i=0;i<windows.count;i++)if(windows[i]==w)return;
    [windows addObject:w];
}
static NSArray *padWindows(void){
    UIApplication *app=[UIApplication sharedApplication];
    NSMutableArray *windows=[NSMutableArray new];
    if(app.applicationState!=UIApplicationStateActive)return windows;
    NSArray *scenes=app.connectedScenes.allObjects;
    for(NSUInteger i=0;i<scenes.count;i++){
        UIWindowScene *scene=scenes[i];
        if(![scene isKindOfClass:[UIWindowScene class]]||scene.activationState!=UISceneActivationStateForegroundActive)continue;
        NSArray *list=scene.windows;
        for(NSUInteger j=list.count;j;j--)padAddWindow(windows,list[j-1]);
        padAddWindow(windows,scene.keyWindow);
    }
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
    NSArray *legacy=app.windows;
    for(NSUInteger i=legacy.count;i;i--)padAddWindow(windows,legacy[i-1]);
    padAddWindow(windows,app.keyWindow);
#pragma clang diagnostic pop
    return windows;
}
static BOOL padDevice(NSArray *windows){
    UIDevice *device=[UIDevice currentDevice];
    if([ttHardware() hasPrefix:@"iPad"]||device.userInterfaceIdiom==UIUserInterfaceIdiomPad||[device.model hasPrefix:@"iPad"])return YES;
    for(NSUInteger i=0;i<windows.count;i++)
        if(((UIWindow*)windows[i]).traitCollection.userInterfaceIdiom==UIUserInterfaceIdiomPad)return YES;
    return NO;
}
static UIWindow *padSelectWindow(NSArray *windows,UIWindow *previous,UIView **bar,UIViewController **owner){
    UIWindow *fallback=nil;double best=-1;
    *bar=nil;*owner=nil;
    UIViewController *selected=ttSelectedController;
    UIWindow *selectedWindow=selected.viewIfLoaded.window;
    if(selected&&(!selectedWindow||!padWindowUsable(selectedWindow))&&now()-ttSelectionTime<2)return nil;
    if(padWindowUsable(selectedWindow)){
        for(NSUInteger i=0;i<windows.count;i++)if(windows[i]==selectedWindow){
            UIView *b=padVisibleBar(selectedWindow,owner);
            if(b||*owner){*bar=b;return selectedWindow;}
        }
    }
    // Keep a matching current window stable across multiple foreground scenes.
    if(padWindowUsable(previous)){
        for(NSUInteger i=0;i<windows.count;i++)if(windows[i]==previous){
            UIView *b=padVisibleBar(previous,owner);if(b){*bar=b;return previous;}
        }
    }
    for(NSUInteger i=0;i<windows.count;i++){
        UIWindow *w=windows[i];UIViewController *vc=nil;UIView *b=padVisibleBar(w,&vc);
        if(b){*bar=b;*owner=vc;return w;}
        double score=w.bounds.size.width*w.bounds.size.height;
        if(w.isKeyWindow)score*=1.15;
        if(w==previous)score*=1.3;
        if(!fallback||score>best){fallback=w;best=score;}
    }
    if(fallback)*owner=padOwner(nil,fallback);
    return fallback;
}
static UIViewController *padPresenter(UIWindow *w){
    UIViewController *vc=w.rootViewController;
    for(unsigned i=0;vc&&i<30;i++){
        UIViewController *next=vc.presentedViewController;
        if(!next||next==vc||next.isBeingDismissed||next.viewIfLoaded.window!=w)break;
        vc=next;
    }
    return vc;
}
static BOOL padContainsOwner(UIViewController *container,UIViewController *owner){
    for(UIViewController *p=owner;p;p=p.parentViewController)if(p==container)return YES;
    return NO;
}
static BOOL padOwnerReady(UIViewController *owner,UIWindow *w){
    if(!owner||owner.isBeingDismissed||owner.isMovingFromParentViewController)return NO;
    UIViewController *top=padPresenter(w);
    if(top!=w.rootViewController&&!padContainsOwner(top,owner))return NO;
    for(UIViewController *p=owner;p;p=p.parentViewController){
        UIViewController *modal=p.presentedViewController;
        if(modal.viewIfLoaded.window==w&&!padContainsOwner(modal,owner))return NO;
    }
    return YES;
}
static CGRect padFallbackPane(UIWindow *w,UIViewController *owner){
    CGRect safe=padSafeFrame(w),chat=padRect(owner.viewIfLoaded,w);
    return hasArea(chat)?overlap(safe,chat):safe;
}
static CGRect padRescueFrame(CGRect pane){
    return R(right(pane)-64,pane.origin.y+clamp(pane.size.height*.36,52,240),56,38);
}
