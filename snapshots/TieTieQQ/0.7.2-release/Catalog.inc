// A scan only lists pack directories. Page requests originate in visible rows,
// visible tabs, recent items, search, or the currently edited pack.
static NSMutableDictionary *ttCachedNames;
static NSArray *listPack(NSURL *dir){
    NSArray *files=[fm() contentsOfDirectoryAtURL:dir includingPropertiesForKeys:@[NSURLIsRegularFileKey,NSURLFileSizeKey] options:NSDirectoryEnumerationSkipsHiddenFiles error:0];
    if(!files)return nil;
    NSMutableArray *names=[NSMutableArray new];
    for(NSUInteger i=0;i<files.count;i++){@autoreleasepool{
        NSURL *file=files[i];NSString *name=file.lastPathComponent;
        if(!simple(name))continue;
        id regular=nil,size=nil;
        if([file getResourceValue:&regular forKey:NSURLIsRegularFileKey error:0]&&![regular unsignedIntegerValue])continue;
        if([file getResourceValue:&size forKey:NSURLFileSizeKey error:0]&&(![size unsignedLongLongValue]||[size unsignedLongLongValue]>TTMaxFile))continue;
        if(retired(dir.lastPathComponent,file,[size unsignedLongLongValue]))continue;
        [names addObject:name];
    }}
    return [names sortedArrayUsingSelector:@selector(localizedStandardCompare:)];
}
static NSDictionary *scanPacks(NSUInteger gen,NSMutableDictionary *book,NSString *notice,BOOL refresh){
    NSString *moved=migrateLibrary();NSURL *root=libraryRoot(YES);seed(root);
    if(moved)notice=moved;
    NSArray *dirs=children(root);NSMutableArray *packs=[NSMutableArray new];
    NSMutableDictionary *next=[NSMutableDictionary new];
    for(NSUInteger i=0;i<dirs.count;i++){@autoreleasepool{
        NSURL *dir=dirs[i];NSString *name=dir.lastPathComponent;if(!simple(name))continue;
        NSDictionary *a=attrs(dir);if(![a[NSFileType] isEqual:NSFileTypeDirectory])continue;
        id ino=a[NSFileSystemFileNumber],date=a[NSFileModificationDate];
        NSDictionary *cached=refresh?nil:ttCachedNames[name];NSArray *names=nil;
        if([ino isEqual:cached[@"inode"]]&&[date isEqual:cached[@"date"]])names=cached[@"names"];
        if(!names&&([name isEqual:@"01 橘猫"]||[name isEqual:@"02 小兔"]||[name isEqual:@"03 团子"])){
            names=listPack(dir);if(names&&!names.count)continue;
        }
        NSString *token=[NSString stringWithFormat:@"b%lu_%lu",gen,i];
        NSMutableDictionary *p=[NSMutableDictionary new];p[@"name"]=name;p[@"index"]=@(packs.count);
        if(ino)p[@"inode"]=ino;if(date)p[@"date"]=date;
        if(names)p[@"names"]=names;
        next[name]=p;book[token]=p;
        [packs addObject:@{@"name":name,@"token":token}];
    }}
    ttCachedNames=next;
    if(!dirs)notice=@"无法打开贴纸目录，请检查路径、权限和空间";
    return @{@"kind":@"index",@"packs":packs,@"location":location(),@"generation":@(gen),@"settings":[prefs() stringForKey:TTOptions]?:@"{}",@"recent":[prefs() stringForKey:recentKey()]?:@"[]",@"cols":[prefs() stringForKey:TTColumns]?:@"0",@"notice":notice?:@""};
}
static NSURL *verifiedPack(NSDictionary *pack){
    NSURL *dir=ensure(libraryRoot(NO),pack[@"name"],NO);
    return dir&&[pack[@"inode"] isEqual:attrs(dir)[NSFileSystemFileNumber]]?dir:nil;
}
static NSDictionary *pageFor(NSMutableDictionary *pack,NSDictionary *req,NSUInteger gen){
    NSString *name=pack[@"name"],*token=req[@"token"];NSURL *dir=verifiedPack(pack);
    NSArray *names=pack[@"sorted"];
    if(dir&&!names){
        names=pack[@"names"]?:listPack(dir);
        if(names){
            pack[@"names"]=names;
            NSArray *order=req[@"order"];
            if([order isKindOfClass:[NSArray class]]&&order.count){
                NSMutableDictionary *available=[NSMutableDictionary new];NSMutableArray *sorted=[NSMutableArray new];
                for(NSUInteger i=0;i<names.count;i++)available[names[i]]=names[i];
                for(NSUInteger i=0;i<order.count;i++){
                    NSString *k=order[i];if(!simple(k)||!available[k])continue;
                    [sorted addObject:available[k]];[available removeObjectForKey:k];
                }
                for(NSUInteger i=0;i<names.count;i++)if(available[names[i]])[sorted addObject:names[i]];
                names=sorted;
            }
            pack[@"sorted"]=names;
        }
    }
    if(!dir||!names)return @{@"kind":@"page",@"token":token,@"error":@"目录已变化或无法读取，请刷新"};
    NSUInteger start=[req[@"start"] unsignedIntegerValue];if(start>names.count)start=names.count;
    NSUInteger end=start+128;if(end>names.count)end=names.count;
    NSMutableArray *rows=[NSMutableArray new];
    void (^emit)(NSUInteger)=^(NSUInteger j){
        NSString *key=[NSString stringWithFormat:@"p%lu_%lu",gen,([pack[@"index"] unsignedIntegerValue]<<32)+j];
        NSDictionary *item=@{@"id":key,@"pack":name,@"name":names[j],@"pos":@(j)};
        [rows addObject:item];
    };
    for(NSUInteger i=start;i<end;i++)emit(i);
    NSArray *wants=req[@"wants"];
    if(!start&&[wants isKindOfClass:[NSArray class]]&&wants.count&&end<names.count){
        NSMutableDictionary *wanted=[NSMutableDictionary new];
        for(NSUInteger j=0;j<wants.count;j++)if(simple(wants[j]))wanted[wants[j]]=wants[j];
        for(NSUInteger j=end;j<names.count&&wanted.count;j++)if(wanted[names[j]]){emit(j);[wanted removeObjectForKey:names[j]];}
    }
    return @{@"kind":@"page",@"token":token,@"start":@(start),@"count":@(names.count),@"rows":rows};
}
static NSString *deletePack(NSDictionary *pack){
    NSURL *dir=verifiedPack(pack);
    if(!dir)return @"目录不存在或已被替换，请刷新后重试";
    NSError *err=nil;
    if(![fm() removeItemAtURL:dir error:&err])return detail(@"未能完整删除，请刷新检查",err);
    [ttCachedNames removeObjectForKey:pack[@"name"]];
    return nil;
}
