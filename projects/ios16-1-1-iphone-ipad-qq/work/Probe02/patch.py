from pathlib import Path
p=Path('Probe.m')
s=p.read_text(encoding='utf8').replace('TTLayoutProbe607','TTLayoutProbe607V2')
s=s.replace('static UIViewController *front', '''static UILabel *note(UIWindow *w, CGRect frame, NSString *text, UIColor *color, double seconds) {
    UILabel *l=[[UILabel alloc] initWithFrame:frame];
    l.userInteractionEnabled=NO;l.backgroundColor=color;l.textColor=[UIColor whiteColor];
    l.textAlignment=NSTextAlignmentCenter;l.numberOfLines=2;l.text=text;
    [w addSubview:l];
    later(seconds,^{[l removeFromSuperview];});
    return l;
}
static UIViewController *front''').replace('static UILabel *note','static void later(double,void(^)(void));\nstatic UILabel *note')
s=s.replace('    if(self.badge.window && self.badge.window!=w)[self finish:@"window_changed"];','''    if(![build() isEqualToString:@"9.1.25.607"]){
        self.disabled=YES;
        note(w,box(8,w.safeAreaInsets.top+8,w.bounds.size.width-16,62),
            [NSString stringWithFormat:@"贴测已暂停 · 当前构建 %@\\n仅支持 9.1.25.607",build()], [UIColor systemOrangeColor],7);
        return;
    }
    if(self.badge.window && self.badge.window!=w)[self finish:@"window_changed"];''')
s=s.replace('|| ![build() isEqualToString:@"9.1.25.607"]','|| ![[[NSBundle mainBundle] objectForInfoDictionaryKey:@"CFBundleShortVersionString"] isEqualToString:@"9.1.25"]')
s=s.replace('    [self addRun:@{@"mode":@"toolbar",@"smile":self.first,@"plus":m}];[self finish:@"done"];','''    // No forwarding of taps or editing existing controls. A temporary label is a visual guide only.
    NSDictionary *smile=self.first;
    NSArray *r=smile[@"bounds"];
    double sx=[r[0] doubleValue],sy=[r[1] doubleValue],sw=[r[2] doubleValue],sh=[r[3] doubleValue];
    double gap=f.origin.x-sx-sw,mid=sx+sw/2,dist=f.origin.x+f.size.width/2-mid;
    double cy=sy+sh/2,offset=f.origin.y+f.size.height/2-cy;
    BOOL known=control && [smile[@"kind"] isEqualToString:@"control"] && sw>0 && sh>0 && f.size.width>0 && f.size.height>0 && dist>0 && dist<220 && offset>-22 && offset<22;
    double width=dist/2<34?dist/2:34;
    if(width>gap)width=gap;
    double x=mid+(dist/2<34?dist/2:34)-width/2;
    if(x<sx+sw)x=sx+sw;
    if(x+width>f.origin.x)x=f.origin.x-width;
    BOOL preview=known && width>=25 && x>=0 && x+width<=w.bounds.size.width && cy>=14 && cy+14<=w.bounds.size.height;
    [self addRun:@{@"mode":@"toolbar",@"smile":smile,@"plus":m,@"preview":@(preview)}];
    [self finish:@"done"];
    NSString *result=known?[NSString stringWithFormat:@"按钮间隔约 %d pt · %@",rnd(gap),preview?@"蓝色“贴”预览 4 秒":@"暂不放置"]:@"未识别两个独立控件 · 已记下点位";
    if(preview)note(w,box(x+0.5,cy-14,width-1,28),@"贴",[UIColor systemBlueColor],4);
    note(w,box(8,w.safeAreaInsets.top+2,w.bounds.size.width-16,48),result,[UIColor systemBlueColor],4);''')
s=s.replace('先进入测试聊天。发送前点橙色标记，再由你手动发送。点红钮停止。只统计界面控件，最长 45 秒。','首次只需校准，不用发图。蓝色“贴”仅预览 4 秒。A 至 D 为可选界面测量，45 秒自动停止。')
s=s.replace('if(self.mode){[self sample];','if(self.mask){[self finish:@"cancel"];return;}\n    if(self.mode){[self sample];')
s=s.replace('if(!self.mask)[w bringSubviewToFront:self.badge];','if(!self.mask)[w bringSubviewToFront:self.badge];')
s=s.replace('    self.mask.userInteractionEnabled=NO;','    self.mask.hidden=YES;').replace('    self.mask.userInteractionEnabled=YES;','    self.mask.hidden=NO;')
p.write_text(s,encoding='utf8')
p=Path('build.py');s=p.read_text().replace('TTLayoutProbe607','TTLayoutProbe607V2');p.write_text(s)
p=Path('查看报告.html');s=p.read_text(encoding='utf8').replace('共 \'+o.runs.length+\' 组。\'+(left.length?\'建议补充 \'+left.join(\'、\'):\'校准和两组 PNG 对照均有记录。\')', '共 \'+o.runs.length+\' 组。\'+(types.has(\'toolbar\')?\'已记录工具栏校准。\':\'尚未校准工具栏。\')').replace('node(card,\'h2\',(idx+1)+\' · 工具栏校准\');', '''node(card,'h2',(idx+1)+' · 工具栏校准');if(typeof r.preview==='boolean')node(card,'small',r.preview?'已尝试显示 4 秒预览，位置请以真机为准。':'本次未放置预览。');''');p.write_text(s,encoding='utf8')
