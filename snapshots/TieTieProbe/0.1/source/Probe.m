// Private, manual on-device layout measurements using public UIKit only.
#if __has_include(<UIKit/UIKit.h>)
#import <UIKit/UIKit.h>
#else
#import "Minimal.h"
#endif
static CGRect box(double x,double y,double w,double h){return (CGRect){{x,y},{w,h}};}
static double now(void){return [NSProcessInfo processInfo].systemUptime;}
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
static UIViewController *front(UIWindow *w){
    UIViewController *v=w.rootViewController;
    for(int i=0;i<12 && v.presentedViewController;i++)v=v.presentedViewController;
    return v;
}
static void later(double t,void(^f)(void)){
    [NSTimer scheduledTimerWithTimeInterval:t repeats:NO block:^(NSTimer *timer){f();}];
}
static void option(UIAlertController *a,NSString *title,NSInteger style,void(^f)(void)){
    [a addAction:[UIAlertAction actionWithTitle:title style:style handler:^(UIAlertAction *action){if(f)later(0.45,f);}]];
}
typedef struct {int nodes,grids,lists,buttons,selected,cut;} Counts;
static void countViews(UIView *v,UIView *ignore,UIView *mark,int depth,Counts *c){
    if(!v || v==ignore || v==mark || v.hidden || v.alpha<0.05)return;
    if(depth>36 || c->nodes>=900){c->cut=1;return;}
    c->nodes++;
    if([v isKindOfClass:[UICollectionView class]])c->grids++;
    if([v isKindOfClass:[UITableView class]])c->lists++;
    if([v isKindOfClass:[UIButton class]]){c->buttons++;if(((UIButton*)v).selected)c->selected++;}
    NSArray *kids=v.subviews;
    for(NSUInteger i=0;i<kids.count;i++){
        if(c->nodes>=900 || i>=200){c->cut=1;break;}
        countViews(kids[i],ignore,mark,depth+1,c);
    }
}
@interface TTLayoutProbe607:NSObject
@property(nonatomic,strong) UIButton *badge;
@property(nonatomic,strong) UIButton *mark;
@property(nonatomic,strong) NSMutableArray *marks;
@property(nonatomic,strong) UIView *mask;
@property(nonatomic,strong) UILabel *hint;
@property(nonatomic,strong) NSDictionary *first;
@property(nonatomic,strong) NSMutableArray *runs;
@property(nonatomic,strong) NSMutableArray *timeline;
@property(nonatomic,strong) NSString *mode;
@property(nonatomic,strong) NSTimer *timer;
@property(nonatomic,assign) double began;
@property(nonatomic,assign) BOOL disabled;
-(void)show;
-(void)finish:(NSString*)reason;
-(void)sample;
-(void)mount;
-(void)idle;
@end
static TTLayoutProbe607 *owner;
@implementation TTLayoutProbe607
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
    if(!self.mode)[self idle];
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
    [self.mark removeFromSuperview];self.mark=nil;
    [self.mask removeFromSuperview];self.mask=nil;self.hint=nil;self.first=nil;
    if(self.mode && self.timeline){
        [self addRun:@{@"mode":self.mode,@"end":reason,@"ms":@(rnd(1000*(now()-self.began))),@"samples":self.timeline,@"beforeSendMs":self.marks}];
    }
    self.mode=nil;self.timeline=nil;self.marks=nil;[self idle];
}
-(void)sample {
    UIWindow *w=self.badge.window;
    if(!self.mode || !self.timeline)return;
    if(!valid(w) || [UIApplication sharedApplication].applicationState!=UIApplicationStateActive){[self finish:@"interrupted"];return;}
    double elapsed=now()-self.began;
    if(elapsed>=45 || self.timeline.count>=150){[self finish:@"timeout"];return;}
    Counts c={0};countViews(w,self.badge,self.mark,0,&c);
    UIViewController *top=front(w);
    NSString *surface=[top isKindOfClass:[UIImagePickerController class]]?@"system_image_picker":
        [top isKindOfClass:[UIDocumentPickerViewController class]]?@"file_picker":
        [top isKindOfClass:[UIAlertController class]]?@"alert":top==w.rootViewController?@"root":@"presented";
    NSDictionary *state=@{@"surface":surface,@"grids":@(c.grids),@"lists":@(c.lists),@"buttons":@(c.buttons),@"selected":@(c.selected),@"limited":@(c.cut),@"window":rect(w.bounds)};
    NSDictionary *last=self.timeline.lastObject;
    if(![state isEqual:last[@"ui"]]) [self.timeline addObject:@{@"ms":@(rnd(elapsed*1000)),@"ui":state}];
    if(self.mark)[w bringSubviewToFront:self.mark];
    [w bringSubviewToFront:self.badge];
    [self.badge setTitle:[NSString stringWithFormat:@"停 %d秒",45-(int)elapsed] forState:UIControlStateNormal];
}
-(void)markBefore {
    if(!self.mode || self.marks.count>0)return;
    [self sample];if(!self.mode)return;
    [self.marks addObject:@(rnd(1000*(now()-self.began)))];
    [self.mark setTitle:@"已标记" forState:UIControlStateNormal];
}
-(void)begin:(NSString*)mode {
    if(!valid(self.badge.window) || self.mode || self.mask)return;
    self.mode=mode;self.began=now();self.timeline=[NSMutableArray new];self.badge.backgroundColor=[UIColor systemRedColor];
    self.marks=[NSMutableArray new];
    CGRect r=self.badge.frame;r.origin.x-=84;
    self.mark=[[UIButton alloc] initWithFrame:r];self.mark.autoresizingMask=UIViewAutoresizingFlexibleLeftMargin;
    self.mark.backgroundColor=[UIColor systemOrangeColor];[self.mark setTitle:@"发前标记" forState:UIControlStateNormal];
    [self.mark setTitleColor:[UIColor whiteColor] forState:UIControlStateNormal];
    [self.mark addTarget:self action:@selector(markBefore) forControlEvents:UIControlEventTouchUpInside];
    [self.badge.window addSubview:self.mark];
    self.timer=[NSTimer scheduledTimerWithTimeInterval:0.35 repeats:YES block:^(NSTimer *timer){[self sample];}];
    [self sample];
}
-(void)calibrate {
    UIWindow *w=self.badge.window;if(!valid(w)||self.mode||self.mask)return;
    self.mask=[[UIView alloc] initWithFrame:w.bounds];self.mask.backgroundColor=[UIColor colorWithWhite:0 alpha:0.10];
    self.mask.autoresizingMask=UIViewAutoresizingFlexibleWidth|UIViewAutoresizingFlexibleHeight;
    self.hint=[[UILabel alloc] initWithFrame:box(8,w.safeAreaInsets.top+6,w.bounds.size.width-16,68)];
    self.hint.autoresizingMask=UIViewAutoresizingFlexibleWidth;self.hint.textAlignment=NSTextAlignmentCenter;self.hint.numberOfLines=3;
    self.hint.textColor=[UIColor whiteColor];self.hint.backgroundColor=[UIColor systemBlueColor];
    self.hint.text=@"① 点 QQ 工具栏的笑脸中心\n点蓝条取消 · 20 秒后退出";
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
    self.mask.userInteractionEnabled=NO;
    UIView *hit=[w hitTest:p withEvent:nil];
    self.mask.userInteractionEnabled=YES;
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
    [self addRun:@{@"mode":@"toolbar",@"smile":self.first,@"plus":m}];[self finish:@"done"];
}
-(void)exportReport {
    UIWindow *w=self.badge.window;if(!valid(w)||self.mode||!self.runs.count)return;
    NSDictionary *report=@{@"schema":@"TieTieProbe-1",@"build":build(),@"runs":self.runs};
    NSData *data=[NSJSONSerialization dataWithJSONObject:report options:NSJSONWritingPrettyPrinted error:0];
    NSURL *dest=[[[NSFileManager defaultManager] temporaryDirectory] URLByAppendingPathComponent:@"TieTieProbe-607.json"];
    if(!data || ![data writeToURL:dest atomically:YES]){[self.badge setTitle:@"导出失败" forState:UIControlStateNormal];return;}
    UIDocumentPickerViewController *picker=[[UIDocumentPickerViewController alloc] initForExportingURLs:@[dest] asCopy:YES];
    [front(w) presentViewController:picker animated:YES completion:nil];
}
-(void)show {
    UIWindow *w=self.badge.window;if(!valid(w))return;
    if(self.mode){[self sample];[self finish:@"manual_stop"];return;}
    UIViewController *vc=front(w);if(!vc || vc.isBeingDismissed || [vc isKindOfClass:[UIAlertController class]])return;
    UIAlertController *a=[UIAlertController alertControllerWithTitle:@"贴贴 · 界面测量" message:@"先进入测试聊天。发送前点橙色标记，再由你手动发送。点红钮停止。只统计界面控件，最长 45 秒。" preferredStyle:UIAlertControllerStyleAlert];
    option(a,@"校准笑脸和加号",0,^{[self calibrate];});
    option(a,@"A　相册原图 PNG",0,^{[self begin:@"original_png"];});
    option(a,@"B　收藏表情 GIF",0,^{[self begin:@"favorite_gif"];});
    option(a,@"C　普通图片 PNG",0,^{[self begin:@"normal_png"];});
    option(a,@"D　收藏表情 PNG",0,^{[self begin:@"favorite_png"];});
    if(self.runs.count){
        option(a,@"导出 JSON 到文件",0,^{[self exportReport];});
        option(a,@"清空内存记录",UIAlertActionStyleDestructive,^{[self.runs removeAllObjects];[self idle];});
    }
    option(a,@"隐藏到下次启动",0,^{self.disabled=YES;[self.badge removeFromSuperview];});
    option(a,@"取消",UIAlertActionStyleCancel,nil);
    [vc presentViewController:a animated:YES completion:nil];
}
@end
__attribute__((constructor)) static void ttStart(void){
    @autoreleasepool {
        [[NSOperationQueue mainQueue] addOperationWithBlock:^{
            if(![[NSBundle mainBundle].bundleIdentifier isEqualToString:@"com.tencent.mqq"] || ![build() isEqualToString:@"9.1.25.607"])return;
            if(owner)return;
            owner=[TTLayoutProbe607 new];[owner launch];
        }];
    }
}

