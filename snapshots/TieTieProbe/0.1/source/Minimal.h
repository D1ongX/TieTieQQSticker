// Only declarations used by the Windows cross-build. On Xcode use UIKit.
typedef _Bool BOOL;
typedef unsigned long NSUInteger;
typedef long NSInteger;
typedef struct { double x,y; } CGPoint;
typedef struct { double width,height; } CGSize;
typedef struct { CGPoint origin; CGSize size; } CGRect;
typedef struct { double top,left,bottom,right; } UIEdgeInsets;
#define nil ((id)0)
#define NO ((BOOL)0)
#define YES ((BOOL)1)
#define UIControlEventTouchUpInside (1UL<<6)
#define UIControlStateNormal 0
#define UIControlStateHighlighted 1
#define UIAlertControllerStyleAlert 1
#define UIAlertActionStyleDefault 0
#define UIAlertActionStyleCancel 1
#define UIAlertActionStyleDestructive 2
#define UIViewAutoresizingFlexibleLeftMargin 1
#define UIViewAutoresizingFlexibleWidth 2
#define UIViewAutoresizingFlexibleHeight 16
#define UIApplicationStateActive 0
#define UISceneActivationStateForegroundActive 0
#define NSJSONWritingPrettyPrinted 1
#define NSTextAlignmentCenter 1
@class NSString,NSArray,NSDictionary,NSData,NSURL,NSError,UIWindow,UIViewController,UIColor,NSSet,NSNotification,NSTimer,UIEvent,UIGestureRecognizer;
__attribute__((objc_root_class)) @interface NSObject { @private Class isa; }
+(instancetype)new;
+(instancetype)alloc;
+(Class)class;
-(instancetype)init;
-(BOOL)isKindOfClass:(Class)type;
-(BOOL)isEqual:(id)other;
@end
@interface NSString:NSObject
+(instancetype)stringWithFormat:(NSString*)fmt,...;
-(BOOL)isEqualToString:(NSString*)s;
@end
@interface NSNumber:NSObject
-(double)doubleValue;
+(instancetype)numberWithBool:(BOOL)v;
+(instancetype)numberWithInt:(int)v;
+(instancetype)numberWithInteger:(NSInteger)v;
+(instancetype)numberWithUnsignedInteger:(NSUInteger)v;
+(instancetype)numberWithLong:(long)v;
@end
@interface NSArray:NSObject
+(instancetype)arrayWithObjects:(const id[])objects count:(NSUInteger)n;
-(id)objectAtIndexedSubscript:(NSUInteger)i;
@property(readonly) NSUInteger count;
@property(readonly) id lastObject;
@end
@interface NSSet:NSObject
@property(readonly) NSArray *allObjects;
@end
@interface NSMutableArray:NSArray
-(void)addObject:(id)x;
-(void)removeObjectAtIndex:(NSUInteger)i;
-(void)removeAllObjects;
@end
@interface NSDictionary:NSObject
+(instancetype)dictionaryWithObjects:(const id[])objects forKeys:(const id[])keys count:(NSUInteger)n;
-(id)objectForKeyedSubscript:(id)key;
@end
@interface NSBundle:NSObject
+(instancetype)mainBundle;
@property(readonly) NSString *bundleIdentifier;
-(id)objectForInfoDictionaryKey:(NSString *)key;
@end
@interface NSOperationQueue:NSObject
+(instancetype)mainQueue;
-(void)addOperationWithBlock:(void (^)(void))block;
@end
@interface NSProcessInfo:NSObject
+(instancetype)processInfo;
@property(readonly) double systemUptime;
@end
@interface NSNotificationCenter:NSObject
+(instancetype)defaultCenter;
-(void)addObserver:(id)obj selector:(SEL)sel name:(NSString*)name object:(id)sender;
@end
@interface NSTimer:NSObject
+(NSTimer*)scheduledTimerWithTimeInterval:(double)t repeats:(BOOL)r block:(void (^)(NSTimer*))block;
-(void)invalidate;
@end
@interface NSURL:NSObject
-(NSURL*)URLByAppendingPathComponent:(NSString*)s;
@end
@interface NSFileManager:NSObject
+(instancetype)defaultManager;
@property(readonly) NSURL *temporaryDirectory;
@end
@interface NSData:NSObject
-(BOOL)writeToURL:(NSURL*)url atomically:(BOOL)flag;
@end
@interface NSJSONSerialization:NSObject
+(NSData*)dataWithJSONObject:(id)o options:(NSUInteger)opt error:(NSError**)err;
@end
@interface UIColor:NSObject
+(instancetype)whiteColor;
+(instancetype)systemBlueColor;
+(instancetype)systemOrangeColor;
+(instancetype)systemRedColor;
+(instancetype)colorWithWhite:(double)v alpha:(double)a;
@end
@interface UIResponder:NSObject @end
@interface UIView:UIResponder
@property(readonly) UIWindow *window;
@property(readonly) NSArray *subviews;
@property(readonly) UIView *superview;
@property(readonly) CGRect bounds;
@property(readonly) UIEdgeInsets safeAreaInsets;
@property CGRect frame;
@property(getter=isHidden) BOOL hidden;
@property double alpha;
@property NSUInteger autoresizingMask;
@property(strong) UIColor *backgroundColor;
@property(getter=isUserInteractionEnabled) BOOL userInteractionEnabled;
-(void)addSubview:(UIView*)v;
-(void)removeFromSuperview;
-(void)bringSubviewToFront:(UIView*)v;
-(instancetype)initWithFrame:(CGRect)r;
-(void)addGestureRecognizer:(UIGestureRecognizer*)g;
-(UIView*)hitTest:(CGPoint)p withEvent:(UIEvent*)event;
-(CGRect)convertRect:(CGRect)r toView:(UIView*)v;
@end
@interface UIControl:UIView
@property(getter=isSelected) BOOL selected;
-(void)addTarget:(id)t action:(SEL)a forControlEvents:(NSUInteger)events;
@end
@interface UIButton:UIControl
-(void)setTitle:(NSString*)s forState:(NSUInteger)state;
-(void)setTitleColor:(UIColor*)c forState:(NSUInteger)state;
@end
@interface UILabel:UIView
@property(copy) NSString *text;
@property NSInteger textAlignment;
@property NSInteger numberOfLines;
@property(strong) UIColor *textColor;
@end
@interface UIScrollView:UIView @end
@interface UICollectionView:UIScrollView @end
@interface UITableView:UIScrollView @end
@interface UIGestureRecognizer:NSObject
-(instancetype)initWithTarget:(id)t action:(SEL)a;
-(CGPoint)locationInView:(UIView*)view;
@end
@interface UITapGestureRecognizer:UIGestureRecognizer @end
@interface UIViewController:UIResponder
@property(readonly) UIViewController *presentedViewController;
@property(readonly,getter=isBeingDismissed) BOOL beingDismissed;
-(void)presentViewController:(UIViewController*)vc animated:(BOOL)b completion:(void (^)(void))completion;
@end
@interface UIImagePickerController:UIViewController @end
@interface UIWindow:UIView
@property(readonly) UIViewController *rootViewController;
@property(readonly,getter=isKeyWindow) BOOL keyWindow;
@property double windowLevel;
@end
@interface UIWindowScene:NSObject
@property(readonly) NSInteger activationState;
@property(readonly) UIWindow *keyWindow;
@end
@interface UIApplication:UIResponder
+(instancetype)sharedApplication;
@property(readonly) NSSet *connectedScenes;
@property(readonly) UIWindow *keyWindow;
@property(readonly) NSInteger applicationState;
@end
@interface UIAlertAction:NSObject
+(instancetype)actionWithTitle:(NSString*)title style:(NSInteger)s handler:(void (^)(UIAlertAction*))block;
@end
@interface UIAlertController:UIViewController
+(instancetype)alertControllerWithTitle:(NSString*)t message:(NSString*)m preferredStyle:(NSInteger)s;
-(void)addAction:(UIAlertAction*)action;
@end
@interface UIDocumentPickerViewController:UIViewController
-(instancetype)initForExportingURLs:(NSArray*)urls asCopy:(BOOL)copy;
@end
extern NSString *const UIApplicationDidBecomeActiveNotification;
extern NSString *const UIApplicationWillResignActiveNotification;
extern NSString *const UIWindowDidBecomeKeyNotification;

