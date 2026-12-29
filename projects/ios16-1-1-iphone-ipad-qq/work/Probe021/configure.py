from pathlib import Path
p=Path('Probe.m');s=p.read_text(encoding='utf8');s=s.replace('TTLayoutProbe607V2','TTLabProbe021').replace('com.tencent.mqq','local.tietie.loadlab').replace('9.1.25.607','21').replace('9.1.25','0.2.1').replace('QQ 工具栏','下方').replace('TieTieProbe-607.json','TieTieLab-21.json')
a=s.index('typedef struct {int nodes');b=s.index('@interface TTLabProbe');s=s[:a]+s[b:]
a=s.index('    if(![build()');b=s.index('    if(self.badge.window',a);s=s[:a]+'    if(![build() isEqualToString:@"21"])return;\n'+s[b:]
a=s.index('    if(self.mode && self.timeline)');b=s.index('-(void)calibrate {');s=s[:a]+'''    [self idle];
}
'''+s[b:]
a=s.index('-(void)exportReport {');b=s.index('@end',a);s=s[:a]+'''-(void)show {
    if(self.mask)return;
    [self calibrate];
}
'''+s[b:]
s=s.replace('    [self.mark removeFromSuperview];self.mark=nil;','').replace('||self.mode','').replace('    if(!self.mode)[self idle];','    [self idle];').replace('|| hit==self.mark','')
s=s[:s.index('static double now')]+s[s.index('static int rnd'):];s=s[:s.index('static UIViewController *front')]+s[s.index('static void later(double t,'):];s=s[:s.index('static void option')]+s[s.index('@interface TTLabProbe'):];s='\n'.join(l for l in s.splitlines() if not any(w in l for w in ['*mark;','*marks;','*timeline;','*mode;','double began;','-(void)sample;']))+'\n';p.write_text(s,encoding='utf8')

