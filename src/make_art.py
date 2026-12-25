from PIL import Image,ImageDraw
from pathlib import Path
R=Path(__file__).resolve().parents[1]
# 24x24 mirrors. The centre 8x8 differs, all other 8 tiles shared.
def mirror(room=False):
    im=Image.new('L',(24,24),0);d=ImageDraw.Draw(im)
    d.ellipse((2,20,21,23),fill=1)
    d.polygon([(8,0),(15,0),(18,2),(20,6),(20,16),(18,19),(15,22),(8,22),(5,19),(3,16),(3,6),(5,2)],fill=1)
    d.polygon([(8,1),(15,1),(17,3),(19,6),(19,16),(17,18),(15,21),(8,21),(6,18),(4,16),(4,6),(6,3)],fill=3)
    d.polygon([(8,3),(15,3),(17,6),(17,16),(15,19),(8,19),(6,16),(6,6)],fill=2)
    for x,y in ((5,5),(18,5),(5,17),(18,17)):d.point((x,y),fill=0)
    # Shared frame; centre 8x8 distinguishes mirror's destination.
    if room:
        d.line([(13,8),(10,8),(8,10),(8,13),(10,15),(13,15),(15,13),(15,11),(13,10),(11,11),(11,12)],fill=1)
        d.point((12,12),fill=0)
    else:
        d.line((9,12,12,9),fill=0,width=2);d.line((12,15,15,12),fill=0)
    return im
def tile(im,x,y):
    result=[]
    for j in range(y,y+8):
        a=b=0
        for i in range(x,x+8):
            v=im.getpixel((i,j));a=(a<<1)|(v&1);b=(b<<1)|(v>>1)
        result.extend((a,b))
    return result
floor=Image.new('L',(8,8),0);d=ImageDraw.Draw(floor)
# Quiet stone grain / short seams rather than dark full squares.
d.line((0,0,5,0),fill=3);d.point((0,1),fill=3);d.point((5,6),fill=3)
bracket=Image.new('L',(8,8),0);d=ImageDraw.Draw(bracket)
d.line((4,3,7,3),fill=1);d.line((4,3,4,7),fill=1)
d.line((5,4,7,4),fill=3);d.line((5,4,5,7),fill=3)
normal=mirror();room=mirror(True)
for y in (0,8,16):
 for x in (0,8,16):
  if (x,y)!=(8,8):assert tile(normal,x,y)==tile(room,x,y)
source=Image.open(R/'assets'/'hooded.png').convert('RGB').crop((0,0,16,16))
hero=Image.new('L',(16,16));mapping={(101,255,0):0,(7,24,33):1,(134,192,108):2,(224,248,207):3}
for y in range(16):
    for x in range(16):hero.putpixel((x,y),mapping[source.getpixel((x,y))])
tiles=[tile(floor,0,0)]+[tile(normal,x,y) for y in (0,8,16) for x in (0,8,16)]+[tile(room,8,8)]
tiles += [tile(hero,0,0),tile(hero,0,8),tile(hero,8,0),tile(hero,8,8),tile(bracket,0,0),[0]*16]
text='glyphs:\n'+''.join('    db '+','.join('$%02x'%v for v in t)+'\n' for t in tiles)
(R/'src'/'glyphs.asm').write_text(text)
print('art bytes',len(tiles)*16)

# Actual author frames: alternate front, back+walk, side+walk.
extra=[]
ss=Image.open(R/'assets'/'hooded.png').convert('RGB')
for frame in range(1,6):
    actor=Image.new('L',(16,16))
    for y in range(16):
        for x in range(16):actor.putpixel((x,y),mapping[ss.getpixel((frame*16+x,y))])
    extra.extend(tile(actor,x,y) for x,y in ((0,0),(0,8),(8,0),(8,8)))
for name,arr in [('walk-art1',extra[:16]),('walk-art2',extra[16:])]:
    (R/'src'/(name+'.asm')).write_text(name.replace('-','_')+':\n'+''.join('    db '+','.join('$%02x'%v for v in t)+'\n' for t in arr))

# Rightward chevron; left mirror via CGB horizontal flip. Two phase offsets.
arrows=[]
for xshift in (0,1):
    a=Image.new('L',(8,8),0);d=ImageDraw.Draw(a)
    d.polygon([(1+xshift,1),(3+xshift,1),(6+xshift,4),(3+xshift,7),(1+xshift,7),(4+xshift,4)],fill=3)
    # Middle one-pixel spine in the existing muted teal; warm edges remain soft.
    d.line([(2+xshift,1),(5+xshift,4),(2+xshift,7)],fill=2,width=1)
    arrows.append(tile(a,0,0))
# Seamless mirror glass, original warm return icon (no square inset).
# A clean bold left arrow with a single bright upper edge ties it into
# the warm frame; surrounding glass matches every adjacent tile.
back=Image.new('L',(8,8),2);d=ImageDraw.Draw(back)
d.polygon([(1,3),(4,0),(4,2),(7,2),(7,5),(4,5),(4,7),(1,4)],fill=1)
d.line([(1,3),(4,0)],fill=3)
d.line((5,2,7,2),fill=3)
arrows.append(tile(back,0,0))
(R/'src'/'arrow-art.asm').write_text('arrow_art:\n'+''.join('    db '+','.join('$%02x'%v for v in t)+'\n' for t in arrows))
