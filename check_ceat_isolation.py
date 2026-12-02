"""Offline guard for initial CEAT setup. Does not import GUI or connect to hardware."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
import os, sys, argparse
ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--connect', action='store_true', help='Read-only PostgreSQL identity check')
    args = parser.parse_args()
    def require(ok, label):
        if not ok:
            raise SystemExit('FAIL: ' + label)
        print('PASS: ' + label)
    require(os.name == 'nt' and ROOT.name.lower() == 'ceat_v1.0.0', 'CEAT project directory')
    require((ROOT / '.env').is_file(), 'Project .env exists')
    from src.COMMON.config import get_config_manager, _parse_env_file
    expected = (Path(os.environ.get('PROGRAMDATA', 'C:/ProgramData')) / 'CEAT/config/secrets.env').resolve()
    require(expected.is_file(), 'CEAT external secrets file exists')
    project = _parse_env_file(ROOT / '.env')[0]
    secret = _parse_env_file(expected)[0]
    overrides = sorted(k for k in os.environ if k in project or k in secret or k.startswith(('APOLLO_', 'POSTGRES_', 'PG', 'CEAT_SECRETS_FILE')) or k in {'DATA_BACKEND','DEPLOYMENT','MONGODB_FALLBACK_ENABLED','MONGODB_MIGRATION_MODE','MEDIA_ROOT','AUTH_DB_PATH','INSPECTION_OUTBOX_PATH','PROJECT_ROOT'})
    require(not overrides, 'No inherited configuration overrides' + (': ' + ', '.join(overrides) if overrides else ''))
    manager = get_config_manager(ROOT, force_reload=True)
    cfg = manager.config
    runtime = Path('D:/CEAT_Runtime').resolve()
    require(manager.secrets_path.resolve() == expected, 'CEAT secrets location')
    require(cfg.paths.runtime_root.resolve() == runtime, 'CEAT runtime root')
    require(cfg.paths.resource_media_root.resolve() == (ROOT/'media').resolve(), 'CEAT resource media')
    for key in ('media_root','model_dir','capture_dir','output_dir','recipe_backup_dir','validation_report_dir','logs_dir'):
        p = getattr(cfg.paths, key).resolve()
        require(p.is_relative_to(runtime), key + ' isolated')
    for key,p in [('security DB',cfg.security.database_path),('inspection outbox',cfg.inspection.outbox_path)]:
        require(p.resolve().is_relative_to(runtime), key+' isolated')
    require(cfg.database.name == 'EyresQC_CEAT', 'Legacy database name isolated')
    require(not cfg.deployment_mode, 'Offline deployment mode')
    require(cfg.security.enabled, 'Authentication enabled')
    raw = cfg.raw
    for k,v in {'POSTGRES_DB_NAME':'eyresqc_ceat','POSTGRES_APP_USER':'ceat_user','POSTGRES_SCHEMA':'apollo','DATA_BACKEND':'POSTGRESQL','POSTGRES_ENABLED':'true','MONGODB_FALLBACK_ENABLED':'false','MONGODB_MIGRATION_MODE':'false','RECIPE_WRITE_TO_PLC':'false','LIVE_LASER_CAPTURE_ENABLED':'false','CAMERA_STATUS_WRITE_ENABLED':'false','LAB_CAMERA_MODE_ENABLED':'false'}.items():
        require(str(raw.get(k,'')).lower()==v.lower(), k+' correct')
    # Refuse URL overrides (query parameters can override connection properties).
    url = str(raw.get('POSTGRES_DATABASE_URL',''))
    try:
        u = urlsplit(url)
        valid = u.scheme in ('postgresql','postgres') and u.hostname=='127.0.0.1' and u.port==5432 and unquote(u.username or '')=='ceat_user' and u.path=='/eyresqc_ceat' and bool(u.password) and not u.query and not u.fragment
    except ValueError:
        valid = False
    require(valid, 'PostgreSQL URL points only to CEAT database and user')
    require(not raw.get('POSTGRES_ADMIN_URL'), 'No inherited admin connection URL')
    capture_source = (ROOT/'src/Pages/capture_settings_tab.py').read_text(encoding='utf-8-sig')
    require('Apollo_share' not in capture_source, 'Legacy capture destination removed')
    for k in ('LAB_CAPTURE_ROOT','LAB_OUTPUT_ROOT','LIVE_LASER_OUTPUT_ROOT','LOCAL_INSPECTION_INPUT'):
        p = Path(str(raw.get(k,'')))
        require((p if p.is_absolute() else runtime/p).resolve().is_relative_to(runtime), k+' isolated')
    require(not any('apollo_share' in str(v).lower() or 'apollo_runtime' in str(v).lower() or 'apollo_patch_pos' in str(v).lower() for v in raw.values()), 'No known Apollo absolute storage paths')
    require(not manager.validation_report.errors, 'Configuration validation (error codes: '+ ', '.join(x.code for x in manager.validation_report.errors)+')')
    if args.connect:
        import psycopg
        with psycopg.connect(url, connect_timeout=5) as conn:
            with conn.cursor() as cur:
                cur.execute('SELECT current_database(), current_user')
                require(cur.fetchone()==('eyresqc_ceat','ceat_user'), 'Actual database and user identity')
    print('ISOLATION CHECK PASS. Hardware commissioning and runtime validation remain separate.')

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        # Do not print connection strings, credentials or raw exception text.
        print('FAIL: '+type(e).__name__+'; inspect configuration locally.')
        sys.exit(1)
