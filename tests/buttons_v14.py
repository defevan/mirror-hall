"""Browser logical B inert; stock B cancel and menu-boundary latch retained."""
from pathlib import Path
import hashlib
p=Path(__file__).with_name('check_v14.py');s={'__file__':str(p.resolve())}
exec(compile(p.read_text().split("one={'Cave Noire.gb'")[0],str(p),'exec'),s)
capture=s['capture'];check=s['check_world'];R=s['R'];rom=s['rom'];lab=s['lab'];OFFSET=s['OFFSET']
A,B,UP,DOWN,LEFT,RIGHT,SELECT,START=(s[x] for x in ('A','B','UP','DOWN','LEFT','RIGHT','SELECT','START'))
from rebuild_reference import rebuild_v13
old,_=rebuild_v13(R)
assert hashlib.sha256(old).hexdigest()=='49341ee59e25446c275bb6b7826f41fbe6dd3d151fe53a560c97516fdce9bd54'
assert old[:0x8000]==rom[:0x8000] and old[0xa000:]==rom[0xa000:]
for a,z in ((0xa000,0xa08a),(0xa297,0xa4b1),(0xa677,0xa67f),(0xa88f,0xa894),(0xa9ba,0xb95d)):
 assert old[OFFSET(a):OFFSET(z)]==rom[OFFSET(a):OFFSET(z)]
from synthetic_fixture import game_metadata
game=game_metadata();one={'Homebrew.gbc':game};child={'Archive':one}
press=[B]*8+[0,B,0]
root=check(capture(one,[UP]*20+[0]+press),'root logical B held/repressed near game is inert')
assert not root.calls and not root.loader and not root.dialogs and root.hist[-1]['selected']==0 and root.hist[-1]['near']==0
assert len(root.lcd_events)==2
nearback=[UP]*20+[0,A,0]+[DOWN]*3+[0]
first=check(capture(child,nearback+press),'first child logical B held/repressed on Back mirror')
assert first.hist[-1]['depth']==1 and first.hist[-1]['near']==254 and len(first.calls)==1
assert first.hist[-1]['title']==['Back']
back=check(capture(child,nearback+press+[A,0]),'only actual A on Back mirror returns to parent')
assert back.hist[-1]['depth']==0 and (back.hist[-1]['x'],back.hist[-1]['y'])==(68,82) and len(back.calls)==1
files={f'Game{i:02d}.gbc':game for i in range(15)}
mult={'Archive':files}
base=[UP]*20+[0,A,0]+[RIGHT]*71+[DOWN]*3+[0]
later=check(capture(mult,base+press),'later child logical B inert away from any portal')
assert later.hist[-1]['depth']==1 and later.hist[-1]['base']==12 and later.hist[-1]['near']==255 and len(later.calls)==1
ret=check(capture(mult,base+press+[LEFT]*71+[0,A,0]),'from later child only first-room Back returns exact parent')
assert ret.hist[-1]['depth']==0 and (ret.hist[-1]['x'],ret.hist[-1]['y'])==(68,82) and len(ret.calls)==1
# Same physical B has meaning only when swapped into logical A. Physical A
# has become logical B, and cannot leave even when focused on Back.
sp=[UP]*20+[0,B,0]+[DOWN]*3+[0]+[A]*8+[0,A,0]
sw=check(capture(child,sp,swap=True),'swapped controls logical B physical A is inert')
assert sw.hist[-1]['depth']==1 and sw.hist[-1]['near']==254 and len(sw.calls)==1
sret=check(capture(child,sp+[B,0],swap=True),'swapped controls logical A physical B enters Back')
assert sret.hist[-1]['depth']==0 and len(sret.calls)==1 and (sret.hist[-1]['x'],sret.hist[-1]['y'])==(68,82)
# Two levels deep with a return mirror, B holds, then actual A.
nested={'Archive':{'Inside':one}}
path=[UP]*20+[0,A,0]+[UP]*20+[0,A,0]+[DOWN]*3+[0]
n=check(capture(nested,path+press),'depth2 logical B stays in child')
assert n.hist[-1]['depth']==2 and n.hist[-1]['near']==254 and len(n.calls)==2
nret=check(capture(nested,path+press+[A,0]),'depth2 only A Back returns to exact original parent')
assert nret.hist[-1]['depth']==1 and len(nret.calls)==2 and nret.hist[-1]['selected']==0
# Latch still matters: simulate actual stock Game Menu exit with B+Select
# or B+Start chord. Remove exactly the two-byte latch *only in memory* as
# counterfactual. Stock menu itself remains verbatim in both cases.
start=OFFSET(lab['action_ok']);pos=rom.index(b'\x36\x0f',start,start+16)
no_latch=bytearray(rom);no_latch[pos:pos+2]=b'\x00\x00';no_latch=bytes(no_latch)
assert [i for i,(a,b) in enumerate(zip(rom,no_latch)) if a!=b]==[pos,pos+1]
for extra in (SELECT,START):
 key=B|extra;raw=[UP]*20+[0,A]+[key]*8+[0]
 safe=check(capture(one,raw,[key]),'held menu-cancel chord consumed '+hex(extra))
 unsafe=capture(one,raw,[key],r=no_latch)
 assert len(safe.hist)==len(raw)+1 and len(safe.calls)==1 and not safe.loader and safe.hist[-1]['near']==0
 assert len(unsafe.hist)<len(safe.hist)
 if extra==SELECT:
  assert any('Main Menu' in text for text,*_ in unsafe.dialogs) and not any('Main Menu' in text for text,*_ in safe.dialogs)
 print('PASS latch required:', 'no-latch reopens Main Menu' if extra==SELECT else 'no-latch prematurely exits browser', 'while actual V14 consumes held chord')
# Verify stock Start still dispatches on a deliberately fresh browser press.
startsafe=capture(one,[0,START,0]);startold=capture(one,[0,START,0],r=old)
assert len(startsafe.hist)==len(startold.hist)==2 and not startsafe.loader and not startsafe.calls
print('PASS intentional Start still exits through original stock path')
