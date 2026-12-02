"""Create CEAT .env and external secrets without overwriting any existing file."""
from pathlib import Path
import os, getpass
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent

def main():
    if os.name != 'nt' or ROOT.name.lower() != 'ceat_v1.0.0':
        raise SystemExit('Run from the CEAT_v1.0.0 project on Windows only.')
    runtime = Path('D:/CEAT_Runtime')
    target = Path(os.environ.get('PROGRAMDATA', 'C:/ProgramData')) / 'CEAT/config/secrets.env'
    env = ROOT / '.env'
    if env.exists() or target.exists():
        raise SystemExit('Existing .env or CEAT secrets file detected. No files changed; review existing configuration first.')
    if runtime.exists() and any(runtime.iterdir()):
        raise SystemExit('CEAT runtime already contains files; review before initialization.')
    password = getpass.getpass('Enter the PostgreSQL password you assigned to ceat_user: ')
    if not password or password != getpass.getpass('Confirm password: '):
        raise SystemExit('Empty or mismatched password. No files changed.')
    # URI percent encoding protects punctuation in the password. No admin credentials stored.
    url = 'postgresql://ceat_user:' + quote(password, safe='') + '@127.0.0.1:5432/eyresqc_ceat'
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('x', encoding='utf-8') as f:
        f.write('POSTGRES_DATABASE_URL=' + url + '\n')
    with env.open('xb') as f:
        f.write((ROOT / '.env.example').read_bytes())
    for sub in ('media/weights','media/capture','media/output','media/raw images','media/recipe_backups','media/validation_reports','logs','data/security','data/inspection','locks'):
        (runtime / sub).mkdir(parents=True, exist_ok=True)
    print('CEAT configuration created. No hardware or database connections made.')
    print('Restrict access to the external secrets file to the CEAT operator/service and administrators.')

if __name__ == '__main__':
    main()
