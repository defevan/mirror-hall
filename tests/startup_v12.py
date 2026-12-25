"""Execute the real OS display stage; test original error UI via simulated return codes.
The cartridge's pre-OS boot ROM, hardware initialization, FAT/save/RTC side effects
are deliberately NOT emulated or changed here. Error inputs are synthetic.
"""
from pathlib import Path
import sys, hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'timing-reference/tools/x7-menu'))
from emulate import Console,Card
from rebuild_reference import rebuild_v11
old,_=rebuild_v11(R)
(R/'private/preview').mkdir(mode=0o700,parents=True,exist_ok=True)
new=(R/'private/test-card/GBCSYS/GBCOS.BIN').read_bytes()
assert hashlib.sha256(old).hexdigest()=='76caf8f3b019100496973f859502ff73429190dc9d4714583a3a3f504c66dc76'
assert [i for i,(a,b) in enumerate(zip(old[:0x8000],new[:0x8000])) if a!=b]==[0xa7d] and old[0xa000:]==new[0xa000:]
assert old[0xa7d:0xa88]==b'OS init...\0' and new[0xa7d]==0
print('PASS one cosmetic byte outside browser overlay; all startup code and palettes exactly V11')
def start(r):
 c=Console(r,Card({}),[],True)
 # Run the real stock display init, palette upload, font load, label render,
 # and VRAM flush until the next instruction invokes real SD/OS init.
 assert c.run(0x0a43,stop=0x0a57,limit=1000000)
 assert c.sp==0xdffd and c.mem[0xff40]==0x91 and c.vbk==0
 assert not c.dropped and not c.writes and not c.reads
 c.wait(20000)
 return c
v11,v12=start(old),start(new)
assert v11.text()[1]=='OS init...' and not any(v12.text())
assert v11.pal==v12.pal
assert v11.vram[0][:0x1800]==v12.vram[0][:0x1800] and v11.vram[1]==v12.vram[1]
img=v12.picture();color=(26*255//31,26*255//31,22*255//31)
assert set(img.getdata())=={color}
assert set(v11.picture().getdata())=={color,(32,57,65)}
v11.picture().resize((640,576),Image.Resampling.NEAREST).save(R/'private/preview/v12-before-4x.png')
img.resize((640,576),Image.Resampling.NEAREST).save(R/'private/preview/v12-blank-init-4x.png')
print('PASS actual startup display before hardware init is blank 160x144 exact floor tan',color,'LCD on; no dropped writes')
# Inject an init result at the original branch, then run the unmodified
# error overlay dispatch and renderer. Assert exact same messages/pixels,
# including FAT error and settings-reset warning. This tests display, not
# actual physical init or SD failure detection.
for error in (1,0x0d,0x35,0xf0):
 a,b=start(old),start(new)
 for c in (a,b):
  c.sp=0xdfff;c.r['e']=error
  c.run(0x0a5a,stop=0x0a64,limit=1000000)
  c.wait(20000)
  assert not c.dropped and not c.writes
 assert a.text()==b.text() and a.picture().tobytes()==b.picture().tobytes()
 assert any('ERROR' in t or 'WARNING' in t for t in b.text())
 if error==0xf0:b.picture().resize((640,576),Image.Resampling.NEAREST).save(R/'private/preview/v12-fat-error-4x.png')
 print('PASS exact unchanged actual stock message and pixels for synthetic init result',hex(error),[x for x in b.text() if x])
