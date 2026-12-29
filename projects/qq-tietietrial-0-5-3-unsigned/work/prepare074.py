from pathlib import Path
import shutil,re
src=Path('work/v073');dst=Path('work/v074');dst.mkdir(exist_ok=True)
for n in ['TieTieQQ.m','Host.inc','Library.inc','Runtime.inc','PadHost.inc','PadWindow.inc','PadLayout.h','Compat.h','Panel.html','assets.py','build.py','verify-arm64.py','verify_pad.py','verify_settings.py','panel-test.cjs']:
 shutil.copyfile(src/n,dst/n)
shutil.copytree(src/'fixtures',dst/'fixtures',dirs_exist_ok=True)
p=dst/'TieTieQQ.m';t=p.read_text(encoding='utf8')
t=t.replace('#import "Diagnostics.inc"','').replace('#import "Settings.inc"','#import "Hooks.inc"')
t=t.replace('@property(nonatomic,strong) NSString *diagnosticStatus,*lastDiagnosticStatus,*lastException;','').replace('@property(nonatomic,assign) double diagnosticTime;','')
t=t.replace('supported,fallback,wantsDiagnostics','supported')
for line in ['- (void)persistDiagnostics:(BOOL)force;','- (void)showDiagnostics;','- (void)recordEntryState;','    self.diagnosticStatus=@"launched";[self persistDiagnostics:YES];']:
 t=t.replace(line,'')
t=t.replace('return !self.bar||padBarExposed(self.bar,w,nil);','return self.bar&&padBarExposed(self.bar,w,nil);')
t=t.replace('self.fallback?nil:[UIImage imageWithData:','[UIImage imageWithData:').replace('self.fallback?@"贴贴":@"贴"','@"贴"')
t=t.replace('b.accessibilityHint=@"轻点开关贴纸浮窗，长按查看本机诊断";','b.accessibilityHint=@"轻点开关贴纸面板";')
t=t.replace('    [b addGestureRecognizer:[[UILongPressGestureRecognizer alloc] initWithTarget:self action:@selector(entryLongPress:)]];','')
a=t.index('- (void)tick {');b=t.index('- (void)layout {',a)
t=t[:a]+'''- (void)tick {
    @try{
        ttInstallHooks();
        if(now()<self.waitUntil||(self.modal&&(self.modal.viewIfLoaded.window||self.modal.isBeingDismissed)))return;
        NSArray *windows=padWindows();
        if(!self.usingPad&&padDevice(windows)){[self detach];self.usingPad=YES;}
        if(self.usingPad){
            UIViewController *owner=nil;UIView *bar=nil;UIWindow *w=nil;
            UIView *card=self.card,*outside=self.outside;BOOL c=card.userInteractionEnabled,o=outside.userInteractionEnabled;
            card.userInteractionEnabled=NO;outside.userInteractionEnabled=NO;
            @try{w=padSelectWindow(windows,self.entryWindow,&bar,&owner);}
            @finally{card.userInteractionEnabled=c;outside.userInteractionEnabled=o;}
            if(!w||!bar||!owner){if(self.button)[self detach];return;}
            if(w!=self.entryWindow||bar!=self.bar||owner!=self.owner){
                [self detach];self.entryWindow=w;self.bar=bar;self.owner=owner;
            }
        }else{
            UIWindow *w=keyWindow();if(!w){if(self.button)[self detach];return;}
            if(![self live]){
                if(self.button)[self detach];
                UIView *bar=visibleBar(w);UIViewController *owner=chatOwner(bar);
                if(!owner||!bar)return;
                self.owner=owner;self.bar=bar;if(![self live])return;
            }
        }
        [self attachEntry];
        if(self.web&&[self currentChat]!=self.pinned)[self close];
        [self layout];
    }@catch(NSException *e){[self detach];}
}
''' +t[b:]
t=t.replace('if(!canvas||!b||(!bar&&!self.usingPad))return;','if(!canvas||!b||!bar)return;')
t=t.replace('padFallbackPane','padPane')
t=t.replace('        if(bar)pane=padChatBounds(pane,pane,padRect(bar,w));\n        else br=R(pane.origin.x,bottom(pane),pane.size.width,0);','        pane=padChatBounds(pane,pane,padRect(bar,w));')
t=t.replace('        }else{above=YES;f=padRescueFrame(pane);}','        }')
t=t.replace(';self.wantsDiagnostics=NO','')
a=t.index('    }@catch(NSException *e){self.lastException=diagClass(e);self.diagnosticStatus=@"panel-exception";')
b=t.index('- (void)webViewWebContentProcessDidTerminate:',a)
t=t[:a]+'''    }@catch(NSException *e){[self close];hint([self canvas],@"本次无法打开贴贴，请重新进入聊天");}
}
''' +t[b:]
t=t.replace('            if(self.usingPad)webEvent(self.web,@{@"kind":@"host",@"fallback":@(self.fallback),@"canSend":@([self currentChat]!=nil),@"canPaste":@(visibleInput(self.bar)!=nil)});','')
t=t.replace('            if(self.wantsDiagnostics)[self showDiagnostics];','')
t=re.sub(r'^.*if\(\[action isEqual:@"(?:diagnostics|copyDiagnostics|shareDiagnostics)"\]\).*$', '',t,flags=re.M)
t=t.replace('            ttTrace(@"loaded",@{@"plugin":@"0.7.3",@"hardware":ttHardware()});','')
t=t.replace('                ttTrace(@"launch-exception",@{@"class":diagClass(e)});\n                ttInstance.lastException=diagClass(e);ttInstance.diagnosticStatus=@"launch-exception";[ttInstance persistDiagnostics:YES];','                [ttInstance detach];')
assert all(s not in t for s in ['diagClass','diagnosticStatus','persistDiagnostics','ttTrace','self.fallback','wantsDiagnostics','padRescueFrame'])
p.write_text(t.replace('0.7.3','0.7.4'),encoding='utf8')
p=dst/'Runtime.inc';t=p.read_text(encoding='utf8');a=t.index('static void ttTrace(NSString *event,NSDictionary *details){');t=t[:a]
t=t.replace('// UIKit state and the settings entry share a bounded local event history.','// Track the selected QQ split pane without collecting runtime logs.')
for line in ['static NSMutableArray *ttEvents,*ttSnapshots;','static NSDictionary *ttLastEntryState;','static NSUInteger ttSettingsRows;','static NSArray *ttHooksState(void);','static void ttPresentDiagnostics(UIViewController *,UIView *);']:
 t=t.replace(line,'')
t=t.replace('static void ttHostChanged(UIViewController *,NSString *,BOOL);','static void ttHostChanged(UIViewController *,BOOL);')
p.write_text(t,encoding='utf8')
p=dst/'PadHost.inc';t=p.read_text(encoding='utf8');t=t.replace('*floating=YES;return padFloatingFrame(pane,r,a.face,a.plus);','*floating=NO;return R(0,0,0,0);');p.write_text(t,encoding='utf8')
p=dst/'PadWindow.inc';t=p.read_text(encoding='utf8');t=t[:t.index('static CGRect padRescueFrame(')].replace('padFallbackPane','padPane');p.write_text(t,encoding='utf8')
p=dst/'PadLayout.h';t=p.read_text(encoding='utf8');p.write_text(t[:t.index('static CGRect padFloatingFrame(')],encoding='utf8')
p=dst/'Panel.html';t=p.read_text(encoding='utf8')
t=re.sub(r'^#(?:hostStatus|hostDiagnostics|hostReport|showHostDiagnostics)[^\n]*\n','',t,flags=re.M)
t=re.sub(r'^<button id="hostStatus"[^\n]*\n','',t,flags=re.M)
t=t.replace('<button id="showHostDiagnostics">查看入口诊断 · 0.7.3</button>','')
t=re.sub(r'^<div id="hostDiagnostics"[^\n]*\n','',t,flags=re.M)
a=t.index('let hostState=null;');b=t.index('function toast(',a);t=t[:a]+t[b:]
a=t.index(" if(p.kind==='diagnostics')");b=t.index(" if(p.kind==='index')",a);t=t[:a]+t[b:]
t=t.replace("||!$('hostDiagnostics').hidden",'')
t=re.sub(r'^ if\(hostState[^\n]*\n','',t,flags=re.M)
t=t.replace('diagnostic','loadStatus').replace('0.7.3','0.7.4')
assert 'Diagnostics' not in t and 'hostState' not in t
p.write_text(t,encoding='utf8')
p=dst/'panel-test.cjs';t=p.read_text(encoding='utf8').replace('#diagnostic','#loadStatus').replace('0.7.3','0.7.4');a=t.index('async function hostDiagnosticsTest(');b=t.index('\nasync function ',a+1);t=t[:a]+t[b:];t=re.sub(r'^.*diagnosticsPage[^\n]*\n','',t,flags=re.M);p.write_text(t,encoding='utf8')
print('Prepared v074 source. Native diagnostics, log collection and backup floating entry removed.')
