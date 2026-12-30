// Blur and tint are separate, leaving text and stickers fully opaque.
- (void)resetBlur {
    UIViewPropertyAnimator *animator=self.blurAnimator;
    if(animator.state==UIViewAnimatingStateActive)[animator stopAnimation:YES];
    self.blurAnimator=nil;self.glass.effect=nil;
}
- (void)applyAppearance:(NSDictionary *)req {
    if(!self.card||!self.panelTint||!self.glass)return;
    NSNumber *glass=req[@"glass"],*blur=req[@"blur"],*clear=req[@"clear"],*dark=req[@"dark"],*rgb=req[@"rgb"];
    if(![glass isKindOfClass:[NSNumber class]]||![blur isKindOfClass:[NSNumber class]]||
       ![clear isKindOfClass:[NSNumber class]]||![dark isKindOfClass:[NSNumber class]]||![rgb isKindOfClass:[NSNumber class]])return;
    NSUInteger percent=[blur unsignedIntegerValue],transparency=[clear unsignedIntegerValue],color=[rgb unsignedIntegerValue];
    if(percent>100||transparency>100||color>0xffffff)return;
    BOOL night=[dark unsignedIntegerValue]!=0,enabled=[glass unsignedIntegerValue]!=0;
    self.card.backgroundColor=[UIColor clearColor];
    self.panelTint.backgroundColor=[UIColor colorWithRed:((color>>16)&255)/255.0 green:((color>>8)&255)/255.0 blue:(color&255)/255.0 alpha:enabled?1-transparency/100.0:1];
    self.line.backgroundColor=[UIColor colorWithWhite:night?.92:.18 alpha:.32];
    UIVisualEffectView *view=self.glass;
    if(!enabled||!percent){[self resetBlur];return;}
    if(!self.blurAnimator||self.blurDark!=night){
        [self resetBlur];self.blurDark=night;
        UIBlurEffect *effect=[UIBlurEffect effectWithStyle:night?UIBlurEffectStyleDark:UIBlurEffectStyleLight];
        self.blurAnimator=[[UIViewPropertyAnimator alloc] initWithDuration:1 curve:UIViewAnimationCurveLinear animations:^{view.effect=effect;}];
    }
    self.blurAnimator.fractionComplete=percent/100.0;
}
- (void)about {
    char model[96];unsigned long length=sizeof(model);
    NSString *name=nil;
    if(sysctlbyname("hw.machine",model,&length,0,0)==0&&length>1&&length<=sizeof(model)){
        model[sizeof(model)-1]=0;name=[NSString stringWithUTF8String:model];
    }
    UIDevice *device=[UIDevice currentDevice];
    NSBundle *bundle=[NSBundle mainBundle];
    NSString *shortVersion=[bundle objectForInfoDictionaryKey:@"CFBundleShortVersionString"];
    NSString *build=[bundle objectForInfoDictionaryKey:@"CFBundleVersion"];
    webEvent(self.web,@{@"kind":@"about",@"system":device.systemName?:@"",@"os":device.systemVersion?:@"",
                       @"machine":name?:device.model?:@"",
                       @"version":shortVersion?:@"",@"build":build?:@""});
}
- (void)openProject {
    if(!self.web||self.modal||self.importing||self.pending||![self live])return;
    // Only open the fixed repository. No URL or query is accepted from the page.
    NSURL *repo=[NSURL URLWithString:@"https://github.com/D1ongX/TieTieQQSticker"];
    NSUInteger e=self.epoch;
    [[UIApplication sharedApplication] openURL:[NSURL URLWithString:@"x-safari-https://github.com/D1ongX/TieTieQQSticker"] options:[NSDictionary dictionary] completionHandler:^(BOOL opened){
        if(opened||e!=self.epoch||!self.web)return;
        [[UIApplication sharedApplication] openURL:repo options:[NSDictionary dictionary] completionHandler:^(BOOL ok){
            if(!ok&&e==self.epoch)webEvent(self.web,@{@"kind":@"hint",@"text":@"无法打开项目地址，请在浏览器中访问 GitHub"});
        }];
    }];
}

