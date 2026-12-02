"""Replace the one known Apollo capture default; preview first, then --apply."""
import argparse, pathlib, re, datetime, shutil
p = argparse.ArgumentParser(); p.add_argument('--apply', action='store_true'); args = p.parse_args()
root = pathlib.Path(__file__).resolve().parent
if root.name.lower() != 'ceat_v1.0.0': raise SystemExit('Run in CEAT_v1.0.0 only.')
f = root/'src/Pages/capture_settings_tab.py'
old = r'r"C:\Users\PrajwalSridhar\Desktop\Apollo_share"'
new = 'r"D:\\CEAT_Runtime\\media\\capture"'
s = f.read_bytes(); oldb=old.encode(); newb=new.encode()
if s.count(oldb)==0 and s.count(newb)==1: raise SystemExit('Already updated.')
if s.count(oldb)!=1: raise SystemExit('Source mismatch; no files changed.')
t = s.replace(oldb,newb); compile(t,str(f),'exec')
print('Capture default: Apollo shared folder -> D:/CEAT_Runtime/media/capture')
if args.apply:
    backup = f.with_name(f.name+'.'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.bak'); shutil.copy2(f,backup); f.write_bytes(t); print('APPLY PASS; backup:',backup)
else: print('Preview only; run with --apply to save.')
