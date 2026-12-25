"""Native art verification: actual VRAM and OAM rendering with unobstructed Back."""
from pathlib import Path
import hashlib, subprocess, tempfile
from unittest.mock import patch as mock_patch
p=Path(__file__).with_name('check_v11.py');scope={'__file__':str(p.resolve())}
exec(compile(p.read_text().split("one={'Cave Noire.gb'")[0],str(p),'exec'),scope)
capture=scope['capture'];check=scope['check_world'];R=scope['R'];A=scope['A'];UP=scope['UP'];LEFT=scope['LEFT'];RIGHT=scope['RIGHT'];DOWN=scope['DOWN'];Image=scope['Image'];rom=scope['rom'];lab=scope['lab'];OFFSET=scope['OFFSET']
# Rebuild original signed V10 source from this repository's Git history
# with the same lawfully supplied stock file. Never require old private
# binaries or a neighboring checkout; no proprietary bytes tracked.
import patch as builder
V10_COMMIT = "7cefb11d1351dda768b6a819cf809b31b9d4eabf"
with tempfile.TemporaryDirectory(prefix="v10-source-", dir=R/"private") as tmp:
    baseline = Path(tmp)
    (baseline/"src").mkdir()
    source = subprocess.check_output(["git","-C",str(R),"show",V10_COMMIT+":src/browser.asm"])
    (baseline/"src/browser.asm").write_bytes(source)
    with mock_patch.object(builder,"ROOT",baseline):
        v10 = builder.build(scope["stock"])[0]
assert hashlib.sha256(v10).hexdigest()=="2c909cee4cc164532cf3acbbea762f2f0d24b045ac2b33e84dcb1b5279627573"
assert len(v10)==len(rom)
start=OFFSET(lab['arrow_art']);diff=[i for i,(a,b) in enumerate(zip(v10,rom)) if a!=b];assert len(diff)==29 and all(start<=i<start+48 for i in diff)
(R/"private/preview").mkdir(mode=0o700,parents=True,exist_ok=True)
print('PASS V10 to V11 art-only binary diff',len(diff),'bytes, all 3 tiles only')
# Empty child with the avatar clearly away from the return portal, followed
# by actually approaching it with visible selection and actor overlap.
c=check(capture({'Empty':{}},[UP]*20+[0,A,0]+[LEFT]*20+[0]),'unoccupied Back art')
assert c.hist[-1]['depth']==1 and c.hist[-1]['near']==255 and c.hist[-1]['x']<40
c.wait(20000);img=c.picture();img.resize((640,576),Image.Resampling.NEAREST).save(R/'private/preview/v11-back-unoccupied-4x.png')
# All 3x3 tiles use the same native BG palette and bank. The center tile's
# border glass matches the adjacent native blue glass, with no tan inset.
assert c.hist[-1]['attrs'][13*32+8+33]==9
palette=c.pal[0]
def rgb(v):
 n=palette[8+v*2]|palette[9+v*2]<<8
 return tuple(((n>>s)&31)*255//31 for s in (0,5,10))
assert img.getpixel((72,112))==rgb(2) and img.getpixel((79,119))==rgb(2)
assert img.getpixel((72,119))==rgb(2) and img.getpixel((79,112))==rgb(2)
assert all(img.getpixel((71,y))==rgb(2) and img.getpixel((80,y))==rgb(2) for y in range(112,120))
# Center glyph contains the dark return and warm highlight, not a filled tan box.
assert set(img.crop((72,112,80,120)).getdata())=={rgb(1),rgb(2),rgb(3)}
print('PASS actual portal center shares adjacent glass; no square inset; clean native 3-color glyph')
# same room, actual arrow-facing return, sprite and brackets visible.
f=check(capture({'Empty':{}},[UP]*20+[0,A,0]+[DOWN]*3+[0]),'Back selected with avatar overlap')
assert f.hist[-1]['near']==254 and f.hist[-1]['title']==['Back']
f.wait(20000);f.picture().resize((640,576),Image.Resampling.NEAREST).save(R/'private/preview/v11-back-selected-4x.png')
# Arrow phases unchanged shape and slower timing; teal center is darker than warm edge.
a=check(capture({f'Game{i:02d}.gb':b'' for i in range(15)},[0]*16),'native thicker arrow with darker spine')
a.wait(20000);arrow=a.picture();arrow.resize((640,576),Image.Resampling.NEAREST).save(R/'private/preview/v11-arrow-4x.png')
assert set(arrow.crop((152,64,160,72)).getdata())=={rgb(0),rgb(2),rgb(3)}
assert sum(rgb(2))<sum(rgb(3))<sum(rgb(0))
print('PASS actual arrow pixels use darker teal spine, warm edges, unchanged floor')
