// Preserve QQ's split and chat lifecycle methods. This file has no settings hooks.
typedef struct {const char *name;SEL selector;IMP replacement,original;BOOL installed;} TTQQHook;
static void ttSplitShow(id,SEL,id,NSUInteger,BOOL),ttNTChatAppeared(id,SEL,BOOL),ttLegacyChatAppeared(id,SEL,BOOL),ttSplitAppeared(id,SEL,BOOL);
static TTQQHook ttHookSlots[]={
    {"QQSplitViewController",0,(IMP)ttSplitShow,0,NO},
    {"AIOLib.AIOBaseChatViewController",0,(IMP)ttNTChatAppeared,0,NO},
    {"QQBaseChatViewController",0,(IMP)ttLegacyChatAppeared,0,NO},
    {"QQSplitViewController",0,(IMP)ttSplitAppeared,0,NO}
};
static void ttInstallHooks(void){
    SEL selectors[]={@selector(showViewController:forDisplayMode:animated:),@selector(viewDidAppear:),@selector(viewDidAppear:),@selector(viewDidAppear:)};
    for(unsigned i=0;i<sizeof(ttHookSlots)/sizeof(*ttHookSlots);i++){
        TTQQHook *h=&ttHookSlots[i];h->selector=selectors[i];if(h->installed)continue;
        Class cls=NSClassFromString([NSString stringWithUTF8String:h->name]);Method method=class_getInstanceMethod(cls,h->selector);
        if(!method)continue;const char *types=method_getTypeEncoding(method);if(!types)continue;
        h->original=method_getImplementation(method);if(!h->original||h->original==h->replacement)continue;
        if(!class_addMethod(cls,h->selector,h->replacement,types))method_setImplementation(method,h->replacement);
        h->installed=YES;
    }
}
static void ttHostChanged(UIViewController *vc,BOOL selected){
    @try{
        if(selected){ttSelectedController=vc;ttSelectionTime=now();[ttInstance detach];}
        [ttInstance tick];
        [NSTimer scheduledTimerWithTimeInterval:.32 repeats:NO block:^(NSTimer *timer){[ttInstance tick];}];
    }@catch(NSException *e){}
}
static void ttSplitShow(id self,SEL cmd,id controller,NSUInteger mode,BOOL animated){
    TTQQHook *h=&ttHookSlots[0];
    ((void(*)(id,SEL,id,NSUInteger,BOOL))h->original)(self,cmd,controller,mode,animated);
    ttHostChanged(controller,YES);
}
static void ttAppeared(id self,SEL cmd,BOOL animated,unsigned index,BOOL selected){
    TTQQHook *h=&ttHookSlots[index];((void(*)(id,SEL,BOOL))h->original)(self,cmd,animated);
    ttHostChanged(self,selected);
}
static void ttNTChatAppeared(id self,SEL cmd,BOOL animated){ttAppeared(self,cmd,animated,1,YES);}
static void ttLegacyChatAppeared(id self,SEL cmd,BOOL animated){ttAppeared(self,cmd,animated,2,YES);}
static void ttSplitAppeared(id self,SEL cmd,BOOL animated){ttAppeared(self,cmd,animated,3,NO);}
