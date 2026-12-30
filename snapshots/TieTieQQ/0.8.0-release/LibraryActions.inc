- (void)beginImport:(NSArray*)urls path:(NSString*)path {
    self.importing=YES;[self.web endEditing:YES];webEvent(self.web,@{@"kind":@"progress",@"text":@"正在读取贴纸…"});
    [self.io addOperationWithBlock:^{@autoreleasepool{
        TTCount c={0};c.key=[NSUUID UUID].UUIDString;c.errors=[NSMutableArray new];
        c.progress=^(NSString *text){mainBlock(^{if(self.importing)webEvent(self.web,@{@"kind":@"progress",@"text":text});});};
        NSString *error=nil;NSDictionary *record=nil;
        @try{
            if(path)error=importPath(path,&c);else importFiles(urls,&c);
            if(error)rejected(&c,@"手动路径",error);
            record=finishImport(&c);
        }@catch(NSException *exc){error=@"未能完成导入，请检查空间和目录权限";}
        NSString *note=error?:record[@"title"],*report=c.failed?record[@"id"]:nil;
        mainBlock(^{self.importing=NO;self.lastNotice=note;self.lastReport=report;[self scan:nil];});
    }}];
}
- (void)fetchPage:(NSDictionary*)req {
    NSString *token=req[@"token"];NSNumber *start=req[@"start"];
    if(![token isKindOfClass:[NSString class]]||![start isKindOfClass:[NSNumber class]])return;
    NSMutableDictionary *pack=self.book[token];if(!pack||self.busy)return;
    NSUInteger g=self.scanID,e=self.epoch;
    [self.io addOperationWithBlock:^{@autoreleasepool{
        NSDictionary *result=nil;
        @try{result=pageFor(pack,req,g);}@catch(NSException *exc){}
        mainBlock(^{
            if(e!=self.epoch||g!=self.scanID||!self.web||self.book[token]!=pack)return;
            // A cover or recent may already be streaming when its regular page arrives.
            // Keep the original object identity until the next generation.
            NSArray *rows=result[@"rows"];
            for(NSUInteger i=0;i<rows.count;i++){
                NSDictionary *item=rows[i];NSString *key=item[@"id"];
                if(!self.files[key])self.files[key]=item;
            }
            webEvent(self.web,result?:@{@"kind":@"page",@"token":token,@"error":@"读取表情包失败，请刷新"});
        });
    }}];
}
- (void)removePack:(NSDictionary*)req {
    NSString *token=req[@"token"],*packName=req[@"name"];
    if(![token isKindOfClass:[NSString class]]||!simple(packName))return;
    NSDictionary *pack=self.book[token];
    if(!pack||self.busy||self.importing||self.pending||self.modal||![self live]){
        webEvent(self.web,@{@"kind":@"deleteResult",@"error":@"目录或面板状态已变化，请刷新重试"});return;
    }
    self.importing=YES;
    [self.io addOperationWithBlock:^{@autoreleasepool{
        NSString *error=nil;
        @try{error=[packName isEqual:pack[@"name"]]?deletePack(pack):@"包名已变化，请刷新";}@catch(NSException *exc){error=@"删除失败，请检查文件夹权限";}
        mainBlock(^{
            self.importing=NO;
            if(!error){
                // Save cleaned preferences even if the panel closed during removal.
                NSString *settings=req[@"settings"],*recent=req[@"recent"];
                if([settings isKindOfClass:[NSString class]]&&settings.length)[prefs() setObject:settings forKey:TTOptions];
                if([recent isKindOfClass:[NSString class]]&&recent.length)[prefs() setObject:recent forKey:recentKey()];
            }
            webEvent(self.web,@{@"kind":@"deleteResult",@"error":error?:@""});
            self.lastNotice=error?:[NSString stringWithFormat:@"已删除「%@」及包内文件",packName];[self scan:nil];
        });
    }}];
}
- (void)loadLog:(NSDictionary*)req {
    NSString *key=req[@"id"];NSNumber *page=req[@"page"];
    if((key&&![key isKindOfClass:[NSString class]])||(page&&![page isKindOfClass:[NSNumber class]]))return;
    NSUInteger e=self.epoch;
    [self.io addOperationWithBlock:^{@autoreleasepool{
        NSDictionary *result=nil;@try{result=getLogs(key,[page unsignedIntegerValue]);}@catch(NSException *exc){}
        mainBlock(^{if(e==self.epoch)webEvent(self.web,result?:@{@"kind":@"hint",@"text":@"无法读取记录"});});
    }}];
}

- (void)setStorage:(NSDictionary*)req {
    NSString *value=req[@"value"];NSNumber *move=req[@"move"];
    if(![value isKindOfClass:[NSString class]]||![move isKindOfClass:[NSNumber class]])return;
    if(self.busy||self.importing||self.pending||self.modal||![self live]){
        webEvent(self.web,@{@"kind":@"locationResult",@"error":@"请稍后再试"});return;
    }
    self.importing=YES;
    [self.io addOperationWithBlock:^{@autoreleasepool{
        NSString *error=nil;
        @try{error=changeLocation(value,[move unsignedIntegerValue]!=0);}@catch(NSException *exc){error=@"目录切换失败，请检查新旧目录";}
        mainBlock(^{
            self.importing=NO;
            webEvent(self.web,@{@"kind":@"locationResult",@"error":error?:@""});
            if(!error||!self.files){self.lastNotice=error?:[NSString stringWithFormat:@"保存位置已设为 Documents/%@",location()];[self scan:nil];}
        });
    }}];
}
