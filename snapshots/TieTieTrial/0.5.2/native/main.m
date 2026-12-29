#if __has_include(<UIKit/UIKit.h>)
#import <UIKit/UIKit.h>
#import <WebKit/WebKit.h>
#else
#import "PublicAPI.h"
#endif

// Standalone test. No shared app group, external files, accounts or networking.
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
- (void)userContentController:(WKUserContentController *)controller didReceiveScriptMessage:(WKScriptMessage *)message {
    if (![message.frameInfo isMainFrame]) return;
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
    NSURL *file=self.files[url.lastPathComponent];
    NSData *data=nil;
    if ([url.host isEqualToString:@"image"] && file && isType(self.root,NSFileTypeDirectory) &&
        isType([self.root URLByAppendingPathComponent:file.URLByDeletingLastPathComponent.lastPathComponent isDirectory:YES],NSFileTypeDirectory) && isType(file,NSFileTypeRegular))
        data=[NSData dataWithContentsOfURL:file];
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

