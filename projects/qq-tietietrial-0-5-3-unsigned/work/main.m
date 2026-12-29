#if __has_include(<UIKit/UIKit.h>)
#import <UIKit/UIKit.h>
#import <WebKit/WebKit.h>
#else
#import "PublicAPI.h"
#endif

// Local files only. Transfers are initiated by a tap in the bundled page.
static BOOL isType(NSURL *url, NSString *type) {
    NSDictionary *a = [[NSFileManager defaultManager] attributesOfItemAtPath:url.path error:0];
    return [a[NSFileType] isEqual:type];
}
static NSArray *contents(NSURL *dir) {
    if (!isType(dir, NSFileTypeDirectory)) return nil;
    return [[NSFileManager defaultManager] contentsOfDirectoryAtURL:dir includingPropertiesForKeys:nil options:NSDirectoryEnumerationSkipsHiddenFiles error:0];
}
static NSDictionary *formats(void) {
    return @{@"png":@"image/png",@"gif":@"image/gif",@"jpeg":@"image/jpeg",@"jpg":@"image/jpeg",@"webp":@"image/webp"};
}
static NSString *pasteType(NSURL *file) {
    NSDictionary *types = @{@"png":@"public.png", @"gif":@"com.compuserve.gif",
        @"jpg":@"public.jpeg", @"jpeg":@"public.jpeg", @"webp":@"org.webmproject.webp"};
    return types[file.lastPathComponent.pathExtension.lowercaseString];
}
// Only generated scan IDs and native status constants are passed here.
static void report(WKWebView *web, NSString *key, NSString *status) {
    NSString *js=[NSString stringWithFormat:@"transferResult('%@','%@')",key,status];
    [web evaluateJavaScript:js completionHandler:nil];
}
// Never assume a zero-length NSObject prefix on arm64. Verify the generated
// field offsets separately after linking as part of build.py.
_Static_assert(sizeof(void *) == 8, "This test app requires arm64");
@interface LocalLibrary : NSObject <WKURLSchemeHandler,WKScriptMessageHandler>
@property(strong) NSURL *root;
@property(strong) NSMutableDictionary *files;
@property NSUInteger nextID;
- (void)startInWebView:(WKWebView *)web;
@end
@implementation LocalLibrary
- (void)startInWebView:(WKWebView *)web {
    NSFileManager *fm = [NSFileManager defaultManager];
    NSURL *docs = [fm URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
    self.root = [docs URLByAppendingPathComponent:@"CustomFace" isDirectory:YES];
    if (![fm fileExistsAtPath:self.root.path isDirectory:0]) {
        NSURL *samples = [[NSBundle mainBundle] URLForResource:@"Examples" withExtension:nil];
        if (!samples || ![fm copyItemAtURL:samples toURL:self.root error:0])
            [fm createDirectoryAtURL:self.root withIntermediateDirectories:YES attributes:nil error:0];
    }
    NSURL *page = [[NSBundle mainBundle] URLForResource:@"Trial" withExtension:@"html"];
    NSString *html = [NSString stringWithContentsOfURL:page encoding:NSUTF8StringEncoding error:0];
    [web loadHTMLString:html baseURL:nil];
}
- (NSURL *)checkedFile:(NSString *)key {
    NSURL *file=self.files[key];
    if (!file || !isType(self.root,NSFileTypeDirectory) ||
        !isType(file.URLByDeletingLastPathComponent,NSFileTypeDirectory) ||
        !isType(file,NSFileTypeRegular)) return nil;
    return file;
}
- (void)transfer:(NSDictionary *)request web:(WKWebView *)web {
    NSString *key=request[@"id"];
    if (![key isKindOfClass:[NSString class]] || !self.files[key]) {
        report(web,@"",@"missing"); return;
    }
    NSURL *file=[self checkedFile:key];
    if (!file) { report(web,key,@"missing"); return; }
    if ([request[@"action"] isEqual:@"copy"]) {
        NSString *type=pasteType(file);
        NSData *bytes=[NSData dataWithContentsOfURL:file];
        if (!type || !bytes.length) { report(web,key,@"missing"); return; }
        UIPasteboard *board=[UIPasteboard generalPasteboard];
        NSInteger before=board.changeCount;
        [board setItems:@[@{type:bytes}] options:@{UIPasteboardOptionLocalOnly:@(YES)}];
        report(web,key,board.changeCount!=before ? @"copied" : @"copyError");
    } else if ([request[@"action"] isEqual:@"share"]) {
        UIViewController *host=web.window.rootViewController;
        if (!host || host.presentedViewController) { report(web,key,@"busy"); return; }
        UIActivityViewController *sheet=[[UIActivityViewController alloc] initWithActivityItems:@[file] applicationActivities:nil];
        UIPopoverPresentationController *anchor=sheet.popoverPresentationController;
        if (anchor) {
            CGRect bounds=web.bounds;
            anchor.sourceView=web;
            anchor.sourceRect=(CGRect){{bounds.size.width*0.5,bounds.size.height-62},{1,1}};
        }
        sheet.completionWithItemsHandler=^(NSString *activity, BOOL done, NSArray *items, NSError *error){
            report(web,key,error ? @"shareError" : (done ? @"completed" : @"cancelled"));
        };
        [host presentViewController:sheet animated:YES completion:nil];
    }
}
- (void)userContentController:(WKUserContentController *)controller didReceiveScriptMessage:(WKScriptMessage *)message {
    if (![message.frameInfo isMainFrame]) return;
    if ([message.body isKindOfClass:[NSDictionary class]]) {
        [self transfer:message.body web:message.webView]; return;
    }
    if (![message.body isKindOfClass:[NSString class]]) return;
    NSUserDefaults *prefs = [NSUserDefaults standardUserDefaults];
    if (![message.body isEqual:@"scan"]) {
        [prefs setObject:message.body forKey:@"recent.files"];
        return;
    }
    NSMutableArray *rows = [NSMutableArray new];
    self.files = [NSMutableDictionary new];
    NSArray *dirs = contents(self.root);
    NSDictionary *mime = formats();
    for (NSUInteger i=0; i<dirs.count; i++) {
        NSURL *dir=dirs[i];
        NSArray *list=contents(dir);
        for (NSUInteger j=0;j<list.count;j++) {
            @autoreleasepool {
                NSURL *file=list[j];
                if (!mime[file.lastPathComponent.pathExtension.lowercaseString] || !isType(file, NSFileTypeRegular)) continue;
                self.nextID = self.nextID + 1;
                NSString *key=[NSString stringWithFormat:@"s%lu",(unsigned long)self.nextID];
                self.files[key]=file;
                [rows addObject:@{@"id":key,@"pack":dir.lastPathComponent,@"name":file.lastPathComponent}];
            }
        }
    }
    NSData *data=[NSJSONSerialization dataWithJSONObject:@{@"rows":rows,@"recent":[prefs stringForKey:@"recent.files"] ?: @"[]"} options:0 error:0];
    if (data) {
        NSString *call=[NSString stringWithFormat:@"readLibrary('%@')",[data base64EncodedStringWithOptions:0]];
        [message.webView evaluateJavaScript:call completionHandler:nil];
    }
}
- (void)webView:(WKWebView *)web startURLSchemeTask:(id<WKURLSchemeTask>)task {
    NSURL *url=task.request.URL;
    NSURL *file=[self checkedFile:url.lastPathComponent];
    NSData *data=([url.host isEqualToString:@"image"] && file) ? [NSData dataWithContentsOfURL:file] : nil;
    if (!data.length) { [task didFailWithError:[NSError errorWithDomain:@"TieTieTrial" code:1 userInfo:nil]]; return; }
    NSString *mime=formats()[file.lastPathComponent.pathExtension.lowercaseString];
    NSURLResponse *response=[[NSURLResponse alloc] initWithURL:url MIMEType:mime expectedContentLength:(NSInteger)data.length textEncodingName:nil];
    [task didReceiveResponse:response]; [task didReceiveData:data]; [task didFinish];
}
- (void)webView:(WKWebView *)view stopURLSchemeTask:(id<WKURLSchemeTask>)task {}
@end

@interface TrialController : UIViewController <WKNavigationDelegate>
@property(strong) WKWebView *browser;
@property(strong) LocalLibrary *library;
@end
@implementation TrialController
- (void)viewDidLoad {
    [super viewDidLoad];
    self.view.backgroundColor=[UIColor systemBackgroundColor];
    self.library=[LocalLibrary new];
    WKWebViewConfiguration *config=[WKWebViewConfiguration new];
    [config setURLSchemeHandler:self.library forURLScheme:@"tietie"];
    [config.userContentController addScriptMessageHandler:self.library name:@"library"];
    self.browser=[[WKWebView alloc] initWithFrame:self.view.bounds configuration:config];
    self.browser.navigationDelegate=self;
    [self.browser.scrollView setScrollEnabled:NO];
    [self.view addSubview:self.browser];
    [self.library startInWebView:self.browser];
}
- (void)viewDidLayoutSubviews {
    [super viewDidLayoutSubviews];
    UIEdgeInsets s=self.view.safeAreaInsets;
    CGRect b=self.view.bounds;
    self.browser.frame=(CGRect){{s.left,s.top},{b.size.width-s.left-s.right,b.size.height-s.top-s.bottom}};
}
- (void)webViewWebContentProcessDidTerminate:(WKWebView *)view { [self.library startInWebView:view]; }
@end
@interface TrialDelegate : UIResponder <UIApplicationDelegate>
@property(strong,nonatomic) UIWindow *window;
@end
@implementation TrialDelegate
- (BOOL)application:(UIApplication *)application didFinishLaunchingWithOptions:(NSDictionary *)launchOptions {
    self.window=[[UIWindow alloc] initWithFrame:[UIScreen mainScreen].bounds];
    self.window.rootViewController=[TrialController new];
    [self.window makeKeyAndVisible];
    return YES;
}
@end
int main(int argc,char *argv[]) {
    @autoreleasepool { return UIApplicationMain(argc,argv,nil,@"TrialDelegate"); }
}

