from pathlib import Path
import shutil
root=Path('trial052');root.mkdir(exist_ok=True)
shutil.copytree('native',root/'native',dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.o'))
for filename in ['build.py','package_trial.py','README-trial.md','device.cjs']:
 shutil.copy2(filename,root/filename)
def edit(file,rs):
 p=root/file;s=p.read_text(encoding='utf8')
 for a,b in rs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s,encoding='utf8')
edit('native/PublicAPI.h',[
 ('@interface NSObject\n','@interface NSObject { @private Class isa; }\n'),
 ('@interface UIView : NSObject','@interface UIResponder : NSObject @end\n@interface UIView : UIResponder'),
 ('@interface UIViewController : NSObject','@interface UIViewController : UIResponder'),
 ('@interface UIResponder : NSObject @end\n@protocol UIApplicationDelegate','@protocol UIApplicationDelegate'),
 ('@interface WKScriptMessage : NSObject','@interface WKScriptMessage : NSObject\n@property(readonly,weak) WKWebView *webView;')])
edit('native/main.m',[
 ('@property(weak) WKWebView *web;\n',''),
 ('- (void)start;', '- (void)startInWebView:(WKWebView *)web;'),
 ('- (void)start {','- (void)startInWebView:(WKWebView *)web {'),
 ('[self.web loadHTMLString:html baseURL:nil];','[web loadHTMLString:html baseURL:nil];'),
 ('[self.web evaluateJavaScript:call completionHandler:nil];','[message.webView evaluateJavaScript:call completionHandler:nil];'),
 ('    self.library.web=self.browser;\n    [self.library start];','    [self.library startInWebView:self.browser];'),
 ('[self.library start];','[self.library startInWebView:view];'),
 ('@interface LocalLibrary : NSObject', '''// Never assume a zero-length NSObject prefix on arm64. Verify the generated
// field offsets separately after linking as part of build.py.
_Static_assert(sizeof(void *) == 8, "This test app requires arm64");
@interface LocalLibrary : NSObject''')])
edit('native/Trial.html',[('贴贴 · 本机测试','贴贴试用 0.5.2'),('贴贴 0.5 ·','贴贴 0.5.2 ·')])
edit('package_trial.py',[("out=Path('../outputs')","out=Path(os.environ.get('TIETIE_OUT','../outputs'))"),('0.5.1','0.5.2'),("CFBundleVersion='1'","CFBundleVersion='2'")])
edit('README-trial.md',[('0.5.1','0.5.2'),('## 第一次测试','''## 本版修正

修正 Windows 精简声明中的 NSObject 实例头布局。启动时直接将网页视图传入初始化方法，通过 WKScriptMessage.webView 返回目录结果。构建脚本校验对象字段偏移、启动方法以及资源包结构。已完成 Windows 交叉编译和模拟测试，仍需在设备上确认启动结果。

## 第一次测试''')])
edit('build.py',[("sys.path.insert(0,str(wd/'iosbuild'))", "toolkit=Path(os.environ.get('TIETIE_TOOLS',str(wd/'iosbuild')))\n(wd/'stub').mkdir(exist_ok=True)\nsys.path.insert(0,str(toolkit))"),("zig=wd/'iosbuild/ziglang/zig.exe'","zig=toolkit/'ziglang/zig.exe'")])
edit('device.cjs',[("__dirname+'/browsers'","__dirname+'/../browsers'")])
