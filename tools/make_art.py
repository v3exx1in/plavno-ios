import math,sys
from PIL import Image,ImageDraw
R=sys.argv[1]+'/'
def waves(cx,cy,w,h):
    out=[]
    for k in range(3):
        y0=cy+(k-1)*h*0.36; top=[];bot=[]
        for i in range(61):
            u=i/60; x=cx-w/2+w*u; y=y0+math.sin(u*2*math.pi)*h*0.11; e=h*0.085*min(1,math.sqrt(max(0,1-(2*u-1)**8)))
            top.append((x,y-e)); bot.append((x,y+e))
        out.append(top+bot[::-1])
    return out
A=[255,215,165]
W=waves(512,512,430,400)
paths=''.join('        <path d="M%sZ" fill="#FFFFFF" fill-opacity="%.2f"></path>\n'%(' L'.join('%.2f,%.2f'%p for p in w),a/255) for w,a in zip(W,A))
open(R+'Telegram/Telegram-iOS/Telegram.icon/Assets/Plane.svg','w',newline='\n').write('<?xml version="1.0" encoding="UTF-8"?>\n<svg width="1024px" height="1024px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg">\n    <title>Waves</title>\n    <g stroke="none" fill="none" fill-rule="nonzero">\n'+paths+'    </g>\n</svg>\n')
def draw(size,bg,sx,sy,frac):
    s=4; im=Image.new('RGBA',(size[0]*s,size[1]*s),bg)
    for w,a in zip(waves(size[0]*s/2,size[1]*s/2,size[0]*s*sx,size[1]*s*sy),A):
        l=Image.new('RGBA',im.size,(255,255,255,0)); ImageDraw.Draw(l).polygon(w,fill=(255,255,255,a)); im=Image.alpha_composite(im,l)
    return im.resize(size,Image.LANCZOS)
draw((164,148),(255,255,255,0),0.86,0.86,1).save(R+'submodules/RMIntro/Sources/platform/ios/Resources/telegram_plane1@2x.png')
import glob
for f in glob.glob(R+'Telegram/Telegram-iOS/BlueIcon.alticon/*.png')+glob.glob(R+'Telegram/Telegram-iOS/AppIcons.xcassets/BlueIcon.appiconset/*.png')+glob.glob(R+'Telegram/Telegram-iOS/IconDefault*.png'):
    n=Image.open(f).size; draw(n,(36,150,237,255),0.62,0.56,1).convert('RGB').save(f)
