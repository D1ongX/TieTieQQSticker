// UIKit state and the settings entry share a bounded local event history.
extern int sysctlbyname(const char *,void *,unsigned long *,void *,unsigned long);
static __weak UIViewController *ttSelectedController;
static NSMutableArray *ttEvents,*ttSnapshots;
static NSDictionary *ttLastEntryState;
static double ttSelectionTime;
static NSUInteger ttSettingsRows;
static void ttInstallHooks(void);
static NSArray *ttHooksState(void);
static void ttHostChanged(UIViewController *,NSString *,BOOL);
static void ttPresentDiagnostics(UIViewController *,UIView *);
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
static void ttTrace(NSString *event,NSDictionary *details){
    if(!ttEvents)ttEvents=[NSMutableArray new];
    if(ttEvents.count>=160)[ttEvents removeObjectAtIndex:0];
    [ttEvents addObject:@{@"milliseconds":@((NSInteger)(now()*1000)),@"event":event,@"details":details?:[NSDictionary new]}];
}
static void ttCaptureStructure(NSArray *windows,NSString *status){
    if(!ttSnapshots)ttSnapshots=[NSMutableArray new];
    NSDictionary *last=ttSnapshots.lastObject;
    if([last[@"windows"] isEqual:windows]&&[last[@"status"] isEqual:status])return;
    if(ttSnapshots.count>=12)[ttSnapshots removeObjectAtIndex:0];
    [ttSnapshots addObject:@{@"milliseconds":@((NSInteger)(now()*1000)),@"status":status?:@"unknown",@"windows":windows}];
}
