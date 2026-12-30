// Only relative paths under this installation's Documents directory are stored.
static NSString *const TTLocation=@"local.tietie.qq607.location.072";
static NSString *location(void){return [prefs() stringForKey:TTLocation]?:@"贴贴";}
static NSString *normalizePath(NSString *text){
    if(!text.length||text.length>2048||[text hasPrefix:@"/"]||[text containsString:@":"]||[text containsString:@"\\"])return nil;
    NSArray *parts=[text componentsSeparatedByString:@"/"];NSUInteger i=0;
    if([parts[0] isEqual:@"~"]){if(parts.count<2||![parts[1] isEqual:@"Documents"])return nil;i++;}
    if(i<parts.count&&[parts[i] isEqual:@"Documents"])i++;
    NSString *out=nil;
    for(;i<parts.count;i++){
        NSString *s=parts[i];if(!s.length)continue;
        if(!simple(s)||[s isEqual:@"~"]||(!out&&[s isEqual:@"Documents"]))return nil;
        out=out?[NSString stringWithFormat:@"%@/%@",out,s]:s;
    }
    return out;
}
static NSURL *relativeFolder(NSString *relative,BOOL create){
    NSURL *u=documents();if(!isDir(u)||!relative.length)return nil;
    NSArray *parts=[relative componentsSeparatedByString:@"/"];
    for(NSUInteger i=0;u&&i<parts.count;i++)u=ensure(u,parts[i],create);
    return u;
}
static NSURL *libraryRoot(BOOL create){return relativeFolder(location(),create);}
static NSString *recentKey(void){
    NSString *p=location();return [p isEqual:@"贴贴"]?TTHistory:[NSString stringWithFormat:@"%@/%@",TTHistory,p];
}
static BOOL nestedPaths(NSString *first,NSString *second){
    NSString *a=first.lowercaseString,*b=second.lowercaseString;
    return [a hasPrefix:[b stringByAppendingString:@"/"]]||[b hasPrefix:[a stringByAppendingString:@"/"]];
}
static NSString *changeLocation(NSString *input,BOOL move){
    NSString *target=normalizePath(input),*current=location();
    if(!target)return @"请填写 QQ 的 Documents 下的相对路径，不能使用上级目录、绝对路径或隐藏项";
    if([target isEqual:current])return nil;
    if(nestedPaths(current,target))return @"新旧图库不能互相包含，请选择独立目录";
    NSURL *old=libraryRoot(NO),*next=relativeFolder(target,YES);
    if(!next||!children(next))return @"无法创建或读取目录，请检查路径、权限和可用空间";
    if(old&&[attrs(old)[NSFileSystemFileNumber] isEqual:attrs(next)[NSFileSystemFileNumber]])return nil;
    if(move){
        NSArray *dirs=children(old);if(!dirs)return @"无法读取原图库，未更改保存目录";
        NSMutableArray *pending=[NSMutableArray new];
        for(NSUInteger i=0;i<dirs.count;i++){
            NSURL *folder=dirs[i];NSString *name=folder.lastPathComponent;
            if(!simple(name)||!isDir(folder))continue;
            if(attrs(child(next,name,YES)))return [NSString stringWithFormat:@"目标已有「%@」，为避免覆盖未迁移",name];
            [pending addObject:folder];
        }
        for(NSUInteger i=0;i<pending.count;i++){
            NSURL *folder=pending[i];
            if([fm() moveItemAtURL:folder toURL:child(next,folder.lastPathComponent,YES) error:0])continue;
            BOOL restored=YES;
            while(i>0){
                NSURL *prev=pending[--i];
                if(![fm() moveItemAtURL:child(next,prev.lastPathComponent,YES) toURL:prev error:0])restored=NO;
            }
            return restored?@"迁移未完成，已还原原目录":@"部分表情包未能还原，请检查新旧两个目录";
        }
    }
    NSString *recent=[prefs() stringForKey:recentKey()];
    [prefs() setObject:target forKey:TTLocation];
    if(move&&recent)[prefs() setObject:recent forKey:recentKey()];
    return nil;
}
