import Foundation
import AppKit
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let space = CGColorSpace(name:CGColorSpace.sRGB)!
func rgb(_ r:CGFloat,_ g:CGFloat,_ b:CGFloat,_ a:CGFloat=1)->CGColor { CGColor(red:r,green:g,blue:b,alpha:a) }
func path(_ rect:CGRect,_ radius:CGFloat)->CGPath {CGPath(roundedRect:rect,cornerWidth:radius,cornerHeight:radius,transform:nil)}
func fill(_ c:CGContext,_ rect:CGRect,_ radius:CGFloat,_ color:CGColor){
    c.addPath(path(rect,radius));c.setFillColor(color);c.fillPath()
}
func outline(_ c:CGContext,_ rect:CGRect,_ radius:CGFloat,_ color:CGColor,_ width:CGFloat){
    c.addPath(path(rect,radius));c.setStrokeColor(color);c.setLineWidth(width);c.strokePath()
}
func gradient(_ c:CGContext,_ rect:CGRect,_ colors:[CGColor],_ a:CGPoint,_ b:CGPoint){
    c.saveGState();c.clip(to:rect)
    let g=CGGradient(colorsSpace:space,colors:colors as CFArray,locations:nil)!
    c.drawLinearGradient(g,start:a,end:b,options:[.drawsBeforeStartLocation,.drawsAfterEndLocation]);c.restoreGState()
}
func glow(_ c:CGContext,_ center:CGPoint,_ radius:CGFloat,_ color:CGColor){
    let clear = color.copy(alpha:0)!
    let grad=CGGradient(colorsSpace:space,colors:[color,clear] as CFArray,locations:[0,1])!
    c.drawRadialGradient(grad,startCenter:center,startRadius:0,endCenter:center,endRadius:radius,options:[.drawsBeforeStartLocation,.drawsAfterEndLocation])
}
func backdrop(_ c:CGContext,_ rect:CGRect,night:Bool=false){
    gradient(c,rect,[rgb(0.96,0.976,0.988),rgb(0.86,0.904,0.957)],
             CGPoint(x:0,y:rect.maxY),CGPoint(x:rect.maxX,y:0))
    glow(c,CGPoint(x:rect.width*0.88,y:rect.height*0.84),rect.width*0.65,rgb(1,1,1,0.70))
    glow(c,CGPoint(x:rect.width*0.08,y:rect.height*0.2),rect.width*0.66,rgb(0.68,0.81,0.98,0.40))
    glow(c,CGPoint(x:rect.width*0.9,y:rect.height*0.3),rect.width*0.55,rgb(0.85,0.80,0.98,0.20))
}
func screenWallpaper(_ c:CGContext,_ r:CGRect){
    c.saveGState();c.addPath(path(r,24));c.clip()
    gradient(c,r,[rgb(0.78,0.87,0.98),rgb(0.90,0.94,0.99),rgb(0.79,0.80,0.94)],CGPoint(x:r.minX,y:r.maxY),CGPoint(x:r.maxX,y:r.minY))
    glow(c,CGPoint(x:r.midX+r.width*0.28,y:r.maxY-100),r.width*0.68,rgb(1,1,1,0.55))
    glow(c,CGPoint(x:r.minX+80,y:r.minY+50),r.width*0.6,rgb(0.50,0.72,0.96,0.5))
    // Subtle continuous curved wallpaper panels, not a fake application UI.
    let wave=CGMutablePath()
    wave.move(to:CGPoint(x:r.minX-30,y:r.minY-10));wave.addCurve(to:CGPoint(x:r.maxX+25,y:r.midY+60),control1:CGPoint(x:r.midX-r.width*0.23,y:r.maxY*0.86),control2:CGPoint(x:r.midX+r.width*0.46,y:r.minY+10))
    wave.addLine(to:CGPoint(x:r.maxX+25,y:r.minY-10));wave.closeSubpath()
    c.addPath(wave);c.setFillColor(rgb(0.51,0.68,0.89,0.16));c.fillPath()
    c.restoreGState()
}
func nativeWindow(_ c:CGContext,_ image:CGImage,_ r:CGRect){
    c.saveGState()
    // Actual screenshot alpha is preserved. A matching rounded clip prevents any
    // accidental opaque corners while the window sits naturally over its background.
    c.setShadow(offset:CGSize(width:0,height:-22),blur:48,color:rgb(0.10,0.19,0.34,0.27))
    fill(c,r,28,rgb(0.96,0.97,0.985))
    c.restoreGState()
    c.saveGState();c.addPath(path(r,28));c.clip()
    c.interpolationQuality = .high
    c.draw(image,in:r)
    c.restoreGState()
    outline(c,r.insetBy(dx:0.5,dy:0.5),27.5,rgb(0.12,0.20,0.32,0.12),1)
}
func aspectFit(_ image:CGImage,_ rect:CGRect,_ maxScale:CGFloat=1)->CGRect {
    let w=CGFloat(image.width),h=CGFloat(image.height),s=min(rect.width/w,rect.height/h,maxScale)
    return CGRect(x:rect.midX-w*s/2,y:rect.midY-h*s/2,width:w*s,height:h*s)
}
func compose(_ image:CGImage,style:String,output:URL) {
    let isLaptop = style.hasPrefix("laptop")
    let isHome = style == "laptop-home"
    let w = isLaptop && !isHome ? 2600 : 1800
    let h = isLaptop && !isHome ? 1800 : 1540
    let c=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:0,space:space,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
    let outer=CGRect(x:0,y:0,width:w,height:h)
    backdrop(c,outer)
    if isLaptop {
        if isHome {
            let scale:CGFloat=1800.0/2600.0
            c.translateBy(x:0,y:(1540-1800*scale)/2)
            c.scaleBy(x:scale,y:scale)
        }
        let lid=CGRect(x:154,y:185,width:2292,height:1432)
        c.saveGState();c.setShadow(offset:CGSize(width:0,height:-30),blur:48,color:rgb(0.08,0.13,0.24,0.30));fill(c,lid,42,rgb(0.15,0.18,0.23));c.restoreGState()
        fill(c,lid,42,rgb(0.14,0.17,0.22));outline(c,lid.insetBy(dx:2,dy:2),40,rgb(0.49,0.55,0.61),3)
        let panel=lid.insetBy(dx:12,dy:12)
        fill(c,panel,32,rgb(0.045,0.055,0.072))
        let screen=CGRect(x:lid.minX+37,y:lid.minY+45,width:lid.width-74,height:lid.height-80)
        screenWallpaper(c,screen)
        let imageRect=aspectFit(image,screen.insetBy(dx:32,dy:24))
        nativeWindow(c,image,imageRect)
        // Webcam centered at the top, contained entirely in the bezel.
        fill(c,CGRect(x:lid.midX-4,y:lid.maxY-20,width:8,height:8),4,rgb(0.28,0.34,0.40))
        // Geometric front edge and hinge of a graphite laptop shell.
        let base=CGMutablePath();base.move(to:CGPoint(x:63,y:191));base.addLine(to:CGPoint(x:2537,y:191));base.addLine(to:CGPoint(x:2500,y:157));base.addQuadCurve(to:CGPoint(x:2450,y:143),control:CGPoint(x:2476,y:143));base.addLine(to:CGPoint(x:150,y:143));base.addQuadCurve(to:CGPoint(x:100,y:157),control:CGPoint(x:124,y:143));base.closeSubpath()
        c.saveGState();c.setShadow(offset:CGSize(width:0,height:-22),blur:31,color:rgb(0.12,0.18,0.27,0.27));c.addPath(base);c.setFillColor(rgb(0.24,0.29,0.36));c.fillPath();c.restoreGState()
        c.saveGState();c.addPath(base);c.clip();gradient(c,CGRect(x:0,y:143,width:2600,height:48),[rgb(0.48,0.55,0.63),rgb(0.31,0.37,0.45),rgb(0.12,0.16,0.22)],CGPoint(x:1300,y:191),CGPoint(x:1300,y:143));c.restoreGState()
        outline(c,CGRect(x:1090,y:178,width:420,height:12),6,rgb(0.15,0.20,0.28,0.6),1)
        fill(c,CGRect(x:1090,y:180,width:420,height:11),5,rgb(0.20,0.25,0.33,0.8))
    } else {
        let r=aspectFit(image,outer.insetBy(dx:120,dy:90))
        nativeWindow(c,image,r)
    }
    let result=c.makeImage()!
    let dest=CGImageDestinationCreateWithURL(output as CFURL,UTType.jpeg.identifier as CFString,1,nil)!
    CGImageDestinationAddImage(dest,result,[kCGImageDestinationLossyCompressionQuality:0.94] as CFDictionary)
    guard CGImageDestinationFinalize(dest) else {fatalError("write failed")}
}
let raw = URL(fileURLWithPath:CommandLine.arguments[1])
let out = URL(fileURLWithPath:CommandLine.arguments[2])
let style = CommandLine.arguments[3]
let source=CGImageSourceCreateWithURL(raw as CFURL,nil)!
let image=CGImageSourceCreateImageAtIndex(source,0,nil)!
compose(image,style:style,output:out)
