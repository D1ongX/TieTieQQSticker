// Geometry uses the current window's coordinate space. No device dimensions.
static CGRect overlap(CGRect a,CGRect b){
    double x=high(a.origin.x,b.origin.x),y=high(a.origin.y,b.origin.y);
    return R(x,y,high(0,low(right(a),right(b))-x),high(0,low(bottom(a),bottom(b))-y));
}
static BOOL hasArea(CGRect r){return r.size.width>=1&&r.size.height>=1;}
static CGRect padChatBounds(CGRect safe,CGRect chat,CGRect bar){
    double left=high(chat.origin.x,bar.origin.x),end=low(right(chat),right(bar));
    return overlap(safe,R(left,chat.origin.y,high(0,end-left),chat.size.height));
}
static CGRect padInlineFrame(CGRect bar,CGRect face,CGRect plus){
    if(!hasArea(face)||!hasArea(plus)||__builtin_fabs(midY(face)-midY(plus))>12)return R(0,0,0,0);
    // Leave a 44-point target around both QQ glyphs, even in a stretched item view.
    double left=high(bar.origin.x+2,high(right(face)+3,midX(face)+22));
    double end=low(right(bar)-2,low(plus.origin.x-3,midX(plus)-22));
    double width=low(36,end-left),y=(midY(face)+midY(plus))/2;
    double height=low(38,2*low(y-bar.origin.y,bottom(bar)-y));
    if(width<27||height<28)return R(0,0,0,0);
    return R((left+end-width)/2,y-height/2,width,height);
}
static CGRect padFloatingFrame(CGRect pane,CGRect bar,CGRect face,CGRect plus){
    const double size=38;
    double y=bar.origin.y-size-5;
    if(pane.size.width<size+14||y<pane.origin.y+8)return R(0,0,0,0);
    double x=hasArea(face)?midX(face):(hasArea(plus)?midX(plus)-44:right(pane)-27);
    return R(clamp(x-size/2,pane.origin.x+7,right(pane)-size-7),y,size,size);
}
