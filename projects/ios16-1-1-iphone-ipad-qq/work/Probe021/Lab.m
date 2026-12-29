#import "Minimal.h"
@interface UIScreen:NSObject
+(instancetype)mainScreen;
@property(readonly) CGRect bounds;
@end
@interface UIWindow (Lab)
-(void)setRootViewController:(UIViewController *)v;
-(void)makeKeyAndVisible;
@end
@interface UIViewController (Lab)
@property(readonly) UIView *view;
-(void)viewDidLoad;
-(void)viewDidLayoutSubviews;
@end
@interface UIColor (Lab)
+(instancetype)colorWithRed:(double)r green:(double)g blue:(double)b alpha:(double)a;
@end
@interface UIFont:NSObject
+(instancetype)systemFontOfSize:(double)size weight:(double)weight;
@end
@interface UILabel (Lab)
-(void)setFont:(UIFont*)font;
@end
extern int UIApplicationMain(int,char **,NSString *,NSString *);
static UIColor *ink(unsigned c){return [UIColor colorWithRed:((c>>16)&255)/255.0 green:((c>>8)&255)/255.0 blue:(c&255)/255.0 alpha:1];}
static CGRect frame(double x,double y,double w,double h){return (CGRect){{x,y},{w,h}};}
static UILabel *label(UIView *v,NSString *text,double size,double weight,unsigned color){
    UILabel *l=[[UILabel alloc]initWithFrame:frame(0,0,1,1)];l.text=text;l.textAlignment=NSTextAlignmentCenter;l.numberOfLines=0;l.textColor=ink(color);[l setFont:[UIFont systemFontOfSize:size weight:weight]]; [v addSubview:l];return l;
}
static UIButton *button(UIView *v,NSString *text){
    UIButton *b=[[UIButton alloc]initWithFrame:frame(0,0,40,40)];[b setTitle:text forState:0];[b setTitleColor:ink(0x163B66) forState:0];b.backgroundColor=ink(0xEAF2FD);[v addSubview:b];return b;
}
@interface LabController:UIViewController
@property(strong,nonatomic) UILabel *brand,*heading,*guide,*tag;
@property(strong,nonatomic) UIView *panel;
@property(strong,nonatomic) UIButton *smile,*plus;
@end
@implementation LabController
-(void)viewDidLoad {
    [super viewDidLoad];UIView *v=self.view;v.backgroundColor=ink(0xF1F6FD);
    self.brand=label(v,@"贴贴   /   加载自检     0.2.1",15,0.45,0x1761C2);
    self.heading=label(v,@"测试应用已启动",25,0.55,0x132E51);
    self.guide=label(v,@"首次打开时，右上方没有蓝钮是正常的。\n\n装好 TieTie Lab Probe 后，重新打开此应用。点右上角的「贴测 0」，再依次点下方的笑脸和加号。",16,0.0,0x415C78);
    self.panel=[[UIView alloc]initWithFrame:frame(0,0,1,1)];self.panel.backgroundColor=[UIColor whiteColor];[v addSubview:self.panel];
    self.tag=label(v,@"模拟工具栏",13,0.3,0x617894);
    self.smile=button(v,@"🙂");self.plus=button(v,@"＋");
}
-(void)viewDidLayoutSubviews {
    [super viewDidLayoutSubviews];CGRect r=self.view.bounds;UIEdgeInsets i=self.view.safeAreaInsets;
    double w=r.size.width,h=r.size.height-i.bottom-i.top,mid=w/2,y=i.top+h-88,cw=w-48;if(cw>430)cw=430;
    self.brand.frame=frame(0,i.top+12,w,25);self.heading.frame=frame(0,i.top+h*0.23,w,42);
    self.guide.frame=frame(mid-cw/2,i.top+h*0.23+50,cw,172);
    self.panel.frame=frame(0,y,w,88+i.bottom);self.tag.frame=frame(0,y-40,w,30);
    self.smile.frame=frame(mid-56,y+24,40,40);self.plus.frame=frame(mid+16,y+24,40,40);
}
@end
@interface LabDelegate:UIResponder
@property(strong,nonatomic) UIWindow *window;
@end
@implementation LabDelegate
-(BOOL)application:(UIApplication *)a didFinishLaunchingWithOptions:(NSDictionary *)o {
    self.window=[[UIWindow alloc]initWithFrame:[UIScreen mainScreen].bounds];[self.window setRootViewController:[LabController new]];[self.window makeKeyAndVisible];return YES;
}
@end
int main(int argc,char **argv){@autoreleasepool{return UIApplicationMain(argc,argv,nil,@"LabDelegate");}}
