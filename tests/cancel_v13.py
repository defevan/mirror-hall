"""Real stock Game Menu B cancel, with a physically held button after menu return."""
from pathlib import Path
import hashlib
p=Path(__file__).with_name('check_v13.py');scope={'__file__':str(p.resolve())}
exec(compile(p.read_text().split("one={'Cave Noire.gb'")[0],str(p),'exec'),scope)
capture=scope['capture'];check=scope['check_world'];identity=scope['identity'];stock=scope['stock'];rom=scope['rom'];lab=scope['lab'];OFFSET=scope['OFFSET'];R=scope['R']
A=scope['A'];B=scope['B'];UP=scope['UP'];DOWN=scope['DOWN'];LEFT=scope['LEFT'];RIGHT=scope['RIGHT'];SELECT=scope['SELECT']
from rebuild_reference import rebuild_v12
old,_=rebuild_v12(R)
(R/'private/preview').mkdir(mode=0o700,parents=True,exist_ok=True)
assert hashlib.sha256(old).hexdigest()=='6b7bed95d051e30ecef1aece89139fe93c7c05f07fcff05d546f1cabc9c5705c'
assert old[:0x8000]==rom[:0x8000] and old[0xa000:]==rom[0xa000:]
for a,z in ((0xa000,0xa08a),(0xa297,0xa4b1),(0xa677,0xa67f),(0xa88f,0xa894),(0xa9ba,0xb95d)):
 assert old[OFFSET(a):OFFSET(z)]==rom[OFFSET(a):OFFSET(z)]
# Original synthetic 32 KiB metadata fixture, not an executable game.
# Header fields required by stock menu are generated locally; no
# Nintendo logo, proprietary ROM, personal artifact or game code.
fixture=bytearray(32768)
title=b"MIRROR DEMO"
fixture[0x134:0x134+len(title)]=title
fixture[0x143]=0x80  # CGB capable metadata
fixture[0x147]=0     # ROM-only mapper declaration
fixture[0x148]=0     # 32 KiB declared ROM size
fixture[0x149]=0     # no RAM
checksum=0
for value in fixture[0x134:0x14d]:
    checksum=(checksum-value-1)&255
fixture[0x14d]=checksum
game=bytes(fixture)
one={'Homebrew.gbc':game}
def signature(h):
 # Offscreen scratch cells and two animating edge-chevron phase tiles are
 # not scene content; compare every other visible tile and all attributes.
 cells=[y*32+x for y in range(18) for x in range(20)]
 return tuple(h[k] for k in ('x','y','base','depth','directory','count','selected','near','title','oam'))+(bytes(h['map'][i] for i in cells if i not in (8*32,8*32+19)),bytes(h['attrs'][i] for i in cells))
def menu(c):
 assert c.dialogs and any('Game Menu' in text for text,*_ in c.dialogs)
 assert not c.loader
# Actual root game and repeated cancellation while physical B is still pressed.
approach=[UP]*20+[0]
pause=[A]+[B]*8+[0]
r=check(capture(one,approach+pause+pause,[B,B]),'repeat root Game Menu cancellation holding B')
menu(r);assert len(r.calls)==2
before=r.hist[len(approach)];after=r.hist[-1];assert signature(before)==signature(after),(before['title'],after['title'])
print('PASS root exact coordinates, selection, directory, background, OAM after repeated cancel')
# V12 reproduction: physical B was delivered once by the stock menu, and
# again by the browser; its actual directory state changes to root.
tree={'Archive':{'Homebrew.gbc':game}}
enter=[UP]*20+[0,A,0]+[UP]*20+[0]
# The old binary has different patch label locations, so its reproduction is
# captured separately with the corresponding V12 test harness, not here.
n=check(capture(tree,enter+pause,[B]),'child Game Menu cancel with held B')
menu(n);assert len(n.calls)==2 and n.hist[-1]['depth']==1
assert signature(n.hist[len(enter)])==signature(n.hist[-1]);print('PASS child exact folder/index/pose/position preserved')
# Deliberate newly pressed B after a release still navigates back normally.
f=check(capture(tree,enter+pause+[B,0],[B]),'cancel then release then fresh B goes to parent')
assert f.hist[-1]['depth']==0 and len(f.calls)==2
# Deeply nested child with later display, actual leftward and rightward
# transition preserved; browse a real local homebrew game in second segment.
files={f'Game{i:02d}.gbc':game for i in range(15)}
deep={'Archive':{'Inside':files}}
path=[UP]*20+[0,A,0]+[UP]*20+[0,A,0]+[RIGHT]*71+[UP]*24+[0]
z=check(capture(deep,path+pause+pause,[B,B]),'nested depth2 later room repeated cancel with held B')
menu(z);assert len(z.calls)==4, z.calls
assert z.hist[-1]['depth']==2 and z.hist[-1]['base']==12 and z.hist[-1]['near']!=255
assert signature(z.hist[len(path)])==signature(z.hist[-1]);print('PASS depth2 later room exact directory/index/pose/position preserved')
# Swapped controls (physical B opens, physical A cancels logical B).
sw=check(capture(one,approach+[B]+[A]*8+[0],[B],swap=True),'logical B cancel while physical A held with swapped buttons')
menu(sw);assert len(sw.calls)==1 and signature(sw.hist[len(approach)])==signature(sw.hist[-1])
# Actual high-index game selection and launch after cancel. Exact stock launch
# handoff remains identical to original loader metadata/stack.
large={f'DEMO{i:04d}.GBC':game if i>=264 else b'' for i in range(275)}
route=[RIGHT]*51+[0]
h=check(capture(large,route+pause,[B],initial_index=252),'actual high-index game cancel holding B')
menu(h);assert h.hist[-1]['selected']==272 and h.hist[-1]['base']==264
assert signature(h.hist[len(route)])==signature(h.hist[-1]);print('PASS exact high-index game 272, same page and actor after cancel')
l=check(capture(large,route+pause+[A],[B,A],initial_index=252),'fresh A after cancel launches actual game')
s=capture(large,keys=[A,A],r=stock,initial_index=272)
assert len(l.calls)==2 and l.calls[-1:]==s.calls and list(map(identity,l.loader))==list(map(identity,s.loader)) and l.loader
print('PASS actual stock launch handoff after canceled dialog, exact selected 272 identity and stack')
# Capture actual restored portal after B held and released, before deliberate
# navigation. Menu itself stays stock; current sprite/plaque is restored.
z.wait(20000);z.picture().resize((640,576),scope['Image'].Resampling.NEAREST).save(R/'private/preview/v13-cancel-restored-4x.png')
