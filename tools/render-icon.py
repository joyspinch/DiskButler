"""Draw DiskButler's helmet at optical sizes. Run from the project root."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageColor

OUT = Path('packaging/icons')
OUT.mkdir(parents=True, exist_ok=True)
S = 8
SIZE = (256*S, 256*S)
INK = '#061443'
WHITE = '#f6ffff'
AQUA = '#43faff'


def draw_icon(side):
    small = side <= 32
    canvas = Image.new('RGBA', SIZE)
    def rect(x,y,w,h,r,c):
        bounds = tuple(a*S for a in (x,y,x+w,y+h))
        if isinstance(c, tuple):
            top, bottom = map(ImageColor.getrgb, c)
            colors = [tuple(round(a+(b-a)*i/(h*S-1)) for a,b in zip(top,bottom)) for i in range(h*S)]
            ribbon = Image.new('RGB', (1,h*S))
            ribbon.putdata(colors)
            mask = Image.new('L',(w*S,h*S))
            ImageDraw.Draw(mask).rounded_rectangle((0,0,w*S-1,h*S-1),r*S,fill=255)
            canvas.paste(ribbon.resize(mask.size), (x*S,y*S),mask)
        else:
            ImageDraw.Draw(canvas).rounded_rectangle(bounds,r*S,fill=c)
    def poly(points,color):
        ImageDraw.Draw(canvas).polygon([(x*S,y*S) for x,y in points],color)
    def star(x,y,r,c):
        poly([(x,y-r),(x+r*.29,y-r*.29),(x+r,y),(x+r*.29,y+r*.29),
              (x,y+r),(x-r*.29,y+r*.29),(x-r,y),(x-r*.29,y-r*.29)],c)

    # The blue tile and the face have different axes, so the tilt reads at 16 px.
    rect(4,4,248,248,59,('#61eaff','#071245'))
    rect(7,7,242,238,56,('#236cff','#101657'))
    if not small:
        rect(11,11,234,229,53,('#367aff','#19178a'))
        star(208,48,22,'#ffc334')
        star(208,46,15,'#fffbd5')
        star(179,33,6,AQUA)
        star(48,190,10,AQUA)
    tile = canvas
    canvas = Image.new('RGBA', SIZE)
    rect(95,44,14,43,7,INK)
    rect(99,42,6,38,3,'#d2edff')
    rect(84,25,36,36,18,INK)
    rect(89,29,26,26,13,AQUA)
    rect(94,32,11,11,6,WHITE)
    rect(31,66,201,155,65,INK)
    rect(37,72,189,140,59,('#faffff','#77b8ff'))
    rect(39,72,185,124,57,WHITE)
    if not small:
        poly([(80,86),(99,77),(141,77),(128,89),(92,96)],'#9fdaff')
        rect(66,91,158,107,47,'#659aff')
    rect(66,95,158,100,45,INK)
    rect(72,101,146,86,40,('#2153a5','#060d35'))
    rect(74,108,142,79,37,('#0b2056','#070e30'))
    for x in (114,178):
        width = 24 if small else 19
        rect(x-width//2,122,width,39,width//2,('#baffff','#06ecff'))
        if not small:
            rect(x-5,124,10,14,5,WHITE)
    if not small:
        ImageDraw.Draw(canvas).arc((134*S,144*S,160*S,169*S),18,162,AQUA,width=5*S)
    # Gold lightning earmuff echoes the punch glove.
    rect(17,105,62,82,29,INK)
    rect(23,111,50,69,23,('#ffed79','#ff8b0a'))
    poly([(46,123),(63,123),(51,141),(64,141),(38,169),(44,149),(32,149)],INK)
    tile.alpha_composite(canvas.rotate(9,Image.Resampling.BICUBIC))
    return tile.resize((side,side),Image.Resampling.LANCZOS)


if __name__ == '__main__':
    sizes = [16,20,24,32,40,48,64,96,128,256]
    icons = {s:draw_icon(s) for s in sizes}
    icons[256].save(OUT/'DiskButler.ico',sizes=[(s,s) for s in sizes],
                    append_images=[icons[s] for s in sizes[:-1]])
    icons[96].save('assets/brand.png',optimize=True)
    master = draw_icon(1024)
    master.save(OUT/'DiskButler.png',optimize=True)
    master.save(OUT/'DiskButler.icns',append_images=[icons[16],icons[32]])
