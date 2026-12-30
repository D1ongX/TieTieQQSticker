// Write failure details in bounded pages. Only compact summaries live in defaults.
static NSString *const TTLogs=@"local.tietie.qq607.import.logs.072";
static NSString *const TTReadErrors=@"local.tietie.qq607.read.errors.072";
static NSURL *logRoot(BOOL create){
    NSURL *u=[documents() URLByAppendingPathComponent:@".贴贴导入记录-qq607" isDirectory:YES];
    if(u&&create&&!attrs(u))[fm() createDirectoryAtURL:u withIntermediateDirectories:NO attributes:nil error:0];
    return isDir(u)?u:nil;
}
static NSURL *logPath(NSString *key,NSUInteger page,BOOL create){
    NSURL *dir=ensure(logRoot(create),key,create);
    return child(dir,[NSString stringWithFormat:@"%lu.plist",page],NO);
}
static NSString *stamp(void){return [NSDate date].description;}
static void recordReadError(NSDictionary *item,NSString *reason){
    if(!item||!reason.length)return;
    NSArray *old=[prefs() arrayForKey:TTReadErrors];NSMutableArray *next=[NSMutableArray new];
    [next addObject:@{@"file":[NSString stringWithFormat:@"%@/%@",item[@"pack"],item[@"name"]],@"reason":reason,@"when":stamp()}];
    for(NSUInteger i=0;i<old.count&&i<79;i++)[next addObject:old[i]];
    [prefs() setObject:next forKey:TTReadErrors];
}
static NSDictionary *getLogs(NSString *key,NSUInteger page){
    NSArray *history=[prefs() arrayForKey:TTLogs]?:[NSArray new];
    if(!key.length)return @{@"kind":@"logs",@"records":history,@"errors":[prefs() arrayForKey:TTReadErrors]?:[NSArray new]};
    for(NSUInteger i=0;i<history.count;i++){
        NSDictionary *record=history[i];if(![key isEqual:record[@"id"]])continue;
        NSArray *data=nil;
        if(page<[record[@"pages"] unsignedIntegerValue]){
            NSURL *url=logPath(key,page,NO);
            if([attrs(url)[NSFileType] isEqual:NSFileTypeRegular])data=[NSArray arrayWithContentsOfURL:url];
        }
        return @{@"kind":@"report",@"record":record,@"page":@(page),@"rows":data?:[NSArray new]};
    }
    return @{@"kind":@"hint",@"text":@"此记录已过期"};
}
typedef struct {
    NSUInteger added,failed,examined,fixed,pages,batchCount,batchBytes;
    unsigned long long total;
    NSString *key; NSMutableArray *errors; BOOL logFailed;
    void (^progress)(NSString*);
} TTCount;
static void flushErrors(TTCount *c){
    if(!c->errors.count)return;
    NSURL *file=logPath(c->key,c->pages,YES);
    if(file&&!attrs(file)&&[c->errors writeToURL:file atomically:YES])c->pages++;else c->logFailed=YES;
    [c->errors removeAllObjects];
}
static void rejected(TTCount *c,NSString *name,NSString *reason){
    c->failed++;
    [c->errors addObject:@{@"file":name?:@"未命名文件",@"reason":reason?:@"无法读取"}];
    if(c->errors.count>=64)flushErrors(c);
}
static NSDictionary *finishImport(TTCount *c){
    flushErrors(c);
    NSString *summary=[NSString stringWithFormat:@"导入 %lu 张，失败 %lu 项，修正 %lu 个后缀",c->added,c->failed,c->fixed];
    if(c->logFailed)summary=[summary stringByAppendingString:@"。空间或权限不足，部分明细未保存"];
    NSDictionary *record=@{@"id":c->key,@"when":stamp(),@"title":summary,@"failed":@(c->failed),@"pages":@(c->pages),@"bytes":@((NSUInteger)c->total)};
    NSArray *old=[prefs() arrayForKey:TTLogs];NSMutableArray *history=[NSMutableArray new];[history addObject:record];
    for(NSUInteger i=0;i<old.count;i++){
        if(i<14){[history addObject:old[i]];continue;}
        NSString *key=old[i][@"id"];
        NSURL *dir=ensure(logRoot(NO),key,NO);if(dir)[fm() removeItemAtURL:dir error:0];
    }
    [prefs() setObject:history forKey:TTLogs];return record;
}
static BOOL overlapsLibrary(NSURL *src,NSURL *root){
    NSString *a=src.URLByResolvingSymlinksInPath.path,*b=root.URLByResolvingSymlinksInPath.path;
    return !a.length||!b.length||[a isEqual:b]||[a hasPrefix:[b stringByAppendingString:@"/"]]||[b hasPrefix:[a stringByAppendingString:@"/"]];
}
static void takeFile(NSURL *src,NSURL *root,NSString *pack,TTCount *c){
    NSString *name=src.lastPathComponent,*display=[NSString stringWithFormat:@"%@/%@",pack,name];
    if(!simple(name)||!simple(pack))return rejected(c,display,@"名称无效或已隐藏");
    NSDictionary *a=attrs(src);
    if(!a)return rejected(c,display,@"文件不存在或没有读取权限");
    if(![a[NSFileType] isEqual:NSFileTypeRegular])return rejected(c,display,@"不是普通文件，已跳过子目录或链接");
    unsigned long long size=[a[NSFileSize] unsignedLongLongValue];
    if(!size)return rejected(c,display,@"文件为空");
    if(size>TTMaxFile)return rejected(c,display,@"单张超过 20 MB");
    NSError *err=nil;NSData *data=[NSData dataWithContentsOfURL:src options:0 error:&err];
    if(data.length!=size)return rejected(c,display,detail(@"未能完整读取图片",err));
    c->batchBytes+=data.length;
    NSString *fmt=imageFormat(data);
    if(!fmt)return rejected(c,display,@"未识别到 PNG、JPEG、GIF 或 WebP 文件头");
    if(!readableImage(data))return rejected(c,display,@"图片损坏或数据不完整");
    NSString *corrected=imageName(name,fmt);
    NSURL *dir=ensure(root,pack,YES),*dst=child(dir,corrected,NO);
    if(!dst)return rejected(c,display,@"无法创建表情包目录，请检查权限和可用空间");
    NSUInteger serial=1;
    while(attrs(dst)){
        @autoreleasepool{
            if(bytesIn(dst)==size&&[data isEqual:[NSData dataWithContentsOfURL:dst]])
                return rejected(c,display,[NSString stringWithFormat:@"与已有「%@」内容相同，未重复导入",dst.lastPathComponent]);
            NSString *alternate=[NSString stringWithFormat:@"%@ (%lu).%@",corrected.stringByDeletingPathExtension,++serial,corrected.pathExtension];
            dst=child(dir,alternate,NO);
            if(!dst)return rejected(c,display,@"重名副本无法保存");
        }
    }
    // Stage under a unique name in the same directory. A failed write never
    // leaves a partial sticker at its final path, even after an interruption.
    NSURL *stage=[dir URLByAppendingPathComponent:[@".导入-" stringByAppendingString:[NSUUID UUID].UUIDString] isDirectory:NO];
    if(![data writeToURL:stage options:NSDataWritingWithoutOverwriting error:&err]){
        if([attrs(stage)[NSFileType] isEqual:NSFileTypeRegular])[fm() removeItemAtURL:stage error:0];
        return rejected(c,display,detail(@"副本写入失败，请检查可用空间",err));
    }
    if(![fm() moveItemAtURL:stage toURL:dst error:&err]){
        [fm() removeItemAtURL:stage error:0];return rejected(c,display,detail(@"无法保存副本",err));
    }
    if(![corrected isEqual:name])c->fixed++;
    c->added++;c->total+=data.length;
}
static void advanceBatch(TTCount *c){
    c->examined++;
    if(++c->batchCount<32&&c->batchBytes<32*1024*1024)return;
    c->batchCount=c->batchBytes=0;
    if(c->progress)c->progress([NSString stringWithFormat:@"正在导入 %lu 张 · %lu MB · 失败 %lu 项",c->added,(NSUInteger)(c->total/1048576),c->failed]);
}
static void takeOne(NSURL *file,NSURL *root,NSString *pack,TTCount *c){
    @autoreleasepool{
        @try{takeFile(file,root,pack,c);}@catch(NSException *exc){rejected(c,file.lastPathComponent,@"此文件处理异常，已继续下一张");}
        advanceBatch(c);
    }
}
static void takeFolder(NSURL *dir,NSURL *root,BOOL sub,TTCount *c){
    NSUInteger before=c->failed,visited=0;
    NSDirectoryEnumerator *it=[fm() enumeratorAtURL:dir includingPropertiesForKeys:nil options:NSDirectoryEnumerationSkipsHiddenFiles|NSDirectoryEnumerationSkipsSubdirectoryDescendants errorHandler:^BOOL(NSURL *url,NSError *err){
        rejected(c,url.lastPathComponent,detail(@"读取目录失败",err));return YES;
    }];
    BOOL done=NO;
    while(!done){@autoreleasepool{
        // Consume at most 32 entries per enumeration batch. Each image's
        // data and ImageIO objects are released before reading the next one.
        for(NSUInteger j=0;j<32;j++){
            NSURL *u=[it nextObject];if(!u){done=YES;break;}visited++;
            if(!sub&&isDir(u))takeFolder(u,root,YES,c);
            else takeOne(u,root,dir.lastPathComponent,c);
        }
    }}
    if(!visited&&before==c->failed)rejected(c,dir.lastPathComponent,it?@"文件夹为空或只有隐藏文件":@"无法打开目录");
}
static void importFiles(NSArray *urls,TTCount *c){
    NSURL *root=libraryRoot(YES);
    if(!root)return rejected(c,location(),@"无法创建贴纸目录");
    for(NSUInteger i=0;i<urls.count;i++){@autoreleasepool{
        NSURL *src=urls[i];if(!src.isFileURL){rejected(c,src.lastPathComponent,@"不是本机文件");continue;}
        BOOL scope=[src startAccessingSecurityScopedResource];
        @try{
            NSFileCoordinator *co=[[NSFileCoordinator alloc] initWithFilePresenter:nil];NSError *err=nil;
            [co coordinateReadingItemAtURL:src options:0 error:&err byAccessor:^(NSURL *local){
                if(overlapsLibrary(local,root))rejected(c,local.lastPathComponent,@"此目录与贴纸库重叠，请换个目录或直接刷新");
                else if(isDir(local))takeFolder(local,root,NO,c);else takeOne(local,root,@"我的导入",c);
            }];
            if(err)rejected(c,src.lastPathComponent,detail(@"文件提供方无法读取",err));
        }@catch(NSException *exc){rejected(c,src.lastPathComponent,@"无法访问所选项目");}
        @finally{if(scope)[src stopAccessingSecurityScopedResource];}
    }}
}
static NSString *importPath(NSString *path,TTCount *c){
    if(!path.length||path.length>4096||[path containsString:@"://"])return @"请填写本机文件夹路径";
    BOOL absolute=[path hasPrefix:@"/"];
    NSArray *parts=[path componentsSeparatedByString:@"/"];
    NSURL *docs=[fm() URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
    NSURL *u=absolute?[NSURL fileURLWithPath:@"/" isDirectory:YES]:docs;
    NSUInteger start=0,added=0;
    if(!absolute&&[parts[0] isEqual:@"~"])start++;
    if(!absolute&&start<parts.count&&[parts[start] isEqual:@"Documents"])start++;
    for(NSUInteger i=start;i<parts.count;i++){
        NSString *s=parts[i];if(!s.length||[s isEqual:@"."])continue;
        if(!simple(s))return @"不能包含上级目录或隐藏项";
        u=absolute?child(u,s,YES):ensure(u,s,NO);
        if(!u)return @"找不到目录或无权读取，请用「选文件夹」";
        added++;
    }
    if(!u||!added)return @"请指定具体的表情包文件夹";
    if(!isDir(u))return @"找不到目录或无权读取，请用「选文件夹」";
    importFiles(@[u],c);return nil;
}
