"""Actual v14 stock-browser/raw-JOYP timing simulator; synthetic FAT32 only."""
from pathlib import Path
import sys,hashlib,json
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from patch import build,OFFSET
sys.path.insert(0,str(R/'timing-reference/tools/x7-menu'))
from emulate import Console,Card,MOUNT,A,B,DOWN,UP,LEFT,RIGHT,SELECT,START
stock=(R/'private/original/GBCOS.BIN').read_bytes()
rom,lab,regions,diff=build(stock)
assert rom==(R/'private/test-card/GBCSYS/GBCOS.BIN').read_bytes()
assert len(rom)==81920 and lab['glyphs']+272<=0xbc00
assert 0xa4b4<=lab['walk_art1'] and lab['walk_art2']==lab['walk_art1']+256 and lab['walk_art2']+64<=0xa677
assert stock[:0xa7d]==rom[:0xa7d] and rom[0xa7d]==0 and stock[0xa7e:0x1fa4]==rom[0xa7e:0x1fa4] and stock[0x1fac:0x8000]==rom[0x1fac:0x8000] and stock[0xa000:]==rom[0xa000:]
# Action dispatch, directory/scanning/page-index computation, stock entry count,
# save/loader/in-game regions never change.
for a,b in ((0xa000,0xa08a),(0xa297,0xa4b1),(0xa677,0xa67f),(0xa88f,0xa894),(0xa9ba,0xb95d)):
 assert stock[OFFSET(a):OFFSET(b)]==rom[OFFSET(a):OFFSET(b)],(hex(a),hex(b))
assert rom[OFFSET(0xa4b1):OFFSET(0xa4b4)]==bytes.fromhex('c377a6')
assert hashlib.sha256(rom).hexdigest()=='42b4fffb931e1d9171a44f2b9a1a65fac5cb3783ab3276ab29fa0be08ce35422'
try:build(stock[:-1]+bytes([stock[-1]^1]))
except ValueError:pass
else:raise AssertionError('different stock accepted')
print('PASS exact stock hash, fail closed, original stock actions/directory/loader regions byte-identical; exact V14 output hash')
class Done(Exception):pass
class Capture(Console):
 def __init__(self,r,tree,raw,keys=(),initial_index=None,swap=False):
  super().__init__(r,Card(tree),keys,True);self.raw=list(raw);self.trace=[0]*6;self.hist=[];self.lcd_events=[];self.phase=None;self.mask_count=0;self.maskedmap=0;self.tanframes=0;self.nr=0;self.loader=[];self.calls=[];self.dialogs=[];self.initial_index=initial_index;self.swap=swap;self.injected=False;self.stock=r==stock
 def write(self,a,v):
  if a==0xff40 and self.mem[a]&0x80:assert v&0x80,('LCD disabled',self.at)
  if 0x9800<=a<0xa000:
   self.trace[self.vbk]+=1
   if self.phase=='masked':
    assert bytes(self.pal[0][:16])==b'\x5a\x5b'*8 and bytes(self.pal[1][:8])==b'\x5a\x5b'*4,('partially revealed render',self.at)
    self.maskedmap+=1
  if 0x8000<=a<0x8400:self.trace[2]+=1
  if 0x8400<=a<0x84e0:self.trace[5]+=1
  if 0xfe00<=a<0xfea0:self.trace[3]+=1
  if a in (0xff69,0xff6b):
   self.trace[4]+=1
   if self.phase in ('mask','reveal'):
    assert self.mode==1 and self.ly>=144,('transition palette write outside VBlank',self.phase,self.ly,self.mode,self.at)
    self.mask_count+=1
  result=super().write(a,v)
  if self.phase=='mask' and self.mask_count==24:
   assert bytes(self.pal[0][:16])==b'\x5a\x5b'*8 and bytes(self.pal[1][:8])==b'\x5a\x5b'*4
   self.phase='masked';self.maskedmap=0
  elif self.phase=='reveal' and self.mask_count==24:
   assert bytes(self.pal[0][:8])==rom[0x1fa4:0x1fac]
   self.lcd_events.append(('reveal',self.maskedmap));self.phase=None
  return result
 def frame_done(self):
  # Each rendered scanline uses saved palette values. A completed fully
  # masked frame is physically floor-tan, without changing LCD enable.
  super().frame_done()
  if self.phase=='masked' and all(line and line[-1][:16]==b'\x5a\x5b'*8 for line in self.last):
   self.tanframes+=1
 def state(self):
  return dict(x=self.mem[lab['px']],y=self.mem[lab['py']],near=self.mem[lab['near_slot']],selected=self.word(0xbc84),depth=self.word(0xbc86),directory=(self.word(0xbc88),self.word(0xbc8a)),count=self.word(0xbc8c),base=self.word(lab['page_start']),visible=self.mem[lab['visible']],trace=tuple(self.trace),reads=len(self.reads)-self.nr,title=self.text()[17:18],name_len=self.mem[lab['name_len']],offset=self.mem[lab['name_offset']],tick=self.mem[lab['marquee_tick']],cache=bytes(self.vram[1][0x400:0x400+self.mem[lab['name_len']]]),clock=self.passed*114+self.beat,map=bytes(self.vram[0][0x1800:0x1c00]),attrs=bytes(self.vram[1][0x1800:0x1c00]),oam=bytes(self.mem[0xfe00:0xfe18]),lcdc=self.mem[0xff40])
 def text(self):
  t=super().text()
  if self.mem[0xff40]&2==0:
   self.dialogs.append((t,bytes(self.vram[1][0x1800:0x1c00]),bytes(self.mem[0xfe00:0xfe18]),self.mem[0xff40]))
  return t
 def step(self,pc):
  if not self.stock and pc==lab['hide_lcd']:
   assert self.phase is None
   self.phase='mask';self.mask_count=0;self.lcd_events.append(('mask',0))
  if not self.stock and pc==lab['show_lcd']:
   assert self.phase=='masked' and self.maskedmap>=480,('incomplete masked room',self.phase,self.maskedmap)
   self.phase='reveal';self.mask_count=0
  # Fixture only: place stock browser at a known existing entry, before its
  # original page-index calculation executes. Never modify program instructions.
  if pc==0xa470 and self.initial_index is not None and not self.injected:
   assert self.initial_index<self.word(0xbc8c)
   self.mem[0xbc84:0xbc86]=self.initial_index.to_bytes(2,'little');self.injected=True
  if not self.stock and pc==lab['frame_input']:
   self.hist.append(self.state());self.trace=[0]*6;self.nr=len(self.reads)
   if not self.raw:raise Done()
   self.pad=[self.raw.pop(0)]
  if pc==0xa9ba:self.calls.append((self.word(0xbc84),self.word(0xbc86),self.word(0xbc8c),self.sp,self.word(self.sp)))
  if pc==0x1784:
   ptr=self.word(self.sp+2)
   self.loader.append((self.word(0xbc84),self.word(0xbc86),self.word(0xbc8c),bytes(self.mem[ptr:ptr+229]),self.mem[self.sp+4],self.sp,self.mem[0xff40],bytes(self.mem[0xfe00:0xfe18])))
   raise Done()
  return super().step(pc)
 def picture(self):
  # Render from actual emulator's VRAM, palettes, LCDC and OAM. Respect CGB
  # background priority and horizontal flip omitted by the upstream renderer.
  img=Image.new('RGB',(160,144));put=img.load()
  def color(pal,idx,v):
   i=idx*8+v*2;c=pal[i]|pal[i+1]<<8
   return tuple(((c>>s)&31)*255//31 for s in (0,5,10))
  for y,line in enumerate(self.last or []):
   if line is None:continue
   lcdc,scy,scx,bgp,obp,pal=line;bgpval=[0]*160;pri=[False]*160
   for x in range(160):
    mx,my=(x+scx)&255,(y+scy)&255;cell=(0x1c00 if lcdc&8 else 0x1800)+my//8*32+mx//8
    tile,attr=self.vram[0][cell],self.vram[1][cell];row=7-my%8 if attr&0x40 else my%8;bit=mx%8 if attr&0x20 else 7-mx%8
    at=(tile if lcdc&16 or tile>127 else tile+256)*16+row*2;bank=self.vram[(attr>>3)&1]
    v=((bank[at]>>bit)&1)|(((bank[at+1]>>bit)&1)<<1);bgpval[x]=v;pri[x]=bool(attr&0x80)
    put[x,y]=color(pal,attr&7,v)
   if not lcdc&2:continue
   tall=16 if lcdc&4 else 8;shown=0;occupied=set()
   for i in range(40):
    sy,sx,tile,attr=self.mem[0xfe00+i*4:0xfe04+i*4];row=y-sy+16
    if not 0<=row<tall:continue
    shown+=1
    if shown>10:break
    if tall==16:tile &= 0xfe
    if attr&0x40:row=tall-1-row
    bank=self.vram[(attr>>3)&1];at=tile*16+row*2
    for k in range(8):
     x=sx-8+k;bit=k if attr&0x20 else 7-k
     v=((bank[at]>>bit)&1)|(((bank[at+1]>>bit)&1)<<1)
     if not v or not 0<=x<160 or x in occupied:continue
     occupied.add(x)
     if lcdc&1 and bgpval[x] and (pri[x] or attr&0x80):continue
     put[x,y]=color(self.pal[1],attr&7,v)
  return img
def capture(tree,raw=(),keys=(),r=rom,initial_index=None,swap=False):
 c=Capture(r,tree,raw,keys,initial_index,swap);c.pal[0][:8]=r[0x1fa4:0x1fac]
 assert c.run(MOUNT) and c.r['e']==0;c.sp=0xdfff
 if swap:c.mem[0x09c0]=1
 try:c.run(0xa000)
 except Done:pass
 assert not c.dropped,('dropped',c.dropped)
 assert not c.writes,('SD writes',c.writes)
 return c
GRID=[y*32+x for y in range(17) for x in range(20)]
def positions(n,depth=0):
 if not n:return []
 cols=2 if n==4 else 3 if n<=9 else 4
 rows=(n+cols-1)//cols;top=9-2*rows-(2 if depth else 0)
 return [((22-5*min(cols,n-(i//cols)*cols))//2+5*(i%cols),top+4*(i//cols)) for i in range(n)]
def corners(pos):
 x,y=pos;o=32*y+x
 return [o-33,o-29,o+95,o+99]
def expect_near(h):
 for i,(x,y) in enumerate(positions(h['visible'],h['depth'])):
  if abs(h['x']-(x*8+4))<=14 and abs(h['y']-(y*8+10))<=14:return i
 if h['depth'] and (h['base']==0 or h['visible']==0) and abs(h['x']-68)<=14 and abs(h['y']-114)<=14:return 254
 return 255
def same_room(a,b):return (a['depth'],a['count'],a['base'])==(b['depth'],b['count'],b['base'])
def check_world(c,desc):
 changes=0;still=0;maxmove=0;maxmap=0;maxreads=0;transitions=0
 for i,h in enumerate(c.hist):
  assert 0<=h['x']<=144 and 0<=h['y']<=120
  assert h['lcdc']&6==6
  assert h['oam'][16]==h['oam'][20]==h['y']+16 and h['oam'][17]==h['x']+8 and h['oam'][21]==h['x']+16
  pos=positions(h['visible'],h['depth'])
  assert (h['map'][8*32] in (0x34,0x35))==bool(h['visible'] and h['base']>0),(desc,'left marker',h['base'])
  assert (h['map'][8*32+19] in (0x34,0x35))==bool(h['visible'] and h['base']+h['visible']<h['count']),(desc,'right marker',h['base'],h['count'])
  assert h['attrs'][8*32]&0x20== (0x20 if h['visible'] and h['base']>0 else 0),('left arrow mirror')
  assert h['map'][17*32:17*32+20] == bytes((v|0x80) for v in h['map'][17*32:17*32+20]),'footer needs dark font attribute'

  assert all(h['attrs'][k]&8 for k in GRID),'room bank attr missing'
  assert sum(h['map'][k]==0x10 for k in GRID)==len(pos)+bool(h['depth'] and (h['base']==0 or h['visible']==0)),(desc,'wrong visible portal count')
  for x,y in pos:
   k=32*y+x;assert h['map'][k:k+3]==bytes([0x10,0x11,0x12]);assert h['map'][k+32]==0x13 and h['map'][k+33] in (0x14,0x19) and h['map'][k+34]==0x15
   assert h['map'][k+64:k+67]==bytes([0x16,0x17,0x18])
  if h['depth'] and (h['base']==0 or h['visible']==0):
   k=13*32+8
   assert h['map'][k:k+3]==bytes([0x10,0x11,0x12])
   assert h['map'][k+33]==0x36 and h['map'][k+64:k+67]==bytes([0x16,0x17,0x18]),'return mirror missing'
   assert all(abs(y-13)>=4 or abs(x-8)>=4 for x,y in pos),'return mirror overlap'
  else:assert 0x36 not in [h['map'][k] for k in GRID],'root/later segment should have no Back mirror'
  if h['near']==255:
   assert not any(h['title']) and h['name_len']==0,(desc,'distant title visible',h['title'])
   assert all(h['oam'][i]==0 for i in (0,4,8,12)),(desc,'distant ghost bracket OAM')
  else:
   assert h['near']==expect_near(h),(desc,'wrong proximity',h['x'],h['y'],h['near'],expect_near(h))
   if h['near']!=254:assert h['selected']==h['base']+h['near'],(desc,'wrong selected stock id')
   # Four real 8x16 corner OBJs with transparent lower tile, earlier OAM
   # than avatar at slots 4–5. Square corner locations are exactly unchanged.
   x,y=(8,13) if h['near']==254 else pos[h['near']];xl=x*8;xr=xl+32;yt=y*8+8;yb=yt+24
   assert h['oam'][:16]==bytes([yt,xl,0x1e,8,yt,xr,0x1e,0x28,yb,xr,0x1e,0x68,yb,xl,0x1e,0x48]),(desc,'wrong transparent bracket sprites',h['oam'])
   wanted=''.join(chr(v) if 32<=v<127 else ' ' for v in h['cache'][h['offset']:h['offset']+20]).strip()
   assert h['title']==[wanted],(desc,'cached marquee render mismatch',h['title'],wanted)
  if i:
   prev=c.hist[i-1];n=h['trace']
   if same_room(prev,h):
    # After first frame in room, idle or movement refreshes bounded proximity.
    # Returning from dialogs redraws without changing player coordinates.
    if n[0]<480:
     assert h['near']==expect_near(h),(desc,'missed nearby portal',h['x'],h['y'])
     assert abs(h['x']-prev['x'])<=2 and abs(h['y']-prev['y'])<=2,(desc,'selection snap')
     assert n[2]==0 and n[4]==0 and n[3]<=24,(desc,'art reload/full OAM',n)
     assert n[0]<=22 and n[1]<=2,(desc,'full map redraw',n)
     allowed={8*32,8*32+19}
     assert all(prev['map'][k]==h['map'][k] and prev['attrs'][k]==h['attrs'][k] for k in GRID if k not in allowed),(desc,'cursor changed existing background')
     assert all(h['map'][k]!=0x1e for k in GRID),'cursor must never be a BG tile'
     if h['near']==prev['near']:
      assert n[0]<=22 and n[1]<=2 and n[5]==0 and h['reads']==0,(desc,'unchanged focus caused excessive VRAM or SD I/O',n,h['reads'])
      if h['offset']==prev['offset']:assert n[0]<=2
      else:assert h['name_len']>20
      still+=1
     else:changes+=1;maxreads=max(maxreads,h['reads'])
     maxmove=max(maxmove,(h['clock']-prev['clock'])/(154*114));maxmap=max(maxmap,n[0])
   else:transitions+=1
 # Every hide occurs in VBlank (write assertion), and each show follows a
 # complete hidden map flush rather than exposing old bank-mismatched tiles.
 assert len(c.lcd_events)%2==0,(desc,'unbalanced LCD hide/show',c.lcd_events)
 for left,right in zip(c.lcd_events[::2],c.lcd_events[1::2]):
  assert left[0]=='mask' and right[0]=='reveal' and right[1]>=480,(desc,'incomplete masked map',left,right)
 assert c.phase is None
 for t,attr,oam,lcdc in c.dialogs:
  assert not lcdc&2 and not any(oam[i] for i in (0,4,8,12,16,20)) and not any(attr[k]&8 for k in GRID),(desc,'ghost graphics in stock dialog')
 print('PASS',desc,len(c.hist),'frame samples,',still,'unchanged focus frames,',changes,'proximity changes,',transitions,'world/room changes; max move frames',round(maxmove,2),'map writes',maxmap,'selection SD reads',maxreads)
 return c
def identity(x):
 idx,depth,count,entry,mode,sp,*_=x
 return idx,depth,count,entry.split(b'\0')[0],entry[213:229],mode,sp
one={'Cave Noire.gb':bytes(32768)}
c=check_world(capture(one,[0,A,0]+[UP]*20+[0]*12+[DOWN]*20+[0,A,0]),'real held D-pad motion, approach/leave, A blocked twice in open floor')
assert not c.calls and not c.loader and any(h['near']==0 for h in c.hist) and c.hist[-1]['near']==255
assert c.hist[3]['y']==112 and c.hist[23]['y']==72 and c.hist[-1]['y']==112
a=check_world(capture(one,[UP]*20+[0,A],[A]),'exact stock launch when within range')
b=capture(one,keys=[A,A],r=stock)
assert a.calls==b.calls and list(map(identity,a.loader))==list(map(identity,b.loader)) and a.loader
assert all(not x[-2]&2 and not any(x[-1][i] for i in (0,4,8,12,16,20)) for x in a.loader)
print('PASS exact stock loader entry and stack, true filename/metadata, sprite cleared before loader')
# Actual swap setting: physical B acts as logical A.
sw=check_world(capture(one,[UP]*20+[0,B],[A],swap=True),'original A/B swap option')
assert sw.loader
nested={'Archive.gb':{'Cave Noire.gb':b'x'*32768,'Other.gbc':b'x'*32768}}
n=check_world(capture(nested,[UP]*20+[0,A,0]+[LEFT]*5+[0,B,0]),'room portal enters actual directory, B ignored')
assert any(h['depth']==1 and h['count']==2 for h in n.hist) and n.hist[-1]['depth']==1
e=check_world(capture({'Empty':{}},[UP]*20+[0,A,0]+[LEFT]*12+[A,0,B,0]),'empty room freely walkable, A and B no-op in open floor')
assert any(h['count']==0 for h in e.hist) and e.hist[-1]['depth']==1
settings=check_world(capture(one,[0,SELECT,0],[B]),'stock settings menu and no ghost sprite')
assert settings.dialogs
# Back mirror is an actual synthetic portal, not extension of stock index.
t=check_world(capture(nested,[UP]*20+[0,A,0]+[DOWN]*3+[0,A,0]),'enter child at return mirror, walk to Back + A, reappear beside exact parent')
child=[h for h in t.hist if h['depth']==1]
assert child[0]['x']==68 and child[0]['y']==98 and child[0]['near']==255
assert child[0]['oam'][18]==0x24 and any(h['near']==254 and h['title']==['Back'] for h in child)
assert t.hist[-1]['depth']==0 and (t.hist[-1]['x'],t.hist[-1]['y'])==(68,82)
assert len(t.calls)==1,'synthetic Back must use stock B, never stock launch A'
empty=check_world(capture({'Empty':{}},[UP]*20+[0,A,0]+[DOWN]*3+[0,A,0]),'empty child has return mirror and A returns')
assert any(h['depth']==1 and h['count']==0 and h['near']==254 for h in empty.hist) and empty.hist[-1]['depth']==0
for k in range(1,13):
 child=check_world(capture({'Room':{f'Game{i:02d}.gb':b'' for i in range(k)}},[UP]*20+[0,A,0]),f'child centered {k} plus return mirror')
 assert child.hist[-1]['depth']==1 and child.hist[-1]['visible']==k and child.hist[-1]['near']==255
# Multi-segment child: first room has Back, subsequent rooms do not. Walk
# to the former Back spot, press A (no action), then walk left to the first
# room and use the restored Back to emerge at the original parent portal.
child_tree={'Archive':{f'Game{i:02d}.gb':b'' for i in range(27)}}
enter=[UP]*20+[0,A,0]+[RIGHT]*71+[DOWN]*3+[0,A,0]
no_back=check_world(capture(child_tree,enter),'later child room no invisible return portal or A action')
assert no_back.hist[-1]['depth']==1 and no_back.hist[-1]['base']==12
assert no_back.hist[-1]['near']==255 and 54<=no_back.hist[-1]['x']<=82
assert len(no_back.calls)==1 and not no_back.loader
# Walk across third segment and back through second to first, remaining at
# the bottom where there are no real game portals.
cross=check_world(capture(child_tree,enter+[RIGHT]*78+[0]+[LEFT]*149+[0,A,0]),'child three segments then first-room Back restores parent')
assert {h['base'] for h in cross.hist if h['depth']==1}=={0,12,24}
assert cross.hist[-1]['depth']==0 and (cross.hist[-1]['x'],cross.hist[-1]['y'])==(68,82)
assert len(cross.calls)==1 and not cross.loader
assert all((h['map'][13*32+8+33]==0x36)==(h['base']==0) for h in cross.hist if h['depth']==1)
# Logical B cannot leave later room; must walk to the first Back portal.
bfallback=check_world(capture(child_tree,enter+[B,0]),'later child room logical B ignored')
assert bfallback.hist[-1]['depth']==1 and bfallback.hist[-1]['base']==12 and len(bfallback.calls)==1
# Nested child -> grandchild -> child -> root. Original index restored each time.
nested2={'Archive':{'Inside':{'Game.gb':b''}}}
d=check_world(capture(nested2,[UP]*20+[0,A,0]+[UP]*20+[0,A,0]+[DOWN]*3+[0,A,0]+[DOWN]*36+[0,A,0]),'two nested return mirrors')
assert any(h['depth']==2 for h in d.hist) and d.hist[-1]['depth']==0
# Physical B acts as logical A with swap; synthetic Back converts only logical A.
swback=check_world(capture(nested,[UP]*20+[0,B,0]+[DOWN]*3+[0,B,0],swap=True),'stock A/B inversion retained on return')
assert swback.hist[-1]['depth']==0
# Check centered layouts for all 12 possible sizes.
for k in range(1,13):
 x=capture({f'DEMO{i:02d}.GB':b'' for i in range(k)},[0])
 check_world(x,f'centered layout {k}')
# Two screen-edge transitions. Backing chunks never show page labels.
tree={f'Game {i:02d}.gb':bytes(32768) for i in range(15)}
w=check_world(capture(tree,[RIGHT]*45+[LEFT]*12),'world edge transitions left/right, partial final room')
assert any(h['base']==12 and h['x']==0 for h in w.hist) and any(h['base']==0 and h['x']==144 for h in w.hist)
assert all(not any('Page' in line or 'HALL:' in line for line in w.text()) for _ in [0])
# Real high index fixture, then actual edge travel from entry 252 to 264, near id>=255.
large={f'DEMO{i:04d}.GBC':b'' for i in range(275)}
h=check_world(capture(large,[RIGHT]*51+[0],initial_index=252),'16-bit backing indices, actual world crossing above 255')
assert any(t['base']==264 and t['x']==0 for t in h.hist) and h.hist[-1]['selected']>=264
# Long title starts at original beginning, waits, scrolls through every
# successive glyph, pauses at the very end, then resets. No I/O reads on scroll.
longname='A very long adventure through the mirror hall beyond the original sixty character limit.gbc'
longtree={longname:bytes(32768)}
m=check_world(capture(longtree,[UP]*20+[0]*720),'full long-name marquee beyond stock 60-char display, pause & reset')
near=[h for h in m.hist if h['near']!=255]
name=longname[:-4]
assert near[0]['cache'].decode()==name
assert near[0]['offset']==0
length=len(name);maxoff=length-20
offs=[h['offset'] for h in near]
assert max(offs)==maxoff,(max(offs),maxoff)
assert all(x==0 for x in offs[:56]),offs[:60]
assert 0 in offs[offs.index(maxoff)+56:]
assert all(h['reads']==0 for h in near[1:])
# Re-enter after leaving: title always restarts.
mr=check_world(capture(longtree,[UP]*20+[0]*80+[DOWN]*20+[0]*5+[UP]*20+[0]),'marquee resets on focus exit/re-entry')
assert mr.hist[-1]['offset']==0 and mr.hist[-1]['near']==0
# Diagonal signed 8-bit fractional carry: both axes always equal magnitude,
# exact retrace on reversals, average Euclidean path speed vs axial ~2 px/frame.
from math import hypot
raw=([UP|RIGHT]*24+[DOWN|LEFT]*24+[UP|LEFT]*24+[DOWN|RIGHT]*24)*4
norm=check_world(capture({},raw+[0]),'normalized long diagonal sequence with direction reversals')
steps=[]
for i in range(1,len(raw)+1):
 p,q=norm.hist[i-1],norm.hist[i]
 dx,dy=abs(q['x']-p['x']),abs(q['y']-p['y'])
 assert dx==dy and dx in (1,2),(i,dx,dy)
 steps.append(hypot(dx,dy))
 if i%48==0:assert (q['x'],q['y'])==(72,112),(i,q['x'],q['y'])
average=sum(steps)/len(steps)
assert abs(average-2)<0.015,average
print('PASS diagonal Euclidean average',round(average,6),'vs 2.0 axial, equal-axis steps, precise reversals')
# Odd pixel coordinates at boundaries; no overshoot in either axis.
odd=check_world(capture({},[UP|RIGHT]*100+[DOWN|LEFT]*140+[0]),'diagonal clamp / odd endpoints / blocked edges')
assert odd.hist[100]['x']==144 and odd.hist[100]['y']==0
assert odd.hist[240]['x']==0 and odd.hist[240]['y']==120
# Bounded OAM occupancy. All cursor + actor scanline sprites stay under ten.
for h in norm.hist+mr.hist:
 for y in range(144):
  occupied=sum(0<=y-h['oam'][i]+16<16 for i in (0,4,8,12,16,20))
  assert occupied<=4,(y,occupied)
print('PASS max four visible hardware objects on any scanline (two corners plus two avatar halves)')
# Native all-direction actual art uploaded, and each animation uses exact tile IDs.
poses=check_world(capture(one,[UP]*16+[DOWN]*16+[RIGHT]*16+[LEFT]*16+[0]),'all four directions and two original walk poses')
# Back frames 24/28, front 1a/20, right 2c/30, mirrored left (2e/32 first tile, attr 28).
sets=[set(x['oam'][18] for x in poses.hist[i+1:i+17]) for i in (0,16,32,48)]
assert sets==[{0x24,0x28},{0x1a,0x20},{0x2c,0x30},{0x2e,0x32}],sets
assert all(x['oam'][19]==0x28 for x in poses.hist[49:65])
assert bytes(poses.vram[1][0xf0:0x200])==rom[OFFSET(lab['glyphs']):OFFSET(lab['glyphs'])+272]
assert bytes(poses.vram[1][0x200:0x300])==rom[OFFSET(lab['walk_art1']):OFFSET(lab['walk_art1'])+256]
assert bytes(poses.vram[1][0x300:0x340])==rom[OFFSET(lab['walk_art2']):OFFSET(lab['walk_art2'])+64]
assert bytes(poses.vram[1][0x340:0x370])==rom[OFFSET(lab['arrow_art']):OFFSET(lab['arrow_art'])+48]
assert bytes(poses.vram[0][:0x1800])==bytes(b.vram[0][:0x1800])
print('PASS native all six original poses, actual OAM flip, VRAM bank0 font unchanged')
# Actual snapshots from simulation (not mockups) with integer scaling.
dest=R/'private/preview'
dest.mkdir(mode=0o700,parents=True,exist_ok=True)
for name,t,raw in [('open',one,[]),('near',one,[UP]*20),('walk',tree,[RIGHT]*8),('centered-three',{f'Game {i}.gb':b'' for i in range(3)},[0]),('centered-four',{f'Game {i}.gb':b'' for i in range(4)},[0]),('edge-exit',tree,[0]*16),('long-title',longtree,[UP]*20+[0]*100),('child-return',nested,[UP]*20+[0,A,0]+[DOWN]*3+[0]),('child-full',{'Room':{f'Game{i:02d}.gb':b'' for i in range(12)}},[UP]*20+[0,A,0])]:
 x=capture(t,raw);x.wait(20000);im=x.picture();im.save(dest/f'v14-{name}.png');im.resize((640,576),Image.Resampling.NEAREST).save(dest/f'v14-{name}-4x.png')
print('ALL PASS — native source execution and synthetic hardware timing; physical hardware still untested.')
