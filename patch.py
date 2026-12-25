"""Minimal local-only X7 v1.06 UI patch; imports GPL assembler from pinned reference.
Does not execute the vendor binary or write to any card. The output is private.
"""
from pathlib import Path
import hashlib,sys,json,stat,os,tempfile
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'upstream'/'tools'/'x7-menu'))
from asm import assemble
STOCK='c61824768584b01f7fabe290eccc5dd9e10d78c49cc948a9addba1fb86204635'
REF='38e6ab3a4a6a0083f040b3fd375ae54ac56dd283'
ORIGIN=0xb95d
LIMIT=0xbc00
# only browser overlay, file offset 0x8000-0x9fff
OFFSET=lambda address:0x8000+address-0xa000

def build(stock):
    if len(stock)!=81920 or hashlib.sha256(stock).hexdigest()!=STOCK:raise ValueError('Not exact Krikzz GB X-series OS v1.06; aborting.')
    source=(ROOT/'src'/'browser.asm').read_text()
    a,rest=source.split('piece2:');b,rest=rest.split('piece3:');c,rest=rest.split('piece4:');d,rest=rest.split('piece5:');e,rest=rest.split('piece6:');f,rest=rest.split('piece7:');g,rest=rest.split('piece8:');h,rest=rest.split('piece9:');i,j=rest.split('piece10:')
    import re
    labels={n:ORIGIN for n in re.findall(r'^(\w+):',source,re.M)}
    for _ in range(4):
        code1,one=assemble(a,0xa6f8,labels);labels.update(one)
        code2,two=assemble(b,ORIGIN,labels);labels.update(two)
        code3,three=assemble(c,0xa08a,labels);labels.update(three)
        code4,four=assemble(d,0xa4b4,labels);labels.update(four)
        code5,five=assemble(e,0xa677,labels);labels.update(five)
        code6,six=assemble(f,0xa894,labels);labels.update(six)
        code7,seven=assemble(g,0xa682,labels);labels.update(seven)
        code8,eight=assemble(h,0xa677,labels);labels.update(eight)
        code9,nine=assemble(i,0xa677,labels);labels.update(nine)
        code10,ten=assemble(j,0xa871,labels);labels.update(ten)
    print('layout bytes',len(code1),'/377,',len(code2),'/675,',len(code3),'/525,',len(code4),'/451,',len(code5),'/0,',len(code6),'/294,',len(code7),'/118,',len(code8),'/0,',len(code9),'/0,',len(code10),'/30')
    if len(code1)>377 or len(code2)>LIMIT-ORIGIN or len(code3)>0xa297-0xa08a or len(code4)>0xa677-0xa4b4 or len(code5)>0 or len(code6)>0xa9ba-0xa894 or len(code7)>0xa6f8-0xa682 or len(code8)>0 or len(code9)>0 or len(code10)>0xa88f-0xa871:raise ValueError('Overlay scratch too small')
    if labels['glyphs']+272 != ORIGIN+len(code2):raise ValueError('Art size/bounds mismatch')
    if stock[OFFSET(ORIGIN):OFFSET(LIMIT)]!=bytes([255])*(LIMIT-ORIGIN):raise ValueError('Browser scratch not blank')
    region=[];d=bytearray(stock)
    def write(address,old,new,purpose):
        offset=OFFSET(address)
        if not (0x8000<=offset<=offset+len(new)<=0xa000 and len(old)==len(new)):raise ValueError('Patch escaped the browser overlay')
        if d[offset:offset+len(old)]!=old:raise ValueError('Unexpected baseline bytes')
        d[offset:offset+len(new)]=new;region.append((offset,offset+len(new),purpose))
    old=stock[OFFSET(0xa6f8):OFFSET(0xa871)]
    write(0xa6f8,old,code1.ljust(len(old),b'\x00'),'selection-centric browser drawing loop')
    old3=stock[OFFSET(0xa08a):OFFSET(0xa297)]
    write(0xa08a,old3,code3.ljust(len(old3),b'\x00'),'audited replacement of stock key wait and directional navigation; preserve A/B/Select/Start dispatch at A297 onward')

    # A4B1 onward computed unused page count and drew only old title/header/
    # footer. Entry page-start/end stack values already exist before A4B1.
    # Skip entire obsolete presentation to original entry-count test A677.
    old4=stock[OFFSET(0xa4b1):OFFSET(0xa677)]
    write(0xa4b1,old4,(bytes.fromhex('c377a6')+code4).ljust(len(old4),b'\x00'),'obsolete page count and header/footer-only presentation replaced by room visuals')
    # The former empty message is replaced by the same native room; keep the
    # original empty flush setup at A6DA. Former A894..A9B9 page strings and
    # 60-character multiline title routine are now replaced by our cached
    # one-row marquee. Their only references were in replaced presentation.
    old7=stock[OFFSET(0xa67f):OFFSET(0xa6f8)]
    write(0xa67f,old7,(bytes([0xc3])+labels['empty_entry'].to_bytes(2,'little')+code7).ljust(len(old7),b'\x00'),'obsolete empty-room presentation and flush wrapper now local')
    old10=stock[OFFSET(0xa871):OFFSET(0xa88f)]
    write(0xa871,old10,code10.ljust(len(old10),b'\x00'),'obsolete stock presentation flush wrapper, replaced with local exact return')
    old6=stock[OFFSET(0xa894):OFFSET(0xa9ba)]
    write(0xa894,old6,code6.ljust(len(old6),b'\x00'),'old page strings and multiline title presentation replaced by one-line title/transition helpers')
    write(ORIGIN,bytes([255])*len(code2),code2,'render-only helpers, art, metadata scratch in blank browser overlay')
    if len(stock)!=len(d):raise ValueError('Unexpected generated format')
    # Known v1.06 palette table, independently documented by orangeglo's
    # theme editor. Stock code reads this as data. Keep exact baseline check.
    palette_offset=0x1fa4
    expected=bytes.fromhex('0000e413ef3dffff')
    if d[palette_offset:palette_offset+8]!=expected:raise ValueError('Palette baseline mismatch')
    def rgb(r,g,b): return (r|(g<<5)|(b<<10)).to_bytes(2,'little')
    palette=b''.join((rgb(26,26,22),rgb(4,7,8),rgb(5,11,12),rgb(31,31,27)))
    d[palette_offset:palette_offset+8]=palette
    region.append((palette_offset,palette_offset+8,'verified CGB palette data'))
    # Unique, stock NUL-terminated cosmetic startup label. Its renderer
    # checks NUL before writing any glyph. Keep every startup instruction,
    # init call, flush, palette and real error handler unchanged.
    startup_label=0x0a7d
    if stock[startup_label:startup_label+11]!=b'OS init...\0' or stock.count(b'OS init...\0')!=1 or stock[0x0a4b:0x0a4e]!=bytes.fromhex('117d0a') or stock.count(bytes.fromhex('117d0a'))!=1:
        raise ValueError('Startup label baseline or unique reference mismatch')
    d[startup_label]=0
    region.append((startup_label,startup_label+1,'empty cosmetic OS init text; all startup instructions unchanged'))
    diff=[i for i,(a,b) in enumerate(zip(stock,d)) if a!=b]
    if not all(any(lo<=i<hi for lo,hi,_ in region) for i in diff):raise ValueError('Binary diff escaped its allowlist')
    if not (stock[:startup_label]==d[:startup_label] and stock[startup_label+1:palette_offset]==d[startup_label+1:palette_offset] and stock[palette_offset+8:0x8000]==d[palette_offset+8:0x8000] and stock[0xa000:]==d[0xa000:]):raise ValueError('Boot/home/other overlays changed beyond startup label and palette data')
    return bytes(d),labels,region,diff

def local_private(path):
    # Never follow an output directory symlink (e.g. an SD-card mount or
    # another project's artifact). Local private build only.
    for parent in (path,*path.parents):
        if parent == ROOT: break
        if parent.is_symlink() or parent.is_mount():
            raise ValueError("Private build paths must not be symlinks or mount points")
    return path

def write_private(path,data):
    path=local_private(path)
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    fd,temp=tempfile.mkstemp(prefix=".build-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as out:
            out.write(data)
        os.replace(temp,path)
    finally:
        if os.path.exists(temp):os.unlink(temp)

def make():
    private=local_private(ROOT/"private")
    if stat.S_IMODE(private.stat().st_mode)!=0o700:
        raise ValueError("Private build directory must be mode 0700")
    original=ROOT/'private'/'original'/'GBCOS.BIN';stock=local_private(original).read_bytes()
    patched,labels,regions,diff=build(stock)
    out=ROOT/'private'/'test-card'/'GBCSYS'/'GBCOS.BIN'
    write_private(out,patched)
    report={'stock_sha256':STOCK,'output_sha256':hashlib.sha256(patched).hexdigest(),'size':len(patched),'changed_bytes':len(diff),'allowed_ranges':regions,'labels':labels,'reference_commit':REF}
    write_private(ROOT/'private'/'diff-report.json',(json.dumps(report,indent=2)+'\n').encode())
    print(json.dumps(report,indent=2))
    print('Only browser rendering, verified palette bytes and one cosmetic startup-label byte changed; stock startup instructions/loader/save/RTC/in-game code unchanged.')
if __name__=='__main__':make()
