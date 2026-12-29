// These model factories and callback signatures are present in the supplied QQ.
@protocol TTSettingsModels
+ (id)styleWithTitle:(NSString*)title;
+ (id)styleWithDetailText:(NSString*)text showRedPoint:(BOOL)red showArrow:(BOOL)arrow;
+ (id)configWithLeftStyle:(id)left rightStyle:(id)right;
- (NSArray*)rowModelArray;
- (void)setRowModelArray:(NSArray*)rows;
- (NSInteger)tag;
- (void)setTag:(NSInteger)tag;
- (void)setDidSelectBlock:(void(^)(id,id))block;
- (UIViewController*)viewController;
@end
@interface TTQQDiagnostics : UIViewController
@property(nonatomic,strong) UITextView *instructions,*report;
@property(nonatomic,strong) NSArray *actions;
@property(nonatomic,strong) NSData *data;
- (void)refresh;
@end
@implementation TTQQDiagnostics
- (void)viewDidLoad {
    [super viewDidLoad];self.view.backgroundColor=[UIColor systemBackgroundColor];
    self.instructions=[UITextView new];self.instructions.editable=NO;
    self.instructions.font=[UIFont systemFontOfSize:15];
    self.instructions.text=@"贴贴诊断 0.7.3\n点“开始记录”，关闭本页，点击 iPad 左侧会话打开聊天，再切换横竖屏。回到这里点“导出日志”。日志仅在本机保存，包含类名、布局和加载状态。";
    [self.view addSubview:self.instructions];
    NSArray *titles=@[@"开始记录",@"刷新",@"复制日志",@"导出日志",@"关闭"];
    SEL selectors[]={@selector(startRecording),@selector(refresh),@selector(copyReport),@selector(exportReport:),@selector(dismissReport)};
    NSMutableArray *buttons=[NSMutableArray new];
    for(NSUInteger i=0;i<titles.count;i++){
        UIButton *b=[UIButton new];[b setTitle:titles[i] forState:0];[b setTitleColor:[UIColor systemBlueColor] forState:0];
        b.backgroundColor=[UIColor secondarySystemBackgroundColor];b.layer.cornerRadius=9;
        [b addTarget:self action:selectors[i] forControlEvents:UIControlEventTouchUpInside];
        [self.view addSubview:b];[buttons addObject:b];
    }
    self.actions=buttons;self.report=[UITextView new];self.report.editable=NO;self.report.selectable=YES;
    self.report.font=[UIFont monospacedSystemFontOfSize:11 weight:0];[self.view addSubview:self.report];[self refresh];
}
- (void)viewDidLayoutSubviews {
    [super viewDidLayoutSubviews];CGRect r=self.view.bounds;UIEdgeInsets s=self.view.safeAreaInsets;
    double width=r.size.width-s.left-s.right-24,top=s.top+8;
    self.instructions.frame=R(s.left+12,top,width,112);top+=120;
    double buttonWidth=(width-16)/3;
    for(NSUInteger i=0;i<self.actions.count;i++)((UIButton*)self.actions[i]).frame=R(s.left+12+(i%3)*(buttonWidth+8),top+(i/3)*48,buttonWidth,42);
    top+=100;self.report.frame=R(s.left+12,top,width,high(44,r.size.height-s.bottom-top-8));
}
- (void)refresh {
    @try{self.data=[ttInstance diagnosticData]?:diagData(@"diagnostics-only",nil,nil,nil,nil,nil,padDevice(padWindows()),YES,NO);}
    @catch(NSException *e){self.data=[NSJSONSerialization dataWithJSONObject:@{@"plugin":@"0.7.3",@"loaded":@(YES),@"exception":diagClass(e),@"hooks":ttHooksState(),@"events":ttEvents?:[NSArray new]} options:1 error:0];}
    self.report.text=self.data?[[NSString alloc] initWithData:self.data encoding:NSUTF8StringEncoding]:@"日志生成失败";
}
- (void)startRecording {
    [ttEvents removeAllObjects];[ttSnapshots removeAllObjects];ttLastEntryState=nil;
    ttTrace(@"recording-started",[NSDictionary new]);[ttInstance recordEntryState];[ttInstance persistDiagnostics:YES];[self refresh];
    self.instructions.text=@"已开始记录。\n请点“关闭”，点击左侧会话打开聊天，切换一次横竖屏，再回到此页导出日志。最近的事件和窗口快照会保留在本机。";
}
- (void)copyReport {
    [self refresh];if(!self.data)return;
    [[UIPasteboard generalPasteboard] setItems:@[@{@"public.utf8-plain-text":self.data}] options:@{UIPasteboardOptionLocalOnly:@(YES)}];
    self.instructions.text=@"日志已复制，剪贴板内容已替换。\n也可以点“导出日志”，在系统分享面板里保存为文件。";
}
- (void)exportReport:(UIButton*)sender {
    [self refresh];NSURL *docs=[fm() URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
    NSURL *url=[docs URLByAppendingPathComponent:@"TieTieQQ-0.7.3-report.json" isDirectory:NO];
    if(!self.data||![self.data writeToURL:url options:1 error:0]){self.instructions.text=@"日志保存失败，请使用复制日志。";return;}
    UIActivityViewController *sheet=[[UIActivityViewController alloc] initWithActivityItems:@[url] applicationActivities:nil];
    sheet.popoverPresentationController.sourceView=sender?:self.view;
    sheet.popoverPresentationController.sourceRect=sender?sender.bounds:R(12,12,1,1);
    [self presentViewController:sheet animated:YES completion:nil];
}
- (void)dismissReport {[self dismissViewControllerAnimated:YES completion:nil];}
@end
static void ttPresentDiagnostics(UIViewController *presenter,UIView *source){
    if(![presenter isKindOfClass:[UIViewController class]]){
        for(UIResponder *r=source;r;r=r.nextResponder)if([r isKindOfClass:[UIViewController class]]){presenter=(UIViewController*)r;break;}
    }
    if(!presenter)presenter=padPresenter(source.window);
    for(unsigned i=0;presenter.presentedViewController&&i<20;i++)presenter=presenter.presentedViewController;
    if(!presenter||[presenter isKindOfClass:[TTQQDiagnostics class]])return;
    ttTrace(@"diagnostics-opened",@{@"presenter":diagClass(presenter)});
    TTQQDiagnostics *page=[TTQQDiagnostics new];page.modalPresentationStyle=2;page.preferredContentSize=(CGSize){640,700};
    [presenter presentViewController:page animated:YES completion:nil];
}
static const NSInteger ttSettingsTag=0x54544447;
static id ttDiagnosticRow(void){
    Class left=NSClassFromString(@"QUILeftTextStyle"),right=NSClassFromString(@"QUIRightTextStyle"),line=NSClassFromString(@"QUIListSingleLineConfig");
    if(![left respondsToSelector:@selector(styleWithTitle:)]||![right respondsToSelector:@selector(styleWithDetailText:showRedPoint:showArrow:)]||![line respondsToSelector:@selector(configWithLeftStyle:rightStyle:)])return nil;
    id a=[(id<TTSettingsModels>)left styleWithTitle:@"贴贴诊断"];
    id b=[(id<TTSettingsModels>)right styleWithDetailText:@"0.7.3 · 导出日志" showRedPoint:NO showArrow:YES];
    id<TTSettingsModels> row=[(id<TTSettingsModels>)line configWithLeftStyle:a rightStyle:b];
    [row setTag:ttSettingsTag];
    [row setDidSelectBlock:^(id cell,id indexPath){
        @try{UIViewController *vc=[cell respondsToSelector:@selector(viewController)]?[(id<TTSettingsModels>)cell viewController]:nil;
            ttPresentDiagnostics(vc,[cell isKindOfClass:[UIView class]]?cell:nil);
        }@catch(NSException *e){ttTrace(@"settings-entry-exception",@{@"class":diagClass(e)});}
    }];
    ttSettingsRows++;ttTrace(@"settings-row-created",[NSDictionary new]);return row;
}
static id ttAugmentSection(id section){
    if(![section respondsToSelector:@selector(rowModelArray)]||![section respondsToSelector:@selector(setRowModelArray:)])return section;
    NSArray *rows=[(id<TTSettingsModels>)section rowModelArray];
    if(rows&&![rows isKindOfClass:[NSArray class]])return section;
    for(NSUInteger i=0;i<rows.count;i++)if([rows[i] respondsToSelector:@selector(tag)]&&[(id<TTSettingsModels>)rows[i] tag]==ttSettingsTag)return section;
    id row=ttDiagnosticRow();if(!row)return section;
    NSMutableArray *all=[NSMutableArray new];for(NSUInteger i=0;i<rows.count;i++)[all addObject:rows[i]];[all addObject:row];
    [(id<TTSettingsModels>)section setRowModelArray:all];return section;
}
typedef struct {const char *name;SEL selector;IMP replacement,original;BOOL installed;NSUInteger calls;} TTQQHook;
static id ttLegacySection(id,SEL),ttNTSection(id,SEL),ttRootSettings(id,SEL);
static void ttSplitShow(id,SEL,id,NSUInteger,BOOL),ttNTChatAppeared(id,SEL,BOOL),ttLegacyChatAppeared(id,SEL,BOOL),ttSplitAppeared(id,SEL,BOOL);
static TTQQHook ttHookSlots[]={
    {"QQAuxiliaryFeatureSettingsProcessor",0,(IMP)ttLegacySection,0,NO,0},
    {"NTQQGeneralSettingsAuxiliaryFunctionProcessor",0,(IMP)ttNTSection,0,NO,0},
    {"QQSettingsViewProvider",0,(IMP)ttRootSettings,0,NO,0},
    {"QQSplitViewController",0,(IMP)ttSplitShow,0,NO,0},
    {"AIOLib.AIOBaseChatViewController",0,(IMP)ttNTChatAppeared,0,NO,0},
    {"QQBaseChatViewController",0,(IMP)ttLegacyChatAppeared,0,NO,0},
    {"QQSplitViewController",0,(IMP)ttSplitAppeared,0,NO,0}
};
static void ttInstallHooks(void){
    SEL selectors[]={@selector(setUpFeatureSettingsSectionData),@selector(setupAuxiliaryFunctionSectionModel),@selector(setupDataSource),@selector(showViewController:forDisplayMode:animated:),@selector(viewDidAppear:),@selector(viewDidAppear:),@selector(viewDidAppear:)};
    for(unsigned i=0;i<sizeof(ttHookSlots)/sizeof(*ttHookSlots);i++){
        TTQQHook *h=&ttHookSlots[i];h->selector=selectors[i];if(h->installed)continue;
        Class cls=NSClassFromString([NSString stringWithUTF8String:h->name]);Method method=class_getInstanceMethod(cls,h->selector);
        if(!method)continue;const char *types=method_getTypeEncoding(method);if(!types)continue;
        h->original=method_getImplementation(method);if(!h->original||h->original==h->replacement)continue;
        if(!class_addMethod(cls,h->selector,h->replacement,types))method_setImplementation(method,h->replacement);
        h->installed=YES;ttTrace(@"hook-installed",@{@"class":[NSString stringWithUTF8String:h->name],@"method":NSStringFromSelector(h->selector)});
    }
}
static NSArray *ttHooksState(void){
    NSMutableArray *rows=[NSMutableArray new];
    for(unsigned i=0;i<sizeof(ttHookSlots)/sizeof(*ttHookSlots);i++){TTQQHook *h=&ttHookSlots[i];
        Class cls=NSClassFromString([NSString stringWithUTF8String:h->name]);Method current=h->selector?class_getInstanceMethod(cls,h->selector):0;
        [rows addObject:@{@"class":[NSString stringWithUTF8String:h->name],@"method":h->selector?NSStringFromSelector(h->selector):@"pending",@"installed":@(h->installed),@"currentImplementationMatches":@(current&&method_getImplementation(current)==h->replacement),@"calls":@(h->calls)}];
    }return rows;
}
static id ttSettingsSection(id self,SEL cmd,unsigned index){
    TTQQHook *h=&ttHookSlots[index];h->calls++;
    id original=((id(*)(id,SEL))h->original)(self,cmd);
    @try{return ttAugmentSection(original);}@catch(NSException *e){ttTrace(@"settings-model-exception",@{@"class":diagClass(e)});return original;}
}
static id ttLegacySection(id self,SEL cmd){return ttSettingsSection(self,cmd,0);}
static id ttNTSection(id self,SEL cmd){return ttSettingsSection(self,cmd,1);}
static id ttRootSettings(id self,SEL cmd){
    TTQQHook *h=&ttHookSlots[2];h->calls++;id original=((id(*)(id,SEL))h->original)(self,cmd);
    @try{
        if(![original isKindOfClass:[NSArray class]])return original;NSArray *sections=original;
        for(NSUInteger i=0;i<sections.count;i++)if([sections[i] respondsToSelector:@selector(tag)]&&[(id<TTSettingsModels>)sections[i] tag]==ttSettingsTag)return original;
        id<TTSettingsModels> section=[NSClassFromString(@"QUIListSectionModel") new];
        [section setTag:ttSettingsTag];ttAugmentSection(section);
        if(![section rowModelArray].count)return original;
        NSMutableArray *all=[NSMutableArray new];for(NSUInteger i=0;i<sections.count;i++)[all addObject:sections[i]];[all addObject:section];return all;
    }@catch(NSException *e){ttTrace(@"settings-root-exception",@{@"class":diagClass(e)});return original;}
}
static void ttHostChanged(UIViewController *vc,NSString *event,BOOL selected){
    @try{
        ttTrace(event,@{@"controller":diagClass(vc),@"window":diagClass(vc.viewIfLoaded.window)});
        if(selected){ttSelectedController=vc;ttSelectionTime=now();[ttInstance detach];}
        [ttInstance tick];[ttInstance persistDiagnostics:YES];
        [NSTimer scheduledTimerWithTimeInterval:.32 repeats:NO block:^(NSTimer *timer){[ttInstance tick];[ttInstance persistDiagnostics:YES];}];
    }@catch(NSException *e){ttTrace(@"host-transition-exception",@{@"class":diagClass(e)});}
}
static void ttSplitShow(id self,SEL cmd,id controller,NSUInteger mode,BOOL animated){
    TTQQHook *h=&ttHookSlots[3];h->calls++;
    ((void(*)(id,SEL,id,NSUInteger,BOOL))h->original)(self,cmd,controller,mode,animated);
    ttTrace(@"split-request",@{@"mode":@(mode),@"animated":@(animated),@"controller":diagClass(controller)});
    ttHostChanged(controller,@"split-selected",YES);
}
static void ttAppeared(id self,SEL cmd,BOOL animated,unsigned index,BOOL selected){
    TTQQHook *h=&ttHookSlots[index];h->calls++;((void(*)(id,SEL,BOOL))h->original)(self,cmd,animated);
    ttHostChanged(self,selected?@"chat-appeared":@"split-appeared",selected);
}
static void ttNTChatAppeared(id self,SEL cmd,BOOL animated){ttAppeared(self,cmd,animated,4,YES);}
static void ttLegacyChatAppeared(id self,SEL cmd,BOOL animated){ttAppeared(self,cmd,animated,5,YES);}
static void ttSplitAppeared(id self,SEL cmd,BOOL animated){ttAppeared(self,cmd,animated,6,NO);}
