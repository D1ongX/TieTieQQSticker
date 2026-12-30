// Dedicated local library. Only regular files immediately under a pack are indexed.
static const NSUInteger TTMaxFile=20*1024*1024;
static NSString *const TTHistory=@"local.tietie.qq607.used.v1";
static NSString *const TTColumns=@"local.tietie.qq607.cols.v1";
static NSString *const TTSamples=@"local.tietie.qq607.examples.v1";
static NSString *const TTOptions=@"local.tietie.qq607.settings.v1";
static NSFileManager *fm(void){return [NSFileManager defaultManager];}
static NSDictionary *attrs(NSURL *u){return u ? [fm() attributesOfItemAtPath:u.path error:0] : nil;}
static BOOL isDir(NSURL *u){return [attrs(u)[NSFileType] isEqual:NSFileTypeDirectory];}
static BOOL simple(NSString *s){return [s isKindOfClass:[NSString class]] && s.length && ![s hasPrefix:@"."] && ![s containsString:@"/"] && ![s containsString:@"\\"];}
static NSURL *child(NSURL *p,NSString *s,BOOL dir){return p && simple(s) ? [p URLByAppendingPathComponent:s isDirectory:dir] : nil;}
static NSURL *ensure(NSURL *p,NSString *s,BOOL create){
    NSURL *dst=child(p,s,YES);
    if(!dst)return nil;
    if(!attrs(dst) && create)[fm() createDirectoryAtURL:dst withIntermediateDirectories:NO attributes:nil error:0];
    return isDir(dst) ? dst : nil;
}
static NSArray *children(NSURL *url){
    return isDir(url) ? [fm() contentsOfDirectoryAtURL:url includingPropertiesForKeys:nil options:NSDirectoryEnumerationSkipsHiddenFiles error:0] : nil;
}
static NSUserDefaults *prefs(void){return [NSUserDefaults standardUserDefaults];}
static NSURL *documents(void){return [fm() URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;}
#import "Storage.inc"
static NSString *detail(NSString *reason,NSError *error){
    return error.localizedDescription.length?[NSString stringWithFormat:@"%@ · %@",reason,error.localizedDescription]:reason;
}
// Only the serial library queue migrates files. A partial merge can be retried.
static NSString *migrateLibrary(void){
    NSString *key=@"local.tietie.qq607.root.072";
    if([prefs() stringForKey:TTLocation]||[[prefs() stringForKey:key] isEqual:@"1"])return nil;
    NSURL *docs=documents();if(!isDir(docs))return @"无法访问 QQ 文稿目录";
    NSURL *old=ensure(ensure(docs,@"CustomFace",NO),@"贴贴",NO),*dst=child(docs,@"贴贴",YES);
    if(!old){[prefs() setObject:@"1" forKey:key];return nil;}
    NSError *err=nil;NSUInteger conflicts=0;
    if(!attrs(dst)){
        if(![fm() moveItemAtURL:old toURL:dst error:&err])return detail(@"旧图库迁移失败，保留原目录，请刷新重试",err);
    }else{
        if(!isDir(dst))return @"新图库不是有效目录，旧图库已保留";
        NSArray *list=children(old);if(!list)return @"旧图库无法读取，请检查权限后刷新";
        for(NSUInteger i=0;i<list.count;i++){@autoreleasepool{
            NSURL *dir=list[i];NSString *name=dir.lastPathComponent;
            if(!simple(name)||!isDir(dir))continue;
            NSURL *to=child(dst,name,YES);NSUInteger n=0;
            while(attrs(to))to=child(dst,[NSString stringWithFormat:@"%@（旧版 %lu）",name,++n],YES);
            if(n)conflicts++;
            if(!to||![fm() moveItemAtURL:dir toURL:to error:&err])return detail([NSString stringWithFormat:@"%@ 未迁移，原目录已保留",name],err);
        }}
    }
    [prefs() setObject:@"1" forKey:key];
    return conflicts?@"已迁移到 Documents/贴贴，同名包已加「旧版」标记":@"旧图库已迁至 Documents/贴贴";
}
static NSString *imageFormat(NSData *data){
    if(data.length<12)return nil;
    const unsigned char *p=data.bytes;
    if(p[0]==137&&p[1]=='P'&&p[2]=='N'&&p[3]=='G'&&p[4]==13&&p[5]==10&&p[6]==26&&p[7]==10)return @"png";
    if(p[0]=='G'&&p[1]=='I'&&p[2]=='F'&&p[3]=='8'&&(p[4]=='7'||p[4]=='9')&&p[5]=='a')return @"gif";
    if(p[0]==255&&p[1]==216&&p[2]==255)return @"jpeg";
    if(p[0]=='R'&&p[1]=='I'&&p[2]=='F'&&p[3]=='F'&&p[8]=='W'&&p[9]=='E'&&p[10]=='B'&&p[11]=='P')return @"webp";
    return nil;
}
static BOOL readableImage(NSData *data){
    CGImageSourceRef source=CGImageSourceCreateWithData((__bridge CFDataRef)data,0);
    if(!source)return NO;
    BOOL ok=CGImageSourceGetCount(source)>0&&CGImageSourceGetStatus(source)==0;
    CFRelease(source);return ok;
}
static NSString *imageName(NSString *name,NSString *fmt){
    NSString *ext=name.pathExtension.lowercaseString;
    if([ext isEqual:fmt]||([fmt isEqual:@"jpeg"]&&[ext isEqual:@"jpg"]))return name;
    NSString *base=ext.length?name.stringByDeletingPathExtension:name;
    return [NSString stringWithFormat:@"%@.%@",base,[fmt isEqual:@"jpeg"]?@"jpg":fmt];
}
static unsigned long long bytesIn(NSURL *url){
    NSDictionary *a=attrs(url);if(![a[NSFileType] isEqual:NSFileTypeRegular])return 0;
    unsigned long long n=[a[NSFileSize] unsignedLongLongValue];return n<=TTMaxFile?n:0;
}
static NSData *readImage(NSDictionary *entry,NSURL **resolved,NSString **failure){
    *failure=@"E01";if(!entry)return nil;
    *failure=@"E02";NSURL *root=libraryRoot(NO);if(!root)return nil;
    *failure=@"E03";NSURL *dir=ensure(root,entry[@"pack"],NO);if(!dir)return nil;
    *failure=@"E04";NSURL *file=child(dir,entry[@"name"],NO);
    unsigned long long expected=bytesIn(file);if(!expected)return nil;
    *failure=@"E05";NSData *d=[NSData dataWithContentsOfURL:file];if(!d||d.length!=expected)return nil;
    *failure=@"E06";if(!imageFormat(d))return nil;
    *failure=nil;if(resolved)*resolved=file;return d;
}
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
