"""Conservative residual colour patch: only audited Qt/CSS property literals."""
import argparse, colorsys, datetime, difflib, io, re, shutil, tokenize
from pathlib import Path
ROOT = Path(__file__).resolve().parent
HEX = re.compile(r'#[0-9A-Fa-f]{6}\b')
AUDIT = re.compile(r'^(src\\.+?\.py):(\d+): (.*)$')
# Only explicit style declarations; do not recolour model overlays, class palettes,
# status dictionaries, charts, or arbitrary colour literals.
STYLE = re.compile(r'(?<![\w-])(?:background(?:-color)?|(?:selection-)?color|selection-background-color|border(?:-[\w-]+)?|stop\s*:\s*\d+(?:\.\d+)?)\s*:\s*[^;{}\n]+', re.I)
# Gradient stop is already covered by the enclosing background declaration.

def blue(hex_color):
    rgb = [int(hex_color[i:i+2],16)/255 for i in (1,3,5)]
    h,l,s = colorsys.rgb_to_hls(*rgb)
    if l >= .93: return '#EFF6FF' if l < .97 else '#F8FAFC'
    if l >= .8: return '#CBD5E1' if l < .88 else '#DBEAFE'
    # Preserve lightness and saturation, using blue hue instead of violet.
    return '#' + ''.join(f'{round(x*255):02X}' for x in colorsys.hls_to_rgb(.59,l,min(s,.78)))

def patch(text, audit):
    lines = text.splitlines(keepends=True)
    spans = {}
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        if t.type != tokenize.STRING: continue
        for n in range(t.start[0],t.end[0]+1):
            a = t.start[1] if n==t.start[0] else 0
            b = t.end[1] if n==t.end[0] else len(lines[n-1])
            spans.setdefault(n,[]).append((a,b))
    applied=[]; skipped=[]
    for n,colors in sorted(audit.items()):
        if n > len(lines):
            skipped.append((n,'line missing')); continue
        line=lines[n-1]; edits=[]
        for m in STYLE.finditer(line):
            for c in HEX.finditer(m.group()):
                a,b=m.start()+c.start(),m.start()+c.end()
                if c.group().upper() in colors and any(x<=a and b<=y for x,y in spans.get(n,[])):
                    edits.append((a,b,blue(c.group())))
        if not edits:
            skipped.append((n,'not an exact audited style property / already changed'));continue
        for a,b,new in sorted(set(edits),reverse=True): line=line[:a]+new+line[b:]
        lines[n-1]=line; applied.append(n)
    updated=''.join(lines); compile(updated,'<ceat-colour-patch>','exec')
    return updated,applied,skipped

def main():
    p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');a=p.parse_args()
    if ROOT.name.lower()!='ceat_v1.0.0': raise SystemExit('Run from CEAT_v1.0.0 only.')
    grouped={}; skipped=[]; diffs=[]; changes=[]
    for line in (ROOT/'CEAT_remaining_purple_review.txt').read_text(encoding='utf-8-sig').splitlines():
        m=AUDIT.fullmatch(line.strip())
        if not m: continue
        path,num,colors=m.groups(); path=path.replace('\\','/')
        if path.startswith('src/models/'):
            skipped.append(f'{path}:{num} inference module intentionally excluded');continue
        grouped.setdefault(path,{})[int(num)]={x.upper() for x in HEX.findall(colors)}
    for path,rows in grouped.items():
        f=ROOT/path
        raw=f.read_bytes(); enc=tokenize.detect_encoding(io.BytesIO(raw).readline)[0]; text=raw.decode(enc)
        updated,applied,left=patch(text,rows)
        skipped.extend(f'{path}:{n} {reason}' for n,reason in left)
        if text!=updated:
            changes.append((path,f,raw,updated.encode(enc),len(applied)))
            diffs.extend(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile=path,tofile=path))
    print(f'{len(changes)} files; {sum(x[-1] for x in changes)} audited style lines; {len(skipped)} candidates left for review.')
    (ROOT/'CEAT_residual_color_diff.txt').write_text(''.join(diffs),encoding='utf-8')
    (ROOT/'CEAT_residual_color_skipped.txt').write_text('\n'.join(skipped),encoding='utf-8')
    if not a.apply: print('PREVIEW PASS. Source files unchanged.');return
    backup=ROOT/('_ceat_residual_backup_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    for path,f,raw,new,_ in changes:
        if f.read_bytes()!=raw: raise SystemExit('Source changed during review; abort.')
        dest=backup/path;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
    try:
        for _,f,_,new,_ in changes:f.write_bytes(new)
    except BaseException:
        for _,f,raw,_,_ in changes:f.write_bytes(raw)
        raise
    print('APPLY PASS. Backups:',backup)
if __name__=='__main__': main()
