#!/usr/bin/env python3
"""Print + demo.gif do rádio antigo de cozinha (PIL, offline)."""
import math, os
from PIL import Image, ImageDraw, ImageFont
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def fonte(n):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default()
def cena(fase=0.0):
    im=Image.new("RGB",(960,600),(232,220,196)); d=ImageDraw.Draw(im)
    for y in range(0,600,48): d.line([(0,y),(960,y)],fill=(216,198,168),width=2)
    d.text((480,30),"Jingles",font=fonte(38),fill=(58,42,26),anchor="ma")
    d.text((480,80),"pão quentinho toda manhã ♪",font=fonte(21),fill=(169,50,38),anchor="ma")
    # antena
    d.line([(250,150),(405,66)],fill=(90,61,34),width=6)
    d.ellipse([398,56,420,78],fill=(192,57,43))
    # notas flutuando
    for i in range(5):
        x=640+i*62; y=92+math.sin(fase*2+i*1.3)*12
        d.text((x,y),"♪",font=fonte(40),fill=(46,110,94))
    # caixa do rádio
    d.rounded_rectangle([130,150,830,500],34,fill=(125,86,51),outline=(90,61,34),width=4)
    d.rounded_rectangle([130,150,830,196],34,fill=(154,107,63))
    # grade do alto-falante
    d.ellipse([180,230,420,470],fill=(74,53,32))
    for r in (104,80,56,32):
        d.ellipse([300-r,350-r,300+r,350+r],outline=(46,33,24),width=5)
    for x in range(196,410,18): d.line([(x,238),(x,462)],fill=(61,40,18),width=3)
    # dial
    d.rounded_rectangle([460,230,790,330],16,fill=(46,33,24))
    for i in range(17):
        x=486+i*17.5; h=26 if i%4==0 else 14
        d.line([(x,292),(x,292-h)],fill=(232,200,126),width=3)
    agulha=600+math.sin(fase)*60
    d.line([(agulha,242),(agulha,306)],fill=(231,76,60),width=5)
    d.text((625,302),"FM 88   96   104   108",font=fonte(16),fill=(232,200,126),anchor="ma")
    # botões
    for cx,rot in [(540,"tocar"),(700,"baixar wav")]:
        d.ellipse([cx-42,368,cx+42,452],fill=(201,163,95),outline=(138,106,52),width=4)
        d.line([(cx,376),(cx,404)],fill=(90,61,34),width=6)
        d.text((cx,462),rot,font=fonte(16),fill=(253,243,218),anchor="ma")
    d.text((480,536),"marchinha a 132 bpm · uma nota por sílaba · refrão x2",font=fonte(18),fill=(122,95,66),anchor="ma")
    return im
os.makedirs(os.path.join(RAIZ,"assets"),exist_ok=True)
cena(0.4).save(os.path.join(RAIZ,"assets","print.png"))
frames=[cena(i*0.5) for i in range(14)]
frames[0].save(os.path.join(RAIZ,"assets","demo.gif"),save_all=True,append_images=frames[1:],duration=130,loop=0)
print("assets/print.png e assets/demo.gif gerados")
