#import "PadLayout.h"

static Class padBarCls, padBarContainerCls, padFaceCls, padPlusCls;
static void lookupPad(void){
    lookup();
    if(!padBarCls)padBarCls=NSClassFromString(@"NTAIOChat.NTAIOShortcutBarBaseView")?:NSClassFromString(@"_TtC9NTAIOChat24NTAIOShortcutBarBaseView");
    if(!padBarContainerCls)padBarContainerCls=NSClassFromString(@"AIOLib.AIOShortcutBarContainerViewController")?:NSClassFromString(@"_TtC6AIOLib37AIOShortcutBarContainerViewController");
    if(!padFaceCls)padFaceCls=NSClassFromString(@"NTAIOChat.NTAIOShortcutBarItemEmotionViewController")?:NSClassFromString(@"_TtC9NTAIOChat41NTAIOShortcutBarItemEmotionViewController");
    if(!padPlusCls)padPlusCls=NSClassFromString(@"NTAIOChat.NTAIOShortcutBarItemPlusViewController")?:NSClassFromString(@"_TtC9NTAIOChat38NTAIOShortcutBarItemPlusViewController");
}
static BOOL isPadBar(UIView *v){
    return kind(v,barCls)||kind(v,padBarCls)||kind(v,oldBarCls);
}
static BOOL skipPadTree(UIView *v,int depth,int *remaining){
    return !v||depth>48||--*remaining<0||v.isHidden||v.alpha<.05||!v.isUserInteractionEnabled||
           [v isKindOfClass:[UITableView class]]||[v isKindOfClass:[UICollectionView class]]||
           [v isKindOfClass:[WKWebView class]]||[v isKindOfClass:[UITextView class]];
}
static CGRect padRect(UIView *v,UIWindow *w){
    if(!v||v.window!=w)return R(0,0,0,0);
    CGRect r=overlap([v convertRect:v.bounds toView:w],w.bounds);
    for(UIView *u=v;u&&hasArea(r);u=u.superview){
        if(u.isHidden||u.alpha<.05)return R(0,0,0,0);
        if(u!=v&&u.clipsToBounds)r=overlap(r,[u convertRect:u.bounds toView:w]);
    }
    return r;
}
static CGRect padSafeFrame(UIWindow *w){
    CGRect r=w.bounds;UIEdgeInsets safe=w.safeAreaInsets;
    return R(r.origin.x+safe.left,r.origin.y+safe.top,
             r.size.width-safe.left-safe.right,r.size.height-safe.top-safe.bottom);
}
static BOOL padChatHit(UIViewController *vc,UIWindow *w){
    UIView *v=vc.viewIfLoaded;CGRect r=padRect(v,w);
    if(!hasArea(r))return NO;
    const double xs[]={.18,.5,.82},ys[]={.23,.51,.79};
    for(unsigned j=0;j<3;j++)for(unsigned i=0;i<3;i++){
        UIView *hit=[w hitTest:(CGPoint){r.origin.x+r.size.width*xs[i],r.origin.y+r.size.height*ys[j]} withEvent:nil];
        if(hit==v||[hit isDescendantOfView:v])return YES;
    }
    return NO;
}
static BOOL padChatFits(UIViewController *vc,CGRect bar,UIWindow *w){
    if(!vc||(!isOrdinaryChat(vc)&&!kind(vc,oldChatCls))||vc.isBeingDismissed||vc.isMovingFromParentViewController)return NO;
    if(!padChatHit(vc,w))return NO;
    CGRect r=padRect(vc.viewIfLoaded,w);
    double width=overlap(r,R(bar.origin.x,r.origin.y,bar.size.width,r.size.height)).size.width;
    return width>=high(115,.55*low(bar.size.width,r.size.width))&&r.size.height>=132&&
           midY(bar)>r.origin.y+60&&bar.origin.y<bottom(r)+90;
}
static void padConsiderOwner(UIViewController *vc,UIWindow *w,CGRect bar,UIViewController **found,double *bestArea,BOOL *ambiguous){
    if(!padChatFits(vc,bar,w))return;
    CGRect candidate=padRect(vc.viewIfLoaded,w);double area=candidate.size.width*candidate.size.height;
    double tolerance=high(16,*bestArea*.012);
    if(!*found||area<*bestArea-tolerance){*found=vc;*bestArea=area;*ambiguous=NO;}
    else if(vc!=*found&&__builtin_fabs(area-*bestArea)<=tolerance)*ambiguous=YES;
}
static void padControllerOwners(UIViewController *vc,UIWindow *w,CGRect bar,UIViewController **found,double *bestArea,BOOL *ambiguous,int depth,int *remaining){
    if(!vc||depth>32||--*remaining<0)return;
    padConsiderOwner(vc,w,bar,found,bestArea,ambiguous);
    NSArray *children=ttControllerChildren(vc);
    for(NSUInteger i=0;i<children.count&&*remaining>0;i++)
        padControllerOwners(children[i],w,bar,found,bestArea,ambiguous,depth+1,remaining);
    UIViewController *presented=vc.presentedViewController;
    if(presented!=vc&&presented.viewIfLoaded.window==w)
        padControllerOwners(presented,w,bar,found,bestArea,ambiguous,depth+1,remaining);
}
@protocol TT607LegacyToolbar
- (id)controller;
@end
static UIViewController *padAttachedOwner(UIView *bar,UIWindow *w){
    CGRect r=padRect(bar,w);if(!hasArea(r))return nil;
    for(UIView *u=bar;u&&u!=w;u=u.superview){
        UIResponder *next=u.nextResponder;
        if(![next isKindOfClass:[UIViewController class]])continue;
        for(UIViewController *vc=(UIViewController*)next;vc;vc=vc.parentViewController)
            if(padChatFits(vc,r,w))return vc;
    }
    if(kind(bar,oldBarCls)&&[bar respondsToSelector:@selector(controller)]){
        id vc=[(id<TT607LegacyToolbar>)bar controller];
        if(kind(vc,oldChatCls)&&padChatFits(vc,r,w))return vc;
    }
    return nil;
}
static void padFindSibling(UIView *v,UIWindow *w,CGRect bar,UIViewController **found,double *bestArea,BOOL *ambiguous,int depth,int *remaining){
    if(skipPadTree(v,depth,remaining))return;
    UIResponder *r=v.nextResponder;
    if([r isKindOfClass:[UIViewController class]]){
        UIViewController *vc=(UIViewController*)r;
        if(vc.viewIfLoaded==v)padConsiderOwner(vc,w,bar,found,bestArea,ambiguous);
    }
    NSArray *list=v.subviews;
    for(NSUInteger i=list.count;i&&*remaining>0;i--)
        padFindSibling(list[i-1],w,bar,found,bestArea,ambiguous,depth+1,remaining);
}
static UIViewController *padOwner(UIView *bar,UIWindow *w){
    UIViewController *vc=padAttachedOwner(bar,w);if(vc)return vc;
    CGRect r=bar?padRect(bar,w):R(w.bounds.origin.x,bottom(w.bounds)-45,w.bounds.size.width,45);
    if(!hasArea(r))return nil;
    int limit=220;double bestArea=0;BOOL ambiguous=NO;
    if(ttSelectedController.viewIfLoaded.window==w){
        padControllerOwners(ttSelectedController,w,r,&vc,&bestArea,&ambiguous,0,&limit);
        if(vc&&!ambiguous)return vc;
    }
    padControllerOwners(w.rootViewController,w,r,&vc,&bestArea,&ambiguous,0,&limit);
    if(limit<=0)return nil;
    limit=2100;
    padFindSibling(w,w,r,&vc,&bestArea,&ambiguous,0,&limit);
    // Prefer the smallest matching ordinary-chat pane. Equal-sized candidates
    // remain ambiguous, which prevents sending to the wrong split column.
    return ambiguous||limit<=0?nil:vc;
}
static BOOL padHit(UIView *bar,UIWindow *w,CGPoint p){
    UIView *hit=[w hitTest:p withEvent:nil];
    return hit==bar||[hit isDescendantOfView:bar];
}
typedef struct {CGRect face,plus;__unsafe_unretained UIView *faceView,*plusView;} TTIcons;
static CGRect padGlyph(UIView *v,UIView *container,UIWindow *w,int depth,int *limit){
    if(!v||--*limit<0||depth>8||v.isHidden||v.alpha<.05)return R(0,0,0,0);
    CGRect best=R(0,0,0,0);
    if([v isKindOfClass:[UIImageView class]]){
        CGRect r=padRect(v,w);
        if(r.size.width>=13&&r.size.width<=65&&r.size.height>=13&&r.size.height<=65&&
           padHit(container,w,(CGPoint){midX(r),midY(r)}))return r;
    }
    NSArray *list=v.subviews;
    for(NSUInteger i=0;i<list.count&&*limit>0;i++){
        CGRect r=padGlyph(list[i],container,w,depth+1,limit);
        if(r.size.width*r.size.height>best.size.width*best.size.height)best=r;
    }
    return best;
}
static void padRecordIcon(UIView *v,UIView *bar,UIWindow *w,BOOL face,TTIcons *icons){
    int limit=45;CGRect r=padGlyph(v,bar,w,0,&limit);
    if(!hasArea(r))r=padRect(v,w);
    if(r.size.width<12||r.size.height<12||r.size.height>96||!padHit(bar,w,(CGPoint){midX(r),midY(r)}))return;
    if(face){icons->face=r;icons->faceView=v;}else{icons->plus=r;icons->plusView=v;}
}
static UIView *padLegacyButton(UIView *bar,const char *name){
    Ivar slot=class_getInstanceVariable(oldBarCls,name);if(!slot)return nil;
    id v=object_getIvar(bar,slot);
    return [v isKindOfClass:[UIButton class]]&&[v isDescendantOfView:bar]?v:nil;
}
static void padFindIcons(UIView *v,UIView *bar,UIWindow *w,TTIcons *icons,int depth,int *limit){
    if(depth>15||skipPadTree(v,depth,limit))return;
    UIResponder *r=v.nextResponder;
    BOOL isFace=kind(r,padFaceCls),isPlus=kind(r,padPlusCls);
    if(!isFace&&!isPlus&&(kind(v,iconCls)||[v isKindOfClass:[UIControl class]])){
        NSString *s=v.accessibilityLabel;
        isFace=[s isEqual:@"表情"]||[s isEqual:@"QQ表情"]||[s isEqual:@"Emoji"]||[s isEqual:@"Emojis"];
        isPlus=[s isEqual:@"更多功能"]||[s isEqual:@"更多"]||[s isEqual:@"More"];
    }
    if(isFace&&(!icons->faceView||kind(r,padFaceCls)))padRecordIcon(v,bar,w,YES,icons);
    if(isPlus&&(!icons->plusView||kind(r,padPlusCls)))padRecordIcon(v,bar,w,NO,icons);
    if(icons->faceView&&icons->plusView)return;
    NSArray *list=v.subviews;
    for(NSUInteger i=0;i<list.count&&*limit>0&&!(icons->faceView&&icons->plusView);i++)
        padFindIcons(list[i],bar,w,icons,depth+1,limit);
}
static TTIcons padIcons(UIView *bar,UIWindow *w){
    TTIcons a={0};int limit=250;
    if(kind(bar,oldBarCls)){
        // QQInputbar assigns the emotion assets to rightL and the more assets to rightR.
        padRecordIcon(padLegacyButton(bar,"_rightLButton"),bar,w,YES,&a);
        padRecordIcon(padLegacyButton(bar,"_rightRButton"),bar,w,NO,&a);
    }
    if(!a.faceView||!a.plusView)padFindIcons(bar,bar,w,&a,0,&limit);
    return a;
}
static BOOL padBarExposed(UIView *bar,UIWindow *w,UIViewController *vc){
    CGRect r=padRect(bar,w),pane=vc?padRect(vc.viewIfLoaded,w):w.bounds;
    r=overlap(r,R(pane.origin.x,r.origin.y,pane.size.width,r.size.height));
    if(r.size.width<115||!hasArea(r))return NO;
    if(isPadBar(bar)){
        // The iPad bar can pass touches through its middle. Probe across its visible rows.
        static const double xs[]={.94,.78,.62,.48,.24,.08},ys[]={.78,.52,.25};
        for(unsigned j=0;j<sizeof(ys)/sizeof(*ys);j++)
            for(unsigned i=0;i<sizeof(xs)/sizeof(*xs);i++)
                if(padHit(bar,w,(CGPoint){r.origin.x+xs[i]*r.size.width,r.origin.y+ys[j]*r.size.height}))return YES;
    }
    TTIcons a=padIcons(bar,w);return a.faceView||a.plusView;
}
static UIView *padFindBar(UIView *v,UIWindow *w,UIViewController **owner,int depth,int *remaining){
    // Recognize a toolbar before applying the list-pruning rule. Some host
    // containers may themselves inherit from a scrolling view.
    if(!v||depth>48||--*remaining<0||v.isHidden||v.alpha<.05)return nil;
    BOOL actual=isPadBar(v);
    if(actual){
        UIViewController *vc=padOwner(v,w);
        if(padBarExposed(v,w,vc)){*owner=vc;return v;}
    }
    if([v isKindOfClass:[UITableView class]]||[v isKindOfClass:[UICollectionView class]]||
       [v isKindOfClass:[WKWebView class]]||[v isKindOfClass:[UITextView class]])return nil;
    // Search the real bar before considering its known container view.
    NSArray *list=v.subviews;
    for(NSUInteger i=list.count;i&&*remaining>0;i--){
        UIView *bar=padFindBar(list[i-1],w,owner,depth+1,remaining);if(bar)return bar;
    }
    if(!actual&&kind(v.nextResponder,padBarContainerCls)){
        UIViewController *vc=padOwner(v,w);
        if(padBarExposed(v,w,vc)){*owner=vc;return v;}
    }
    return nil;
}
static UIView *padControllerBar(UIViewController *vc,UIWindow *w,UIViewController **owner,int depth,int *remaining){
    if(!vc||depth>30||--*remaining<0)return nil;
    UIView *v=vc.viewIfLoaded;
    if(v.window==w){
        int nodes=900;UIView *bar=padFindBar(v,w,owner,0,&nodes);if(bar)return bar;
    }
    NSArray *children=ttControllerChildren(vc);
    for(NSUInteger i=children.count;i&&*remaining>0;i--){
        UIView *bar=padControllerBar(children[i-1],w,owner,depth+1,remaining);if(bar)return bar;
    }
    return nil;
}
static UIView *padVisibleBar(UIWindow *w,UIViewController **owner){
    lookupPad();int limit=2600;
    if(ttSelectedController.viewIfLoaded.window==w){
        int nodes=160;UIView *selected=padControllerBar(ttSelectedController,w,owner,0,&nodes);if(selected)return selected;
    }
    UIView *bar=padFindBar(w,w,owner,0,&limit);if(bar)return bar;
    limit=160;return padControllerBar(w.rootViewController,w,owner,0,&limit);
}
static BOOL padInlineClear(UIView *bar,UIView *chat,UIWindow *w,UIButton *button,TTIcons a,CGRect r){
    const double xs[]={1, r.size.width/2, r.size.width-2};
    for(unsigned i=0;i<sizeof(xs)/sizeof(*xs);i++){
        CGPoint p={r.origin.x+xs[i],midY(r)};
        UIView *hit=[w hitTest:p withEvent:nil];
        if(hit==button||[hit isDescendantOfView:button])continue;
        if(!hit||!(hit==chat||hit==bar||[hit isDescendantOfView:bar]||[bar isDescendantOfView:hit]))return NO;
        for(UIView *u=hit;u&&u!=bar&&[u isDescendantOfView:bar];u=u.superview){
            // Stretched face and plus wrappers may claim the empty gap. Their
            // visible glyphs and surrounding targets are already excluded.
            if(u==a.faceView||u==a.plusView||[u isDescendantOfView:a.faceView]||[u isDescendantOfView:a.plusView])break;
            if(kind(u,iconCls)||[u isKindOfClass:[UIControl class]]||isInput(u))return NO;
        }
    }
    return YES;
}
static CGRect padAnchor(UIView *bar,UIView *chat,UIWindow *w,UIButton *button,CGRect pane,CGRect r,BOOL *floating){
    TTIcons a=padIcons(bar,w);
    CGRect visibleRow=overlap(r,R(pane.origin.x,r.origin.y,pane.size.width,r.size.height));
    CGRect frame=padInlineFrame(visibleRow,a.face,a.plus);
    if(hasArea(frame)&&padInlineClear(bar,chat,w,button,a,frame)){*floating=NO;return frame;}
    *floating=YES;return padFloatingFrame(pane,r,a.face,a.plus);
}
