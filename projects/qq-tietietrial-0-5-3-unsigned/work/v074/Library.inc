// Dedicated local library. Only regular files immediately under a pack are indexed.
static const NSUInteger TTMaxFile=20*1024*1024, TTMaxIndex=2400;
static NSString *const TTHistory=@"local.tietie.qq607.used.v1";
static NSString *const TTColumns=@"local.tietie.qq607.cols.v1";
static NSString *const TTSamples=@"local.tietie.qq607.examples.v1";
static NSString *const TTOptions=@"local.tietie.qq607.settings.v1";
static NSFileManager *fm(void){return [NSFileManager defaultManager];}
static NSDictionary *attrs(NSURL *u){return u ? [fm() attributesOfItemAtPath:u.path error:0] : nil;}
static BOOL isDir(NSURL *u){return [attrs(u)[NSFileType] isEqual:NSFileTypeDirectory];}
static BOOL simple(NSString *s){return s.length && ![s hasPrefix:@"."] && ![s containsString:@"/"] && ![s containsString:@"\\"];}
static NSURL *child(NSURL *p,NSString *s,BOOL dir){return p && simple(s) ? [p URLByAppendingPathComponent:s isDirectory:dir] : nil;}
static NSURL *ensure(NSURL *p,NSString *s,BOOL create){
    NSURL *dst=child(p,s,YES);
    if(!dst)return nil;
    if(!attrs(dst) && create)[fm() createDirectoryAtURL:dst withIntermediateDirectories:NO attributes:nil error:0];
    return isDir(dst) ? dst : nil;
}
static NSURL *libraryRoot(BOOL create){
    NSURL *docs=[fm() URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
    if(!isDir(docs))return nil;
    return ensure(ensure(docs,@"CustomFace",create),@"贴贴",create);
}
static NSArray *children(NSURL *url){
    return isDir(url) ? [fm() contentsOfDirectoryAtURL:url includingPropertiesForKeys:nil options:NSDirectoryEnumerationSkipsHiddenFiles error:0] : nil;
}
static NSString *format(NSURL *url){
    NSString *s=url.lastPathComponent.pathExtension.lowercaseString;
    if([s isEqual:@"jpg"])return @"jpeg";
    if([s isEqual:@"png"]||[s isEqual:@"jpeg"]||[s isEqual:@"gif"]||[s isEqual:@"webp"])return s;
    return nil;
}
static unsigned long long bytesIn(NSURL *url){
    if(!simple(url.lastPathComponent)||!format(url))return 0;
    NSDictionary *a=attrs(url); if(![a[NSFileType] isEqual:NSFileTypeRegular])return 0;
    unsigned long long n=[a[NSFileSize] unsignedLongLongValue];return n<=TTMaxFile?n:0;
}
static BOOL validBytes(NSData *data,NSString *fmt){
    if(data.length<12||data.length>TTMaxFile)return NO;
    const unsigned char *p=data.bytes;
    if([fmt isEqual:@"png"])return p[0]==137&&p[1]=='P'&&p[2]=='N'&&p[3]=='G'&&p[4]==13&&p[5]==10&&p[6]==26&&p[7]==10;
    if([fmt isEqual:@"gif"])return p[0]=='G'&&p[1]=='I'&&p[2]=='F'&&p[3]=='8'&&(p[4]=='7'||p[4]=='9')&&p[5]=='a';
    if([fmt isEqual:@"jpeg"])return p[0]==255&&p[1]==216&&p[2]==255;
    if([fmt isEqual:@"webp"])return p[0]=='R'&&p[1]=='I'&&p[2]=='F'&&p[3]=='F'&&p[8]=='W'&&p[9]=='E'&&p[10]=='B'&&p[11]=='P';
    return NO;
}
// Entries are created only by scanPacks. Rebuild both components under the
// current sandbox root. Never use a path or filename supplied by the page.
static NSData *readImage(NSDictionary *entry,NSURL **resolved,NSString **failure){
    *failure=@"E01";
    if(!entry)return nil;
    *failure=@"E02";NSURL *root=libraryRoot(NO);if(!root)return nil;
    *failure=@"E03";NSURL *dir=ensure(root,entry[@"pack"],NO);if(!dir)return nil;
    *failure=@"E04";NSURL *file=child(dir,entry[@"name"],NO);
    unsigned long long expected=bytesIn(file);if(!expected)return nil;
    *failure=@"E05";NSData *d=[NSData dataWithContentsOfURL:file];if(!d||d.length!=expected)return nil;
    *failure=@"E06";if(!validBytes(d,format(file)))return nil;
    *failure=nil;if(resolved)*resolved=file;return d;
}
static NSUserDefaults *prefs(void){return [NSUserDefaults standardUserDefaults];}
static void seed(NSURL *root){
    if(!root||[[prefs() stringForKey:TTSamples] isEqual:@"1"])return;
    BOOL ok=YES;
    for(NSUInteger j=0;j<sizeof(ttExamples)/sizeof(ttExamples[0]);j++){@autoreleasepool{
        TTAsset a=ttExamples[j];NSURL *dir=ensure(root,[NSString stringWithUTF8String:a.pack],YES);
        NSURL *url=child(dir,[NSString stringWithUTF8String:a.name],NO);
        if(!url){ok=NO;continue;}
        if(!attrs(url)&&![[NSData dataWithBytes:a.bytes length:a.n] writeToURL:url options:NSDataWritingWithoutOverwriting error:0])ok=NO;
    }}
    if(ok)[prefs() setObject:@"1" forKey:TTSamples];
}
// Leave prior releases' images on disk. Hide only old sample locations
// with a matching size and content fingerprint. User additions remain visible.
static BOOL retired(NSString *pack,NSURL *url,unsigned long long size){
    if(![pack isEqual:@"01 橘猫"]&&![pack isEqual:@"02 小兔"]&&![pack isEqual:@"03 团子"])return NO;
    for(NSUInteger i=0;i<sizeof(ttRetired)/sizeof(ttRetired[0]);i++){
        TTRetired old=ttRetired[i];
        if(old.size!=size||![pack isEqual:[NSString stringWithUTF8String:old.pack]]||![url.lastPathComponent isEqual:[NSString stringWithUTF8String:old.name]])continue;
        NSData *data=[NSData dataWithContentsOfURL:url];if(data.length!=size)return NO;
        const unsigned char *ptr=data.bytes;unsigned long long hash=14695981039346656037ULL;
        for(NSUInteger k=0;k<size;k++)hash=(hash^ptr[k])*1099511628211ULL;
        return hash==old.fingerprint;
    }
    return NO;
}
static NSDictionary *scanPacks(NSUInteger gen,NSMutableDictionary *files,NSString *notice){
    NSURL *root=libraryRoot(YES);seed(root);
    NSArray *dirs=children(root);NSMutableArray *rows=[NSMutableArray new];BOOL full=NO;
    for(NSUInteger i=0;i<dirs.count&&!full;i++){@autoreleasepool{
        NSURL *dir=dirs[i];if(!simple(dir.lastPathComponent))continue;NSArray *list=children(dir);
        for(NSUInteger j=0;j<list.count;j++){@autoreleasepool{
            NSURL *url=list[j];unsigned long long n=bytesIn(url);if(!n||retired(dir.lastPathComponent,url,n))continue;
            if(rows.count>=TTMaxIndex){full=YES;break;}
            NSString *key=[NSString stringWithFormat:@"p%lu_%lu",(unsigned long)gen,(unsigned long)rows.count];
            NSDictionary *entry=@{@"pack":dir.lastPathComponent,@"name":url.lastPathComponent,@"id":key};
            files[key]=entry;[rows addObject:entry];
        }}
    }}
    if(!dirs)notice=@"无法打开贴纸目录，请检查存储空间";
    if(full)notice=@"只显示前 2400 张，请精简贴纸包";
    return @{@"kind":@"index",@"rows":rows,@"settings":[prefs() stringForKey:TTOptions]?:@"{}",@"recent":[prefs() stringForKey:TTHistory]?:@"[]",@"cols":[prefs() stringForKey:TTColumns]?:@"0",@"notice":notice?:@""};
}
typedef struct {NSUInteger added, skipped, examined;unsigned long long total;BOOL full;} TTCount;
static void takeFile(NSURL *src,NSURL *root,NSString *pack,TTCount *c){
    if(c->full)return;
    if(++c->examined>2400){c->full=YES;return;}
    unsigned long long n=bytesIn(src);
    if(!n||!root||!simple(pack)){c->skipped++;return;}
    NSURL *dst=child(ensure(root,pack,YES),src.lastPathComponent,NO);
    if(!dst||attrs(dst)){c->skipped++;return;}
    if(c->total+n>256*1024*1024){c->full=YES;return;}
    NSData *raw=[NSData dataWithContentsOfURL:src];
    if(!validBytes(raw,format(src))||![raw writeToURL:dst options:NSDataWritingWithoutOverwriting error:0]){c->skipped++;return;}
    c->total+=raw.length;c->added++;
}
static void takeFolder(NSURL *src,NSURL *root,TTCount *c){
    NSArray *items=children(src);
    if(!items.count)c->skipped++;
    for(NSUInteger j=0;j<items.count&&!c->full;j++){@autoreleasepool{
        NSURL *u=items[j];
        if(isDir(u)){
            NSArray *files=children(u);
            if(!files.count)c->skipped++;
            for(NSUInteger k=0;k<files.count&&!c->full;k++){@autoreleasepool{takeFile(files[k],root,u.lastPathComponent,c);}}
        }else takeFile(u,root,src.lastPathComponent,c);
    }}
}
static NSString *importFiles(NSArray *urls){
    NSURL *root=libraryRoot(YES);__block TTCount c={0};
    if(!root)return @"无法创建贴纸目录";
    for(NSUInteger i=0;i<urls.count&&!c.full;i++){@autoreleasepool{
        NSURL *src=urls[i];if(!src.isFileURL){c.skipped++;continue;}
        BOOL scope=[src startAccessingSecurityScopedResource];
        @try{
            NSFileCoordinator *co=[[NSFileCoordinator alloc] initWithFilePresenter:nil];
            NSError *err=nil;
            [co coordinateReadingItemAtURL:src options:0 error:&err byAccessor:^(NSURL *local){
                if(isDir(local))takeFolder(local,root,&c);else takeFile(local,root,@"我的导入",&c);
            }];
            if(err)c.skipped++;
        }@finally{if(scope)[src stopAccessingSecurityScopedResource];}
    }}
    return [NSString stringWithFormat:@"导入 %lu 张，跳过 %lu 项%@",(unsigned long)c.added,(unsigned long)c.skipped,c.full?@"，已达批次上限":@""];
}

// Only a user-initiated import accepts a path. Other operations take scan IDs.
static NSString *importPath(NSString *path){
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
    if(!isDir(u)||!children(u))return @"找不到目录或无权读取，请用「选文件夹」";
    NSString *src=u.URLByResolvingSymlinksInPath.path;
    NSString *dst=libraryRoot(YES).URLByResolvingSymlinksInPath.path;
    if(!src.length||!dst.length)return @"目录不可用，请检查后重试";
    if([src isEqual:dst]||[src hasPrefix:[dst stringByAppendingString:@"/"]]||[dst hasPrefix:[src stringByAppendingString:@"/"]])return @"此目录与贴纸库重叠，请换个目录或直接刷新";
    return importFiles(@[u]);
}
