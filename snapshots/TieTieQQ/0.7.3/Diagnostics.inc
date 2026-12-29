// Local structural diagnostics. Never read labels, message text, chat titles,
// account identifiers, selected files or image bytes into this report.
static NSArray *diagRect(CGRect r){return @[@((NSInteger)r.origin.x),@((NSInteger)r.origin.y),@((NSInteger)r.size.width),@((NSInteger)r.size.height)];}
static NSString *diagClass(id object){return object?NSStringFromClass([object class]):@"none";}
static NSArray *diagParents(id object){
    NSMutableArray *names=[NSMutableArray new];Class c=[object class];
    for(unsigned i=0;c&&i<12;i++,c=class_getSuperclass(c))[names addObject:NSStringFromClass(c)];
    return names;
}
static void diagControllers(UIViewController *vc,UIWindow *w,NSMutableArray *rows,int depth,int *remaining){
    if(!vc||depth>30||--*remaining<0||rows.count>=100)return;
    UIView *v=vc.viewIfLoaded;
    [rows addObject:@{@"class":diagClass(vc),@"frame":diagRect(padRect(v,w)),@"depth":@(depth),
                     @"ordinary":@(isOrdinaryChat(vc)),@"legacy":@(kind(vc,oldChatCls))}];
    NSArray *children=ttControllerChildren(vc);
    for(NSUInteger i=0;i<children.count&&*remaining>0;i++)diagControllers(children[i],w,rows,depth+1,remaining);
    UIViewController *p=vc.presentedViewController;
    if(p!=vc&&p.viewIfLoaded.window==w)diagControllers(p,w,rows,depth+1,remaining);
}
static void diagViews(UIView *v,UIWindow *w,NSMutableArray *rows,int depth,int *remaining){
    if(!v||depth>48||--*remaining<0||rows.count>=220)return;
    NSString *name=diagClass(v);
    {
        [rows addObject:@{@"class":name,@"superclasses":diagParents(v),@"frame":diagRect(padRect(v,w)),
                         @"responder":diagClass(v.nextResponder),@"depth":@(depth),@"hidden":@(v.hidden),@"interactive":@(v.userInteractionEnabled)}];
    }
    if(v.hidden||v.alpha<.05)return;
    if([v isKindOfClass:[UITableView class]]||[v isKindOfClass:[UICollectionView class]]||
       [v isKindOfClass:[WKWebView class]]||[v isKindOfClass:[UITextView class]])return;
    NSArray *children=v.subviews;
    for(NSUInteger i=children.count;i&&*remaining>0;i--)diagViews(children[i-1],w,rows,depth+1,remaining);
}
static NSURL *diagURL(void){
    NSURL *docs=[fm() URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
    return [docs URLByAppendingPathComponent:@"TieTieQQ-diagnostics.json" isDirectory:NO];
}
static void diagObservedWindow(UIWindow *w,NSMutableArray *rows){
    if(!w||rows.count>=16)return;
    [rows addObject:@{@"class":diagClass(w),@"root":diagClass(w.rootViewController),@"frame":diagRect(w.bounds),
                     @"hidden":@(w.hidden),@"key":@(w.isKeyWindow),@"level":@((NSInteger)w.windowLevel),
                     @"eligible":@(padWindowUsable(w)),@"sceneState":@(w.windowScene?((UIWindowScene*)w.windowScene).activationState:-1)}];
}
static NSArray *diagObservedWindows(void){
    UIApplication *app=[UIApplication sharedApplication];NSMutableArray *rows=[NSMutableArray new];
    NSArray *scenes=app.connectedScenes.allObjects;
    for(NSUInteger i=0;i<scenes.count&&rows.count<16;i++){
        UIWindowScene *scene=scenes[i];if(![scene isKindOfClass:[UIWindowScene class]])continue;
        NSArray *list=scene.windows;for(NSUInteger j=0;j<list.count&&rows.count<16;j++)diagObservedWindow(list[j],rows);
    }
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
    NSArray *legacy=app.windows;for(NSUInteger i=0;i<legacy.count&&rows.count<16;i++)diagObservedWindow(legacy[i],rows);
    diagObservedWindow(app.keyWindow,rows);
#pragma clang diagnostic pop
    return rows;
}
static NSData *diagData(NSString *status,NSString *exception,UIWindow *selected,UIView *bar,UIViewController *owner,UIButton *button,BOOL tablet,BOOL supported,BOOL verified){
    lookupPad();NSBundle *app=[NSBundle mainBundle];UIDevice *device=[UIDevice currentDevice];
    NSMutableArray *windows=[NSMutableArray new];NSArray *all=padWindows();
    for(NSUInteger i=0;i<all.count&&i<6;i++){
        UIWindow *w=all[i];NSMutableArray *controllers=[NSMutableArray new],*views=[NSMutableArray new];
        int c=180,v=2600;diagControllers(w.rootViewController,w,controllers,0,&c);diagViews(w,w,views,0,&v);
        if(ttSelectedController.viewIfLoaded.window==w)diagControllers(ttSelectedController,w,controllers,0,&c);
        [windows addObject:@{@"class":diagClass(w),@"root":diagClass(w.rootViewController),@"frame":diagRect(w.bounds),
                             @"key":@(w.isKeyWindow),@"level":@((NSInteger)w.windowLevel),@"selected":@(w==selected),
                             @"sceneState":@(w.windowScene?((UIWindowScene*)w.windowScene).activationState:-1),
                             @"traitIdiom":@(w.traitCollection.userInterfaceIdiom),@"controllers":controllers,@"views":views,
                             @"controllerBudgetRemaining":@(c),@"viewBudgetRemaining":@(v)}];
    }
    ttCaptureStructure(windows,status);
    NSMutableArray *parents=[NSMutableArray new];
    for(UIView *u=bar;u&&parents.count<30;u=u.superview)
        [parents addObject:@{@"class":diagClass(u),@"frame":diagRect(padRect(u,selected)),@"responder":diagClass(u.nextResponder)}];
    NSDictionary *report=@{@"plugin":@"0.7.3",@"referenceQQBuild":@"9.1.25.607",@"loaded":@(YES),@"status":status?:@"unknown",@"lastExceptionClass":exception?:@"none",
        @"bundle":app.bundleIdentifier?:@"unknown",@"qqVersion":[app objectForInfoDictionaryKey:@"CFBundleShortVersionString"]?:@"unknown",
        @"qqBuild":[app objectForInfoDictionaryKey:@"CFBundleVersion"]?:@"unknown",
        @"executable":[app objectForInfoDictionaryKey:@"CFBundleExecutable"]?:@"unknown",
        @"system":device.systemVersion?:@"unknown",@"model":device.model?:@"unknown",@"hardware":ttHardware(),@"deviceIdiom":@(device.userInterfaceIdiom),
        @"hooks":ttHooksState(),@"settingsRowsCreated":@(ttSettingsRows),@"selectedController":diagClass(ttSelectedController),
        @"events":ttEvents?:[NSArray new],@"snapshots":ttSnapshots?:[NSArray new],
        @"usingPad":@(tablet),@"supportedQQVersion":@(supported),@"verifiedContext":@(verified),@"uptimeSeconds":@((NSInteger)now()),
        @"applicationState":@([UIApplication sharedApplication].applicationState),@"observedWindows":diagObservedWindows(),
        @"bar":diagClass(bar),@"owner":diagClass(owner),@"barAncestors":parents,
        @"buttonAttached":@(button.superview!=nil),@"buttonHidden":@(button.hidden),
        @"buttonFrame":diagRect(button?button.frame:R(0,0,0,0)),@"windows":windows,
        @"privacy":@"Local only. Contains class names, geometry and version information. No chat text, contacts, account identifiers, filenames or images."};
    return [NSJSONSerialization dataWithJSONObject:report options:1 error:0];
}
