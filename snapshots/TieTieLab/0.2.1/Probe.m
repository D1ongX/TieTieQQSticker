// Private, manual on-device layout measurements using public UIKit only.
#if __has_include(<UIKit/UIKit.h>)
#import <UIKit/UIKit.h>
#else
#import "Minimal.h"
#endif
static CGRect box(double x,double y,double w,double h){return (CGRect){{x,y},{w,h}};}
static int rnd(double v){return (int)(v>=0?v+0.5:v-0.5);}
static NSArray *rect(CGRect r){return @[@(rnd(r.origin.x)),@(rnd(r.origin.y)),@(rnd(r.size.width)),@(rnd(r.size.height))];}
static NSString *build(void){return [[NSBundle mainBundle] objectForInfoDictionaryKey:@"CFBundleVersion"];}
static BOOL valid(UIWindow *w){return w && w.isKeyWindow && w.rootViewController && !w.hidden && w.windowLevel==0 && w.bounds.size.width>=200;}
static UIWindow *activeWindow(void){
    UIApplication *a=[UIApplication sharedApplication];if(a.applicationState!=UIApplicationStateActive)return nil;
    NSArray *scenes=a.connectedScenes.allObjects;
    UIWindow *found=nil;
    for(NSUInteger i=0;i<scenes.count;i++){
        UIWindowScene *s=scenes[i];if(![s isKindOfClass:[UIWindowScene class]] || s.activationState!=UISceneActivationStateForegroundActive)continue;
        if(valid(s.keyWindow)){if(found)return nil;found=s.keyWindow;}
    }
    if(found)return found;
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
    UIWindow *legacy=a.keyWindow;
#pragma clang diagnostic pop
    return valid(legacy)?legacy:nil;
}
static void later(double,void(^)(void));
static UILabel *note(UIWindow *w, CGRect frame, NSString *text, UIColor *color, double seconds) {
    UILabel *l=[[UILabel alloc] initWithFrame:frame];
    l.userInteractionEnabled=NO;l.backgroundColor=color;l.textColor=[UIColor whiteColor];
    l.textAlignment=NSTextAlignmentCenter;l.numberOfLines=2;l.text=text;
    [w addSubview:l];
    later(seconds,^{[l removeFromSuperview];});
    return l;
}
static void later(double t,void(^f)(void)){
    [NSTimer scheduledTimerWithTimeInterval:t repeats:NO block:^(NSTimer *timer){f();}];
}
@interface TTLabProbe021:NSObject
@property(nonatomic,strong) UIButton *badge;
@property(nonatomic,strong) UIView *mask;
@property(nonatomic,strong) UILabel *hint;
@property(nonatomic,strong) NSDictionary *first;
@property(nonatomic,strong) NSMutableArray *runs;
@property(nonatomic,strong) NSTimer *timer;
@property(nonatomic,assign) BOOL disabled;
-(void)show;
-(void)finish:(NSString*)reason;
-(void)mount;
-(void)idle;
@end
static TTLabProbe021 *owner;
@implementation TTLabProbe021
-(void)launch {
    self.runs=[NSMutableArray new];
    NSNotificationCenter *n=[NSNotificationCenter defaultCenter];
    [n addObserver:self selector:@selector(active:) name:UIApplicationDidBecomeActiveNotification object:nil];
    [n addObserver:self selector:@selector(active:) name:UIWindowDidBecomeKeyNotification object:nil];
    [n addObserver:self selector:@selector(inactive:) name:UIApplicationWillResignActiveNotification object:nil];
    [self active:nil];
}
-(void)active:(NSNotification*)n {if(!self.disabled)later(0.65,^{[self mount];});}
-(void)inactive:(NSNotification*)n {
    [self finish:@"interrupted"];
    [self.badge removeFromSuperview];
}
-(void)mount {
    if(self.disabled)return;
    UIWindow *w=activeWindow();if(!w)return;
    if(![build() isEqualToString:@"21"])return;
    if(self.badge.window && self.badge.window!=w)[self finish:@"window_changed"];
    if(!self.badge){
        UIButton *b=[[UIButton alloc] initWithFrame:box(0,0,78,40)];
        b.autoresizingMask=UIViewAutoresizingFlexibleLeftMargin;
        [b setTitleColor:[UIColor whiteColor] forState:UIControlStateNormal];
        [b addTarget:self action:@selector(show) forControlEvents:UIControlEventTouchUpInside];
        self.badge=b;
    }
    if(self.badge.window!=w){
        [self.badge removeFromSuperview];
        self.badge.frame=box(w.bounds.size.width-w.safeAreaInsets.right-84,w.safeAreaInsets.top+56,78,40);
        [w addSubview:self.badge];
    }
    if(!self.mask)[w bringSubviewToFront:self.badge];
    [self idle];
}
-(void)idle {
    self.badge.backgroundColor=[UIColor systemBlueColor];
    [self.badge setTitle:[NSString stringWithFormat:@"贴测 %lu",(unsigned long)self.runs.count] forState:UIControlStateNormal];
}
-(void)addRun:(NSDictionary*)rec {
    if(self.runs.count>=12)[self.runs removeObjectAtIndex:0];
    [self.runs addObject:rec];
}
-(void)finish:(NSString*)reason {
    [self.timer invalidate];self.timer=nil;

    [self.mask removeFromSuperview];self.mask=nil;self.hint=nil;self.first=nil;
    [self idle];
}
-(void)calibrate {
    UIWindow *w=self.badge.window;if(!valid(w)||self.mask)return;
    self.mask=[[UIView alloc] initWithFrame:w.bounds];self.mask.backgroundColor=[UIColor colorWithWhite:0 alpha:0.10];
    self.mask.autoresizingMask=UIViewAutoresizingFlexibleWidth|UIViewAutoresizingFlexibleHeight;
    self.hint=[[UILabel alloc] initWithFrame:box(8,w.safeAreaInsets.top+6,w.bounds.size.width-16,68)];
    self.hint.autoresizingMask=UIViewAutoresizingFlexibleWidth;self.hint.textAlignment=NSTextAlignmentCenter;self.hint.numberOfLines=3;
    self.hint.textColor=[UIColor whiteColor];self.hint.backgroundColor=[UIColor systemBlueColor];
    self.hint.text=@"① 点 下方的笑脸中心\n点蓝条取消 · 20 秒后退出";
    [self.mask addSubview:self.hint];[self.mask addGestureRecognizer:[[UITapGestureRecognizer alloc] initWithTarget:self action:@selector(measure:)]];
    [w addSubview:self.mask];
    self.timer=[NSTimer scheduledTimerWithTimeInterval:20 repeats:NO block:^(NSTimer *timer){[self finish:@"timeout"];}];
}
-(void)measure:(UITapGestureRecognizer*)tap {
    UIWindow *w=self.mask.window;
    if(!valid(w)){[self finish:@"cancel"];return;}
    CGPoint p=[tap locationInView:w];
    if(p.y<=w.safeAreaInsets.top+74){[self finish:@"cancel"];return;}
    if(p.y<w.bounds.size.height*0.28)return;
    // Only the two taps on this dedicated mask are measured. No touches are forwarded.
    self.mask.hidden=YES;
    UIView *hit=[w hitTest:p withEvent:nil];
    self.mask.hidden=NO;
    if(!hit || hit==w || hit==self.badge || hit==self.mask)return;
    UIView *v=hit;
    for(int i=0;i<7 && v && v!=w && ![v isKindOfClass:[UIControl class]];i++)v=v.superview;
    BOOL control=v && [v isKindOfClass:[UIControl class]];
    if(!control)v=hit;
    CGRect f=[v convertRect:v.bounds toView:w];
    NSDictionary *m=@{@"bounds":rect(f),@"kind":control?@"control":@"view",@"manualPoint":@[@(rnd(p.x)),@(rnd(p.y))],@"window":rect(w.bounds)};
    if(!self.first){self.first=m;self.hint.text=@"② 点右边的加号中心\n点蓝条取消";return;}
    NSArray *xy=self.first[@"manualPoint"];
    double dx=p.x-[xy[0] doubleValue],dy=p.y-[xy[1] doubleValue];
    if(dx<12 || dx>200 || dy>22 || dy< -22 || ![self.first[@"window"] isEqual:m[@"window"]]){
        self.first=nil;self.hint.text=@"位置不匹配，请重新点笑脸\n点蓝条取消";return;
    }
    // No forwarding of taps or editing existing controls. A temporary label is a visual guide only.
    NSDictionary *smile=self.first;
    NSArray *r=smile[@"bounds"];
    double sx=[r[0] doubleValue],sy=[r[1] doubleValue],sw=[r[2] doubleValue],sh=[r[3] doubleValue];
    double gap=f.origin.x-sx-sw,mid=sx+sw/2,dist=f.origin.x+f.size.width/2-mid;
    double cy=sy+sh/2,offset=f.origin.y+f.size.height/2-cy;
    BOOL known=control && [smile[@"kind"] isEqualToString:@"control"] && sw>0 && sh>0 && f.size.width>0 && f.size.height>0 && dist>0 && dist<220 && offset>-22 && offset<22;
    double width=dist/2<34?dist/2:34;
    if(width>gap)width=gap;
    double x=mid+(dist/2<34?dist/2:34)-width/2;
    if(x<sx+sw)x=sx+sw;
    if(x+width>f.origin.x)x=f.origin.x-width;
    BOOL preview=known && width>=25 && x>=0 && x+width<=w.bounds.size.width && cy>=14 && cy+14<=w.bounds.size.height;
    [self addRun:@{@"mode":@"toolbar",@"smile":smile,@"plus":m,@"preview":@(preview)}];
    [self finish:@"done"];
    NSString *result=known?[NSString stringWithFormat:@"按钮间隔约 %d pt · %@",rnd(gap),preview?@"蓝色“贴”预览 4 秒":@"暂不放置"]:@"未识别两个独立控件 · 已记下点位";
    if(preview)note(w,box(x+0.5,cy-14,width-1,28),@"贴",[UIColor systemBlueColor],4);
    note(w,box(8,w.safeAreaInsets.top+2,w.bounds.size.width-16,48),result,[UIColor systemBlueColor],4);
}
-(void)show {
    if(self.mask)return;
    [self calibrate];
}
@end
__attribute__((constructor)) static void ttStart(void){
    @autoreleasepool {
        [[NSOperationQueue mainQueue] addOperationWithBlock:^{
            if(![[NSBundle mainBundle].bundleIdentifier isEqualToString:@"local.tietie.loadlab"] || ![[[NSBundle mainBundle] objectForInfoDictionaryKey:@"CFBundleShortVersionString"] isEqualToString:@"0.2.1"])return;
            if(owner)return;
            owner=[TTLabProbe021 new];[owner launch];
        }];
    }
}

