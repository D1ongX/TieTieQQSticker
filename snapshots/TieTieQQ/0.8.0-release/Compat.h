// Minimal declarations for this Windows cross-build. With the iOS SDK,
// TieTieQQ.m imports the Apple framework headers directly.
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
+ (instancetype)dictionary;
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
@interface NSError : NSObject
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


// Additional declarations for the iOS 16 arm64 target, without an Apple SDK.
#define UIControlEventTouchUpInside (1UL<<6)
#define UIControlEventTouchDown (1UL<<0)
#define UIControlStateNormal 0
#define UIUserInterfaceIdiomPad 1
#define UIAlertControllerStyleAlert 1
#define UIAlertActionStyleDefault 0
#define UIAlertActionStyleCancel 1
#define UIApplicationStateActive 0
#define UISceneActivationStateForegroundActive 0
#define NSDataWritingWithoutOverwriting 2
#define CGFloat double
@class UIGestureRecognizer, UIEvent, NSTimer, NSSet, NSNotification, CALayer, UIImage, UIApplication, NSException;
@interface NSObject (TTCompat)
- (BOOL)respondsToSelector:(SEL)sel;
- (Class)class;
@end
@interface NSString (TTCompat)
- (NSArray *)componentsSeparatedByString:(NSString*)separator;
+ (instancetype)stringWithUTF8String:(const char *)s;
- (BOOL)hasPrefix:(NSString*)prefix;
- (BOOL)containsString:(NSString*)substring;
- (NSString*)stringByAppendingPathComponent:(NSString*)s;
@property(readonly) NSUInteger length;
@end
@interface NSNumber (TTCompat)
+ (instancetype)numberWithUnsignedInteger:(NSUInteger)v;
+ (instancetype)numberWithInteger:(NSInteger)v;
+ (instancetype)numberWithInt:(int)v;
- (NSUInteger)unsignedIntegerValue;
- (unsigned long long)unsignedLongLongValue;
- (double)doubleValue;
@end
@interface NSURL (TTCompat)
+ (instancetype)fileURLWithPath:(NSString *)path isDirectory:(BOOL)isDir;
@property(readonly) NSURL *URLByResolvingSymlinksInPath;
- (BOOL)startAccessingSecurityScopedResource;
- (void)stopAccessingSecurityScopedResource;
@property(readonly,getter=isFileURL) BOOL fileURL;
@end
@interface NSData (TTCompat)
+ (instancetype)dataWithBytes:(const void*)p length:(NSUInteger)n;
- (BOOL)writeToURL:(NSURL*)dst options:(NSUInteger)mode error:(NSError**)error;
@property(readonly) const void *bytes;
@end
@interface NSSet : NSObject
@property(readonly) NSArray *allObjects;
@end
@interface NSBundle (TTCompat)
@property(readonly) NSString *bundleIdentifier;
- (id)objectForInfoDictionaryKey:(NSString*)key;
@end
@interface NSOperationQueue : NSObject
+ (instancetype)mainQueue;
@property NSInteger maxConcurrentOperationCount;
- (void)addOperationWithBlock:(void(^)(void))block;
@end
@interface NSNotificationCenter : NSObject
+ (instancetype)defaultCenter;
- (void)addObserver:(id)obj selector:(SEL)sel name:(NSString*)name object:(id)sender;
@end
@interface NSTimer : NSObject
+ (NSTimer*)scheduledTimerWithTimeInterval:(double)t repeats:(BOOL)r block:(void(^)(NSTimer*))block;
- (void)invalidate;
@end
@interface NSProcessInfo:NSObject
+ (instancetype)processInfo;
@property(readonly) double systemUptime;
@end
@interface NSValue:NSObject
@property(readonly) CGRect CGRectValue;
@end
@interface NSNotification:NSObject
@property(readonly) NSDictionary *userInfo;
@end
extern NSString *const NSFileSize;
extern NSString *const UIApplicationDidBecomeActiveNotification;
extern NSString *const UIApplicationWillResignActiveNotification;
extern NSString *const UIKeyboardWillChangeFrameNotification;
extern NSString *const UIKeyboardFrameEndUserInfoKey;
extern NSString *const UIKeyboardWillHideNotification;
@interface UIResponder (TTCompat)
@property(readonly) UIResponder *nextResponder;
- (BOOL)becomeFirstResponder;
- (BOOL)isFirstResponder;
- (void)paste:(id)sender;
@end
@interface UIColor (TTCompat)
+ (UIColor*)clearColor;
+ (UIColor*)systemBlueColor;
+ (UIColor*)secondarySystemBackgroundColor;
+ (UIColor*)systemGrayColor;
+ (UIColor*)separatorColor;
+ (UIColor*)labelColor;
+ (UIColor*)systemGray3Color;
+ (UIColor*)colorWithWhite:(double)white alpha:(double)alpha;
@end
@interface CALayer:NSObject
@property double cornerRadius;
@property double borderWidth;
@property const void *borderColor;
@property float shadowOpacity;
@property double shadowRadius;
@property CGSize shadowOffset;
@end
@interface UIView (TTCompat)
@property(readonly) CALayer *layer;
@property(readonly) NSArray *subviews;
@property(readonly) UIView *superview;
@property(getter=isHidden) BOOL hidden;
@property double alpha;
@property BOOL clipsToBounds;
@property(getter=isUserInteractionEnabled) BOOL userInteractionEnabled;
@property(copy) NSString *accessibilityLabel;
@property(copy) NSString *accessibilityHint;
@property(strong) UIColor *tintColor;
- (BOOL)endEditing:(BOOL)force;
- (BOOL)isDescendantOfView:(UIView*)v;
- (void)removeFromSuperview;
- (void)bringSubviewToFront:(UIView*)v;
- (void)addGestureRecognizer:(UIGestureRecognizer*)g;
- (UIView*)hitTest:(CGPoint)p withEvent:(UIEvent*)e;
- (CGRect)convertRect:(CGRect)r toView:(UIView*)v;
- (CGRect)convertRect:(CGRect)r fromView:(UIView*)v;
@end
@interface UIImage:NSObject
+ (UIImage*)imageWithData:(NSData*)data scale:(double)scale;
@end
@interface UIImageView:UIView @end
@interface UIDevice:NSObject
+ (UIDevice*)currentDevice;
@property(readonly) NSInteger userInterfaceIdiom;
@end
@interface UIControl:UIView
@property(getter=isEnabled) BOOL enabled;
- (void)addTarget:(id)t action:(SEL)a forControlEvents:(NSUInteger)events;
@end
@interface UIButton:UIControl
- (void)setImage:(UIImage*)image forState:(NSUInteger)s;
- (void)setTitle:(NSString*)name forState:(NSUInteger)s;
- (void)setTitleColor:(UIColor*)color forState:(NSUInteger)s;
@end
@interface UIGestureRecognizer:NSObject
- (instancetype)initWithTarget:(id)t action:(SEL)a;
@property(readonly) NSInteger state;
@end
@interface UIPanGestureRecognizer:UIGestureRecognizer
- (CGPoint)translationInView:(UIView*)view;
- (void)setTranslation:(CGPoint)p inView:(UIView*)view;
@end
@interface UITableView:UIScrollView @end
@interface UICollectionView:UIScrollView @end
@interface UITextView:UIScrollView
@property(getter=isEditable) BOOL editable;
@property(readonly) BOOL hasText;
@end
@interface UIViewController (TTCompat)
@property(readonly) UIViewController *parentViewController;
@property(readonly,getter=isBeingDismissed) BOOL beingDismissed;
@property(readonly,getter=isMovingFromParentViewController) BOOL movingFromParentViewController;
@property(readonly) UIView *viewIfLoaded;
@end
@interface UIWindow (TTCompat)
@property(readonly,getter=isKeyWindow) BOOL keyWindow;
@property(readonly) double windowLevel;
@end
@interface UIWindowScene:NSObject
@property(readonly) NSInteger activationState;
@property(readonly) UIWindow *keyWindow;
@end
@interface UIApplication:UIResponder
+ (instancetype)sharedApplication;
@property(readonly) NSSet *connectedScenes;
@property(readonly) UIWindow *keyWindow;
@property(readonly) NSInteger applicationState;
@end
@protocol UIDocumentPickerDelegate @end
@interface UTType:NSObject
+ (instancetype)typeWithIdentifier:(NSString*)name;
@end
__attribute__((objc_exception)) @interface NSException:NSObject @end
@interface UIDocumentPickerViewController:UIViewController
- (instancetype)initForOpeningContentTypes:(NSArray*)types asCopy:(BOOL)copy;
@property(weak) id<UIDocumentPickerDelegate> delegate;
@property BOOL allowsMultipleSelection;
@end
@interface WKUserContentController (TTCompat)
- (void)removeScriptMessageHandlerForName:(NSString*)name;
@end
@interface WKWebView (TTCompat)
- (void)stopLoading;
@end
@interface UIScrollView (TTCompat)
@property NSInteger contentInsetAdjustmentBehavior;
@end
typedef struct objc_ivar *Ivar;
extern Class NSClassFromString(NSString *name);
extern NSString *NSStringFromClass(Class cls);
extern Ivar class_getInstanceVariable(Class cls,const char*name);
extern id object_getIvar(id obj,Ivar ivar);
extern long ivar_getOffset(Ivar ivar);
extern unsigned long class_getInstanceSize(Class cls);
extern Class class_getSuperclass(Class cls);

@interface NSFileCoordinator:NSObject
- (instancetype)initWithFilePresenter:(id)presenter;
- (void)coordinateReadingItemAtURL:(NSURL*)u options:(NSUInteger)opt error:(NSError**)err byAccessor:(void(^)(NSURL*))reader;
@end
// Foundation and ImageIO declarations for the local library.
#define NSDirectoryEnumerationSkipsSubdirectoryDescendants 1
@interface NSDirectoryEnumerator : NSObject
- (id)nextObject;
@end
@interface NSFileManager (TTLibrary)
- (BOOL)moveItemAtURL:(NSURL*)src toURL:(NSURL*)dst error:(NSError**)err;
- (BOOL)removeItemAtURL:(NSURL*)url error:(NSError**)err;
- (NSDirectoryEnumerator*)enumeratorAtURL:(NSURL*)url includingPropertiesForKeys:(NSArray*)keys options:(NSUInteger)opt errorHandler:(BOOL(^)(NSURL*,NSError*))block;
@end
@interface NSString (TTLibrary)
@property(readonly) NSString *stringByDeletingPathExtension;
- (NSInteger)localizedStandardCompare:(NSString*)other;
@end
@interface NSArray (TTLibrary)
- (NSArray*)sortedArrayUsingSelector:(SEL)sel;
- (BOOL)writeToURL:(NSURL*)file atomically:(BOOL)atomically;
+ (instancetype)arrayWithContentsOfURL:(NSURL*)file;
@end
@interface NSMutableDictionary (TTLibrary)
- (void)removeObjectForKey:(id)key;
@end
@interface NSUserDefaults (TTLibrary)
- (NSArray*)arrayForKey:(NSString*)key;
@end
@interface NSData (TTLibrary)
+ (instancetype)dataWithContentsOfURL:(NSURL*)file options:(NSUInteger)opt error:(NSError**)err;
@end
@interface NSError (TTLibrary)
@property(readonly) NSString *localizedDescription;
@end
@interface NSDate:NSObject
+ (instancetype)date;
@property(readonly) NSString *description;
@end
@interface NSUUID:NSObject
+ (instancetype)UUID;
@property(readonly) NSString *UUIDString;
@end
extern NSString *const NSFileSystemFileNumber;
extern NSString *const NSFileModificationDate;
typedef const void *CGImageSourceRef;
typedef const void *CFDataRef;
extern CGImageSourceRef CGImageSourceCreateWithData(CFDataRef,const void*);
extern NSUInteger CGImageSourceGetCount(CGImageSourceRef);
extern int CGImageSourceGetStatus(CGImageSourceRef);
extern void CFRelease(const void*);
extern NSString *const NSURLIsRegularFileKey;
extern NSString *const NSURLFileSizeKey;
@interface NSURL (TTLibrary)
- (BOOL)getResourceValue:(id*)value forKey:(NSString*)key error:(NSError**)err;
@end
@interface NSDictionary (TTLibrary)
@property(readonly) NSUInteger count;
@end
@interface NSMutableArray (TTLibrary)
- (void)removeAllObjects;
@end

// iOS 16 public UI declarations for the transparent panel and external project link.
extern int sysctlbyname(const char *,void *,unsigned long *,void *,unsigned long);
@interface UIDevice (TTModel)
@property(readonly) NSString *systemVersion;
@property(readonly) NSString *systemName;
@property(readonly) NSString *model;
@end
@interface NSURL (TTExternal)
+ (instancetype)URLWithString:(NSString *)value;
@end
@interface UIApplication (TTExternal)
- (void)openURL:(NSURL *)url options:(NSDictionary *)options completionHandler:(void(^)(BOOL))completion;
@end
@interface UIView (TTGlass)
@property(getter=isOpaque) BOOL opaque;
@end
@interface WKWebView (TTBackground)
@property(copy) UIColor *underPageBackgroundColor;
@end
@interface UIColor (TTPanelColor)
+ (instancetype)colorWithRed:(double)red green:(double)green blue:(double)blue alpha:(double)alpha;
@end
@interface UIVisualEffect : NSObject @end
#define UIBlurEffectStyleLight 1
#define UIBlurEffectStyleDark 2
#define UIViewAnimationCurveLinear 3
#define UIViewAnimatingStateActive 1
@interface UIBlurEffect : UIVisualEffect
+ (instancetype)effectWithStyle:(NSInteger)style;
@end
@interface UIVisualEffectView : UIView
- (instancetype)initWithEffect:(UIVisualEffect *)effect;
@property(copy) UIVisualEffect *effect;
@end
@interface UIViewPropertyAnimator : NSObject
- (instancetype)initWithDuration:(double)duration curve:(NSInteger)curve animations:(void(^)(void))animations;
@property(readonly) NSInteger state;
@property double fractionComplete;
- (void)stopAnimation:(BOOL)withoutFinishing;
@end
