"""Extra tests: actual OAM transparency/overlap pixels and high-index loader."""
from pathlib import Path
p=Path(__file__).with_name('check_v9.py');scope={'__file__':str(p.resolve())}
exec(compile(p.read_text().split("one={'Cave Noire.gb'")[0],str(p),'exec'),scope)
capture=scope['capture'];check=scope['check_world'];identity=scope['identity'];stock=scope['stock']
A=scope['A'];UP=scope['UP'];DOWN=scope['DOWN'];LEFT=scope['LEFT'];RIGHT=scope['RIGHT'];R=scope['R']
(R/'private/preview').mkdir(mode=0o700,parents=True,exist_ok=True)
one={'Cave Noire.gb':bytes(32768)}
def obj_pixels(c,index):
 sy,sx,tile,attr=c.mem[0xfe00+index*4:0xfe04+index*4]
 bank=c.vram[(attr>>3)&1];tile &=~1;result={}
 for y in range(16):
  yy=sy-16+y
  if not 0<=yy<144:continue
  row=15-y if attr&0x40 else y
  at=tile*16+row*2
  for x in range(8):
   xx=sx-8+x
   if not 0<=xx<160:continue
   bit=x if attr&0x20 else 7-x
   v=((bank[at]>>bit)&1)|(((bank[at+1]>>bit)&1)<<1)
   if v:result[(xx,yy)]=v
 return result
intersection_count=0
for j,raw in enumerate(([UP]*16+[RIGHT]*5,[UP]*16+[LEFT]*7,[UP]*30+[LEFT]*7,[UP]*20)):
 c=check(capture(one,raw),'cursor pixel overlap probe '+str(j+1))
 assert c.hist[-1]['near']==0
 c.wait(20000);with_cursor=c.picture()
 cursor={k:v for i in range(4) for k,v in obj_pixels(c,i).items()}
 actor={k:v for i in range(4,6) for k,v in obj_pixels(c,i).items()}
 # Isolate rendered transparent overlay by hiding only cursor sprites
 # in the test renderer state. No tile/attribute/actor data touched.
 orig=bytes(c.mem[0xfe00:0xfe10])
 for i in range(4):c.mem[0xfe00+4*i]=0
 without_cursor=c.picture()
 c.mem[0xfe00:0xfe10]=orig
 unchanged=all(with_cursor.getpixel((x,y))==without_cursor.getpixel((x,y)) for y in range(144) for x in range(160) if (x,y) not in cursor)
 assert unchanged,'cursor changed pixel outside opaque shape'
 both=set(cursor)&set(actor);intersection_count+=len(both)
 for xy in both:
  v=cursor[xy];i=v*2;pal=c.pal[1];v15=pal[i]|pal[i+1]<<8
  expected=tuple(((v15>>s)&31)*255//31 for s in (0,5,10))
  assert with_cursor.getpixel(xy)==expected,(xy,'cursor not above actor')
 if both:
  with_cursor.resize((640,576),scope['Image'].Resampling.NEAREST).save(R/'private/preview/v9-actual-overlap-4x.png')
 print('PASS',len(cursor),'cursor opaque pixels only;',len(both),'intersect visible actor pixels, verified priority')
assert intersection_count>0,'no actual overlapping pixel in fixture'
print('PASS transparent background pixel equality and actual OAM cursor/actor overlap',intersection_count,'pixels')
large={f'DEMO{i:04d}.GBC':bytes(32768) if i>=264 else b'' for i in range(275)}
h=check(capture(large,[RIGHT]*51+[0],initial_index=252),'high-index approach and hidden crossing')
near=h.hist[-1];idx=near['selected']
assert near['near']!=255 and idx>=264
actual=check(capture(large,[RIGHT]*51+[0,A],[A],initial_index=252),'high-index actual portal entry')
expected=capture(large,keys=[A,A],r=stock,initial_index=idx)
assert actual.calls==expected.calls and list(map(identity,actual.loader))==list(map(identity,expected.loader)) and actual.loader
print('PASS actual stock launch handoff for index',idx,'exact true name/metadata and stack; no SD writes')
tree={f'Game {i:02d}.gb':b'' for i in range(15)}
ar=check(capture(tree,[0]*33+[RIGHT]*45+[0]*33+[LEFT]*12+[0]*33),'both slower edge arrows bounce, left/right transitions fully hidden')
right={x['map'][8*32+19] for x in ar.hist if x['base']==0};left={x['map'][8*32] for x in ar.hist if x['base']==12}
assert right==left=={0x34,0x35},(right,left)
assert all(x['map'][8*32]==0x0f for x in ar.hist if x['base']==0)
assert all(x['map'][8*32+19]==0x0f for x in ar.hist if x['base']==12)
assert len(ar.lcd_events)==6,ar.lcd_events
# Precisely 16 stable-frame ticks between arrow tile swaps when still.
first=[x['map'][8*32+19] for x in ar.hist[:34]]
swaps=[i for i in range(1,len(first)) if first[i]!=first[i-1]]
assert swaps==[16,32],swaps
print('PASS subtle arrow phases every 16 frames, absent at blocked edges; LCD hide/show balanced and complete:',ar.lcd_events)
