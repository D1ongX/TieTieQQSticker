// QQ 9.1.25.607. All UIKit queries and actions run on the main thread.
static double low(double a,double b){return a<b?a:b;}
static double high(double a,double b){return a>b?a:b;}
static double clamp(double x,double a,double b){return high(a,low(x,b));}
static CGRect R(double x,double y,double w,double h){return (CGRect){{x,y},{w,h}};}
static double midX(CGRect r){return r.origin.x+r.size.width/2;}
static double midY(CGRect r){return r.origin.y+r.size.height/2;}
static double right(CGRect r){return r.origin.x+r.size.width;}
static double bottom(CGRect r){return r.origin.y+r.size.height;}
static BOOL inside(CGPoint p,CGRect r){return p.x>=r.origin.x&&p.x<right(r)&&p.y>=r.origin.y&&p.y<bottom(r);}
static double now(void){return [NSProcessInfo processInfo].systemUptime;}
static void mainBlock(void(^f)(void)){[[NSOperationQueue mainQueue] addOperationWithBlock:f];}
static UIWindow *keyWindow(void){
    UIApplication *app=[UIApplication sharedApplication];if(app.applicationState!=UIApplicationStateActive)return nil;
    NSArray *scenes=app.connectedScenes.allObjects;UIWindow *w=nil;
    for(NSUInteger i=0;i<scenes.count;i++){
        UIWindowScene *s=scenes[i];if(![s isKindOfClass:[UIWindowScene class]]||s.activationState!=UISceneActivationStateForegroundActive)continue;
        UIWindow *x=s.keyWindow;if(!x||x.hidden||!x.rootViewController||x.windowLevel!=0)continue;
        if(w&&w!=x)return nil;w=x;
    }
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
    if(!w)w=app.keyWindow;
#pragma clang diagnostic pop
    return w.isKeyWindow&&w.rootViewController&&!w.hidden&&w.windowLevel==0?w:nil;
}
static BOOL visible(UIView *v,UIWindow *w){
    if(!w||!v||v.window!=w||v.bounds.size.width<1||v.bounds.size.height<1)return NO;
    for(UIView *u=v;u;u=u.superview)if(u.hidden||u.alpha<0.05||!u.userInteractionEnabled)return NO;
    CGRect r=[v convertRect:v.bounds toView:w];return inside((CGPoint){midX(r),midY(r)},w.bounds);
}
static BOOL exposed(UIView *v,UIWindow *w){
    if(!visible(v,w))return NO;
    CGRect r=[v convertRect:v.bounds toView:w];UIView *hit=[w hitTest:(CGPoint){midX(r),midY(r)} withEvent:nil];
    return hit==v||[hit isDescendantOfView:v];
}
static BOOL kind(id v,Class c){return c&&[v isKindOfClass:c];}
static BOOL isOrdinaryChat(UIViewController *v){
    NSString *s=NSStringFromClass(v.class);
    return [s isEqual:@"C2CAIOChat.C2CAIOChatViewController"]||[s isEqual:@"GroupAIOChat.GroupAIOChatViewController"]||
           [s isEqual:@"_TtC10C2CAIOChat24C2CAIOChatViewController"]||[s isEqual:@"_TtC12GroupAIOChat26GroupAIOChatViewController"]||
           kind(v,NSClassFromString(@"C2CAIOChat.C2CAIOChatViewController"))||
           kind(v,NSClassFromString(@"GroupAIOChat.GroupAIOChatViewController"));
}
static Class barCls,oldBarCls,inputCls,oldInputCls,chatCls,oldChatCls,iconCls;
static void lookup(void){
    if(!barCls)barCls=NSClassFromString(@"AIOLib.AIOShortcutBarBaseView")?:NSClassFromString(@"_TtC6AIOLib22AIOShortcutBarBaseView");
    if(!inputCls)inputCls=NSClassFromString(@"AIOLib.AIOInputTextView")?:NSClassFromString(@"_TtC6AIOLib16AIOInputTextView");
    if(!chatCls)chatCls=NSClassFromString(@"AIOLib.AIOBaseChatViewController")?:NSClassFromString(@"_TtC6AIOLib25AIOBaseChatViewController");
    if(!iconCls)iconCls=NSClassFromString(@"AIOLib.AIOShortcutBarItemIconView")?:NSClassFromString(@"_TtC6AIOLib26AIOShortcutBarItemIconView");
    if(!oldBarCls)oldBarCls=NSClassFromString(@"QQInputbar");
    if(!oldInputCls)oldInputCls=NSClassFromString(@"QQInputTextView");
    if(!oldChatCls)oldChatCls=NSClassFromString(@"QQBaseChatViewController");
}
static UIViewController *chatOwner(UIView *bar){
    for(UIView *node=bar;node;node=node.superview){
        UIResponder *candidate=node.nextResponder;
        if([candidate isKindOfClass:[UIViewController class]]&&((kind(candidate,chatCls)&&isOrdinaryChat((UIViewController*)candidate))||kind(candidate,oldChatCls)))return (UIViewController*)candidate;
    }
    return nil;
}
static BOOL isInput(UIView *v){return (kind(v,inputCls)||kind(v,oldInputCls))&&[v isKindOfClass:[UITextView class]];}
// Do not descend into message lists, other web views or nonvisible pages.
static UIView *findView(UIView *node,BOOL findBar,UIWindow *w,int depth,int *remaining){
    if(!node||depth>44||--*remaining<0||node.hidden||node.alpha<0.05||!node.userInteractionEnabled)return nil;
    if(findBar&&(kind(node,barCls)||kind(node,oldBarCls))&&exposed(node,w)&&chatOwner(node))return node;
    if(!findBar&&isInput(node)&&exposed(node,w))return node;
    if([node isKindOfClass:[UITableView class]]||[node isKindOfClass:[UICollectionView class]]||[node isKindOfClass:[WKWebView class]]||[node isKindOfClass:[UITextView class]])return nil;
    NSArray *list=node.subviews;
    for(NSUInteger i=list.count;i&&*remaining>0;i--){UIView *result=findView(list[i-1],findBar,w,depth+1,remaining);if(result)return result;}
    return nil;
}
static UIView *visibleBar(UIWindow *w){int limit=1150;lookup();return findView(w,YES,w,0,&limit);}
static UITextView *visibleInput(UIView *bar){int limit=170;return (UITextView*)findView(bar,NO,bar.window,0,&limit);}
static void findIcons(UIView *v,UIView *canvas,UIView **face,UIView **more,int depth,int *limit){
    if(--*limit<0||depth>12||v.hidden||v.alpha<0.05||[v isKindOfClass:[UITextView class]]||[v isKindOfClass:[WKWebView class]])return;
    UIResponder *r=v.nextResponder;
    if([r isKindOfClass:[UIViewController class]]&&v.bounds.size.width>12&&v.bounds.size.width<110){
        NSString *name=NSStringFromClass(r.class);
        if([name isEqual:@"NTAIOChat.NTAIOShortcutBarItemEmotionViewController"]) *face=v;
        if([name isEqual:@"NTAIOChat.NTAIOShortcutBarItemPlusViewController"]) *more=v;
    }
    NSArray *list=v.subviews;
    for(NSUInteger i=0;i<list.count&&*limit>0&&(!*face||!*more);i++)findIcons(list[i],canvas,face,more,depth+1,limit);
}
static BOOL gapFree(UIView *canvas,UIView *bar,UIView *face,UIView *plus,double x,double y){
    CGRect p=[canvas convertRect:R(x,y,1,1) toView:bar];UIView *v=[bar hitTest:p.origin withEvent:nil];
    for(UIView *u=v;u&&u!=bar;u=u.superview)if(u==face||u==plus||kind(u,iconCls)||[u isKindOfClass:[UIControl class]]||isInput(u))return NO;
    return YES;
}
static CGRect anchor(UIView *bar,UIView *host,BOOL *floating){
    CGRect r=[bar convertRect:bar.bounds toView:host];UIView *face=nil,*plus=nil;int limit=160;
    findIcons(bar,host,&face,&plus,0,&limit);
    if(face&&plus){
        CGRect a=[face convertRect:face.bounds toView:host],b=[plus convertRect:plus.bounds toView:host];
        double space=b.origin.x-right(a),width=low(34,space-2),x=(right(a)+b.origin.x)/2,y=(midY(a)+midY(b))/2;
        if(width>=24&&midX(b)-midX(a)>=48&&__builtin_fabs(midY(a)-midY(b))<6&&inside((CGPoint){x,y},r)&&
           gapFree(host,bar,face,plus,x,y)&&gapFree(host,bar,face,plus,x-width/2+1,y)&&gapFree(host,bar,face,plus,x+width/2-1,y)){
            *floating=NO;return R(x-width/2,y-17,width,34);
        }
    }
    *floating=YES;return R(low(right(r),host.bounds.size.width-host.safeAreaInsets.right)-47,high(host.safeAreaInsets.top+6,r.origin.y-43),38,38);
}
// A reference to the visible controller's existing typed context is used only for
// the explicit confirmation. Never manufacture contacts or persist their fields.
@protocol TT607Chat
- (NSString *)chatTitle;
- (int)chatType;
@end
@protocol TT607Face
- (void)setContext:(id)ctx;
- (id)context;
- (void)sendWisdomPicWithImageData:(NSData *)data;
@end
static id displayedChat(UIViewController *owner){
    if(!owner||!isOrdinaryChat(owner))return nil;
    Class base=NSClassFromString(@"NTBaseAIO.NTAIOChatBaseViewController")?:NSClassFromString(@"_TtC9NTBaseAIO27NTAIOChatBaseViewController");
    if(!kind(owner,base))return nil;
    Ivar item=class_getInstanceVariable(base,"chatContext");if(!item)return nil;
    long off=ivar_getOffset(item);if(off<8||off%8||((NSUInteger)off+8)>class_getInstanceSize(base))return nil;
    id ctx=object_getIvar(owner,item);
    Class typeClass=NSClassFromString(@"AIOChatParameter.AIOChatContext")?:NSClassFromString(@"_TtC16AIOChatParameter14AIOChatContext");
    if(!kind(ctx,typeClass)||![ctx respondsToSelector:@selector(chatTitle)]||![ctx respondsToSelector:@selector(chatType)])return nil;
    int type=[(id<TT607Chat>)ctx chatType];return type==1||type==2?ctx:nil;
}
static NSString *displayTitle(id ctx){
    NSString *s=[(id<TT607Chat>)ctx chatTitle];
    if(![s isKindOfClass:[NSString class]]||!s.length||s.length>120||[s containsString:@"\n"]||[s containsString:@"\r"])return nil;
    return s;
}
static id faceHandler(void){
    Class cls=NSClassFromString(@"NTFaceSendHandler");if(!cls)return nil;
    id h=[[cls alloc] init];
    return [h respondsToSelector:@selector(setContext:)]&&[h respondsToSelector:@selector(context)]&&[h respondsToSelector:@selector(sendWisdomPicWithImageData:)]?h:nil;
}
