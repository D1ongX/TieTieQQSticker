// Track the selected QQ split pane without collecting runtime logs.
extern int sysctlbyname(const char *,void *,unsigned long *,void *,unsigned long);
static __weak UIViewController *ttSelectedController;


static double ttSelectionTime;

static void ttInstallHooks(void);

static void ttHostChanged(UIViewController *,BOOL);

@protocol TTQQSplitState
- (NSDictionary*)viewControllersDict;
@end
static NSArray *ttControllerChildren(UIViewController *vc){
    NSArray *children=vc.childViewControllers;
    Class split=NSClassFromString(@"QQSplitViewController");
    if(!kind(vc,split)||![vc respondsToSelector:@selector(viewControllersDict)])return children;
    NSDictionary *dict=[(id<TTQQSplitState>)vc viewControllersDict];
    if(![dict isKindOfClass:[NSDictionary class]])return children;
    NSMutableArray *all=[NSMutableArray new];
    for(NSUInteger i=0;i<children.count;i++)[all addObject:children[i]];
    NSArray *values=dict.allValues;
    for(NSUInteger i=0;i<values.count&&i<12;i++){
        id candidate=values[i];if(candidate==vc||![candidate isKindOfClass:[UIViewController class]])continue;
        BOOL exists=NO;for(NSUInteger j=0;j<all.count;j++)if(all[j]==candidate){exists=YES;break;}
        if(!exists)[all addObject:candidate];
    }return all;
}
static NSString *ttHardware(void){
    static NSString *value;
    if(!value){char name[128]={0};unsigned long size=sizeof(name)-1;
        if(sysctlbyname("hw.machine",name,&size,0,0)==0&&size>0&&size<sizeof(name))value=[NSString stringWithUTF8String:name];
    }
    return value?:@"unknown";
}
