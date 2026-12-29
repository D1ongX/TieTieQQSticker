// Minimal interface declarations for building an arm64 iOS test on Windows.
// When the Apple SDK is present, main.m includes UIKit and WebKit directly.
typedef _Bool BOOL;
typedef unsigned long NSUInteger;
typedef long NSInteger;
typedef struct { double x,y; } CGPoint;
typedef struct { double width,height; } CGSize;
typedef struct { CGPoint origin; CGSize size; } CGRect;
typedef struct { double top,left,bottom,right; } UIEdgeInsets;
#define nil ((id)0)
#define YES ((BOOL)1)
#define NO ((BOOL)0)
#define NSUTF8StringEncoding 4
#define NSDocumentDirectory 9
#define NSUserDomainMask 1
#define NSDirectoryEnumerationSkipsHiddenFiles 4
@class NSString, NSArray, NSDictionary, NSData, NSURL, NSError, UIWindow, WKWebView, UIApplication;
__attribute__((objc_root_class)) @interface NSObject { @private Class isa; }
+ (instancetype)new;
+ (instancetype)alloc;
+ (Class)class;
- (BOOL)isKindOfClass:(Class)type;
- (instancetype)init;
- (BOOL)isEqual:(id)other;
@end
@interface NSString : NSObject
+ (instancetype)stringWithContentsOfURL:(NSURL *)url encoding:(NSUInteger)enc error:(NSError **)err;
+ (instancetype)stringWithFormat:(NSString *)format,...;
- (NSString *)stringByAppendingString:(NSString *)other;
- (NSString *)stringByReplacingOccurrencesOfString:(NSString *)str withString:(NSString *)val;
- (BOOL)isEqualToString:(NSString *)other;
@property(readonly) NSString *lowercaseString;
@property(readonly) NSString *pathExtension;
@end
@interface NSArray : NSObject
+ (instancetype)arrayWithObjects:(const id [])objs count:(NSUInteger)count;
- (id)objectAtIndexedSubscript:(NSUInteger)i;
@property(readonly) NSUInteger count;
@property(readonly) id firstObject;
@end
@interface NSMutableArray : NSArray
- (void)addObject:(id)obj;
@end
@interface NSDictionary : NSObject
+ (instancetype)dictionaryWithObjects:(const id [])objects forKeys:(const id [])keys count:(NSUInteger)count;
- (id)objectForKeyedSubscript:(id)key;
@end
@interface NSMutableDictionary : NSDictionary
- (void)setObject:(id)o forKeyedSubscript:(id)key;
@end
@interface NSURL : NSObject
- (NSURL *)URLByAppendingPathComponent:(NSString *)path isDirectory:(BOOL)flag;
@property(readonly) NSString *path;
@property(readonly) NSString *lastPathComponent;
@property(readonly) NSString *host;
@property(readonly) NSURL *URLByDeletingLastPathComponent;
@end
@interface NSBundle : NSObject
+ (NSBundle *)mainBundle;
- (NSURL *)URLForResource:(NSString *)resource withExtension:(NSString *)ext;
@end
@interface NSFileManager : NSObject
+ (NSFileManager *)defaultManager;
- (NSArray *)URLsForDirectory:(NSUInteger)dir inDomains:(NSUInteger)domains;
- (BOOL)fileExistsAtPath:(NSString *)path isDirectory:(BOOL *)isDir;
- (BOOL)createDirectoryAtURL:(NSURL *)url withIntermediateDirectories:(BOOL)flag attributes:(NSDictionary *)attr error:(NSError **)err;
- (BOOL)copyItemAtURL:(NSURL *)a toURL:(NSURL *)b error:(NSError **)err;
- (NSArray *)contentsOfDirectoryAtURL:(NSURL *)dir includingPropertiesForKeys:(NSArray *)keys options:(NSUInteger)opts error:(NSError **)err;
- (NSDictionary *)attributesOfItemAtPath:(NSString *)path error:(NSError **)err;
@end
extern NSString *const NSFileType;
extern NSString *const NSFileTypeDirectory;
extern NSString *const NSFileTypeRegular;
@interface NSUserDefaults : NSObject
+ (NSUserDefaults *)standardUserDefaults;
- (NSString *)stringForKey:(NSString *)key;
- (void)setObject:(id)obj forKey:(NSString *)key;
@end
@interface NSData : NSObject
+ (instancetype)dataWithContentsOfURL:(NSURL *)url;
- (NSString *)base64EncodedStringWithOptions:(NSUInteger)options;
@property(readonly) NSUInteger length;
@end
@interface NSJSONSerialization : NSObject
+ (NSData *)dataWithJSONObject:(id)obj options:(NSUInteger)opt error:(NSError **)err;
@end
@interface NSURLRequest : NSObject
@property(readonly) NSURL *URL;
@end
@interface NSURLResponse : NSObject
- (instancetype)initWithURL:(NSURL *)url MIMEType:(NSString *)mime expectedContentLength:(NSInteger)length textEncodingName:(NSString *)enc;
@end
@interface NSError : NSObject
+ (instancetype)errorWithDomain:(NSString *)domain code:(NSInteger)code userInfo:(NSDictionary *)info;
@end
@interface UIColor : NSObject
+ (UIColor *)systemBackgroundColor;
@end
@interface UIResponder : NSObject @end
@interface UIView : UIResponder
@property(readonly) UIWindow *window;
@property CGRect frame;
@property(readonly) CGRect bounds;
@property(readonly) UIEdgeInsets safeAreaInsets;
@property(strong) UIColor *backgroundColor;
- (void)addSubview:(UIView *)view;
- (instancetype)initWithFrame:(CGRect)frame;
@end
@interface UIPopoverPresentationController : NSObject
@property(strong) UIView *sourceView;
@property CGRect sourceRect;
@end
@interface UIViewController : UIResponder
@property(readonly) UIViewController *presentedViewController;
@property(readonly) UIPopoverPresentationController *popoverPresentationController;
- (void)presentViewController:(UIViewController *)vc animated:(BOOL)animated completion:(void (^)(void))completion;
@property(strong) UIView *view;
- (void)viewDidLoad;
- (void)viewDidLayoutSubviews;
@end
@interface UIActivityViewController : UIViewController
- (instancetype)initWithActivityItems:(NSArray *)items applicationActivities:(NSArray *)activities;
@property(copy) void (^completionWithItemsHandler)(NSString *,BOOL,NSArray *,NSError *);
@end
@interface NSNumber : NSObject
+ (NSNumber *)numberWithBool:(BOOL)value;
@end
extern NSString *const UIPasteboardOptionLocalOnly;
@interface UIPasteboard : NSObject
+ (UIPasteboard *)generalPasteboard;
@property(readonly) NSInteger changeCount;
- (void)setItems:(NSArray *)items options:(NSDictionary *)options;
@end
@interface UIScreen : NSObject
+ (UIScreen *)mainScreen;
@property(readonly) CGRect bounds;
@end
@interface UIWindow : UIView
@property(strong) UIViewController *rootViewController;
- (void)makeKeyAndVisible;
@end
@protocol UIApplicationDelegate @end
extern int UIApplicationMain(int argc,char *argv[],NSString *principal,NSString *delegate);
@protocol WKURLSchemeTask
@property(readonly) NSURLRequest *request;
- (void)didReceiveResponse:(NSURLResponse *)response;
- (void)didReceiveData:(NSData *)data;
- (void)didFinish;
- (void)didFailWithError:(NSError *)error;
@end
@protocol WKURLSchemeHandler @end
@protocol WKScriptMessageHandler @end
@protocol WKNavigationDelegate @end
@interface WKFrameInfo : NSObject
- (BOOL)isMainFrame;
@end
@interface WKScriptMessage : NSObject
@property(readonly,weak) WKWebView *webView;
@property(readonly) id body;
@property(readonly) WKFrameInfo *frameInfo;
@end
@interface WKUserContentController : NSObject
- (void)addScriptMessageHandler:(id<WKScriptMessageHandler>)handler name:(NSString *)name;
@end
@interface WKWebViewConfiguration : NSObject
@property(readonly) WKUserContentController *userContentController;
- (void)setURLSchemeHandler:(id<WKURLSchemeHandler>)handler forURLScheme:(NSString *)scheme;
@end
@interface UIScrollView : UIView
- (void)setScrollEnabled:(BOOL)on;
@end
@interface WKWebView : UIView
@property(weak) id<WKNavigationDelegate> navigationDelegate;
@property(readonly) UIScrollView *scrollView;
- (instancetype)initWithFrame:(CGRect)frame configuration:(WKWebViewConfiguration *)config;
- (id)loadHTMLString:(NSString *)html baseURL:(NSURL *)base;
- (void)evaluateJavaScript:(NSString *)js completionHandler:(void (^)(id,NSError *))callback;
@end

