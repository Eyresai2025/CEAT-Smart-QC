"""CEAT remaining UI patch, derived from the 2026-12-02 local audit reports.
Run from the CEAT root: python apply_ceat_page_branding.py (preview)
Then: python apply_ceat_page_branding.py --apply
Only audited lines are edited; no application modules are imported or executed.
"""
import argparse
import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tokenize
import difflib
import colorsys

PALETTE = {'#571C86': '#003B71', '#6D2FA0': '#B8460A', '#5B168B': '#003B71', '#6D28D9': '#003B71', '#7C3AED': '#B8460A', '#8B5CF6': '#064C8C', '#D7CAE7': '#CBD5E1', '#6B2AA3': '#064C8C', '#F2ECF8': '#EFF6FF', '#DDD2E8': '#CBD5E1', '#FAF7FD': '#F8FAFC', '#3A2FA3': '#064C8C', '#764BA2': '#064C8C', '#B99BE8': '#94A3B8', '#F5F3FF': '#EFF6FF', '#5B21B6': '#003B71', '#EEE2FA': '#EFF6FF', '#7229AA': '#064C8C', '#681A90': '#B8460A', '#4A1F78': '#003B71', '#2F1757': '#09285A'}
PLAN = {'src/Pages/action_code_plan_page.py': {'60': [{'kind': 'color', 'anchor': 'PURPLE = "#571c86"'}], '129': [{'kind': 'color', 'anchor': 'QLineEdit:focus { border: 1px solid #571c86; background: white; }'}], '158': [{'kind': 'color', 'anchor': 'stop:0 #571c86, stop:1 #3a2fa3);'}], '191': [{'kind': 'color', 'anchor': 'background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #571c86, stop:1 #764ba2);'}], '221': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '654': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '718': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '792': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '802': [{'kind': 'color', 'anchor': 'background: #571c86;'}]}, 'src/Pages/alarm_center_page.py': {'86': [{'kind': 'color', 'anchor': "QLabel#alarmCardValue { font: 800 20px 'Segoe UI'; color: #5B168B; }"}], '94': [{'kind': 'color', 'anchor': 'selection-background-color: #6D2FA0;'}], '97': [{'kind': 'color', 'anchor': 'QLineEdit:focus, QComboBox:focus { border: 1px solid #7C3AED; }'}], '104': [{'kind': 'color', 'anchor': 'selection-color: #5B168B;'}], '114': [{'kind': 'color', 'anchor': 'QPushButton#alarmPrimary { background: #6D2FA0; color: #FFFFFF; border: 1px solid #6D2FA0; }'}], '115': [{'kind': 'color', 'anchor': 'QPushButton#alarmPrimary:hover { background: #5B168B; border-color: #5B168B; }'}], '118': [{'kind': 'color', 'anchor': 'QPushButton#alarmSecondary { background: #FFFFFF; color: #5B168B; border: 1px solid #B99BE8; }'}], '119': [{'kind': 'color', 'anchor': 'QPushButton#alarmSecondary:hover { background: #F5F3FF; border-color: #7C3AED; }'}], '134': [{'kind': 'color', 'anchor': 'color: #5B168B;'}], '163': [{'kind': 'color', 'anchor': 'selection-background-color: #6D2FA0;'}], '173': [{'kind': 'color', 'anchor': 'color: #5B168B;'}], '179': [{'kind': 'color', 'anchor': 'border-color: #7C3AED;'}], '182': [{'kind': 'color', 'anchor': 'background: #6D2FA0;'}], '184': [{'kind': 'color', 'anchor': 'border-color: #6D2FA0;'}], '187': [{'kind': 'color', 'anchor': 'background: #5B168B;'}], '188': [{'kind': 'color', 'anchor': 'border-color: #5B168B;'}], '237': [{'kind': 'color', 'anchor': 'title_label.setStyleSheet("font:800 15px \'Segoe UI\'; color:#5B168B;")'}], '411': [{'kind': 'text', 'old': 'originating Apollo component', 'new': 'originating CEAT component'}], '1051': [{'kind': 'text', 'old': 'Apollo Tyre Inspection Alarm & Event Report', 'new': 'CEAT Tyre Inspection Alarm & Event Report'}]}, 'src/Pages/annotation_tool.py': {'809': [{'kind': 'color', 'anchor': 'background-color: #571c86;'}], '811': [{'kind': 'color', 'anchor': 'border: 1px solid #571c86;'}], '891': [{'kind': 'text', 'old': 'Apollo Streamlit', 'new': 'CEAT Streamlit'}], '893': [{'kind': 'text', 'old': 'Apollo Streamlit', 'new': 'CEAT Streamlit'}], '1426': [{'kind': 'color', 'anchor': 'background-color: #571c86;'}], '1428': [{'kind': 'color', 'anchor': 'border: 1px solid #571c86;'}], '1433': [{'kind': 'color', 'anchor': 'QPushButton:hover { background-color: #571c86; }'}], '1434': [{'kind': 'color', 'anchor': 'QPushButton:pressed { background-color: #571c86; }'}], '2190': [{'kind': 'color', 'anchor': 'background-color: #571c86;'}], '2192': [{'kind': 'color', 'anchor': 'border: 1px solid #571c86;'}]}, 'src/Pages/axis_status_page.py': {'73': [{'kind': 'color', 'anchor': 'background:#571c86;'}], '226': [{'kind': 'color', 'anchor': 'background:#571c86;'}]}, 'src/Pages/barcode_recall_page.py': {'75': [{'kind': 'color', 'anchor': "QLabel#cardValue { font:800 21px 'Segoe UI'; color:#571C86; }"}], '88': [{'kind': 'color', 'anchor': 'QLineEdit#barcodeInput:focus { border:2px solid #571C86; }'}], '93': [{'kind': 'color', 'anchor': 'QPushButton#primaryButton { background:#571C86; color:#FFFFFF; border:none; }'}], '111': [{'kind': 'color', 'anchor': 'QTabBar::tab:selected { background:#571C86; color:#FFFFFF; }'}], '869': [{'kind': 'color', 'anchor': 'color = "#027A48" if result == "ACCEPT" else "#B42318" if result == "REJECT" else "#571C86"'}]}, 'src/Pages/capture_settings_tab.py': {'82': [{'kind': 'color', 'anchor': 'arrow_color = QColor("#6d2fa0")'}], '150': [{'kind': 'color', 'anchor': 'background: #6d2fa0;'}], '152': [{'kind': 'color', 'anchor': 'border: 1px solid #6d2fa0;'}], '161': [{'kind': 'color', 'anchor': 'background: #5b168b;'}], '162': [{'kind': 'color', 'anchor': 'border-color: #5b168b;'}], '171': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '199': [{'kind': 'color', 'anchor': 'palette.setColor(QPalette.Button, QColor("#6d2fa0"))'}], '201': [{'kind': 'color', 'anchor': 'palette.setColor(QPalette.Highlight, QColor("#6d2fa0"))'}], '1000': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '1024': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '1039': [{'kind': 'color', 'anchor': 'background: #6d2fa0;'}], '1063': [{'kind': 'color', 'anchor': 'background: #6d2fa0;'}], '1823': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '1837': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '1842': [{'kind': 'color', 'anchor': 'color: #6d2fa0;'}], '1852': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '1860': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '1870': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '1892': [{'kind': 'color', 'anchor': 'border-left: 3px solid #6d2fa0;'}], '1907': [{'kind': 'color', 'anchor': 'selection-background-color: #6d2fa0;'}], '1930': [{'kind': 'color', 'anchor': 'selection-background-color: #6d2fa0;'}], '1949': [{'kind': 'color', 'anchor': 'background: #6d2fa0;'}], '1951': [{'kind': 'color', 'anchor': 'border: 1px solid #6d2fa0;'}], '1956': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '1984': [{'kind': 'color', 'anchor': 'background: #6d2fa0;'}], '1985': [{'kind': 'color', 'anchor': 'border: 1px solid #6d2fa0;'}], '2028': [{'kind': 'color', 'anchor': 'selection-background-color: #6d2fa0;'}], '2041': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '2057': [{'kind': 'color', 'anchor': 'selection-background-color: #6d2fa0;'}], '3158': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '3166': [{'kind': 'color', 'anchor': 'background: #6d2fa0;'}]}, 'src/Pages/dashboard.py': {'147': [{'kind': 'color', 'anchor': 'def __init__(self, title: str, value: str, subtitle: str = "", accent="#571c86", parent=None):'}], '329': [{'kind': 'color', 'anchor': 'selection-background-color: #7C3AED;'}], '335': [{'kind': 'color', 'anchor': 'border: 1px solid #7C3AED;'}], '379': [{'kind': 'color', 'anchor': 'background:#571c86; color:#fff;'}], '488': [{'kind': 'color', 'anchor': 'selection-background-color: #7C3AED;'}], '550': [{'kind': 'color', 'anchor': 'self.card_skus = StatCard("SKUs", "0", "Unique SKUs", accent="#8b5cf6")'}], '647': [{'kind': 'text', 'old': 'Apollo_Dashboard_Report_', 'new': 'CEAT_Dashboard_Report_'}], '664': [{'kind': 'text', 'old': 'Apollo Dashboard Report', 'new': 'CEAT Dashboard Report'}], '666': [{'kind': 'text', 'old': 'Apollo Dashboard Report', 'new': 'CEAT Dashboard Report'}], '730': [{'kind': 'text', 'old': 'Apollo Tyres - Dashboard', 'new': 'CEAT Tyres - Dashboard'}], '746': [{'kind': 'text', 'old': 'Apollo Dashboard"', 'new': 'CEAT Dashboard"'}], '766': [{'kind': 'color', 'anchor': 'background:#571c86; color:#ffffff;'}], '767': [{'kind': 'color', 'anchor': 'border:1px solid #571c86;'}], '841': [{'kind': 'color', 'anchor': 'QPushButton:checked{background:#571c86;color:#fff;border:1px solid #571c86;}'}]}, 'src/Pages/demo_page.py': {'38': [{'kind': 'color', 'anchor': 'background:#571c86;'}]}, 'src/Pages/device_page.py': {'84': [{'kind': 'color', 'anchor': 'arrow_color = QColor("#6D28D9")'}], '140': [{'kind': 'text', 'old': 'Apollo Camera Live Preview', 'new': 'CEAT Camera Live Preview'}], '159': [{'kind': 'color', 'anchor': 'QPushButton:hover { border-color: #7C3AED; color: #5B21B6; }'}], '298': [{'kind': 'color', 'anchor': 'background: #6D28D9;'}], '300': [{'kind': 'color', 'anchor': 'border-color: #6D28D9;'}], '381': [{'kind': 'color', 'anchor': 'selection-background-color: #7C3AED;'}], '396': [{'kind': 'color', 'anchor': 'border: 1px solid #7C3AED;'}], '437': [{'kind': 'color', 'anchor': 'border-color: #8B5CF6;'}], '452': [{'kind': 'color', 'anchor': 'background: #6D28D9;'}], '454': [{'kind': 'color', 'anchor': 'border-color: #6D28D9;'}], '524': [{'kind': 'color', 'anchor': 'background: #6D28D9;'}], '525': [{'kind': 'color', 'anchor': 'border-color: #6D28D9;'}], '952': [{'kind': 'color', 'anchor': 'border: 2px solid #8B5CF6;'}], '1042': [{'kind': 'text', 'old': 'Apollo skips them', 'new': 'CEAT skips them'}]}, 'src/Pages/inspection_history_page.py': {'86': [{'kind': 'color', 'anchor': "QLabel#cardValue { font: 800 22px 'Segoe UI'; color: #571C86; }"}], '101': [{'kind': 'color', 'anchor': 'QPushButton#primaryButton { background: #571C86; color: white; border: none; }'}], '124': [{'kind': 'color', 'anchor': 'QTabBar::tab:selected { background: #571C86; color: white; }'}], '848': [{'kind': 'text', 'old': 'Apollo Tyre Inspection Inspection Report', 'new': 'CEAT Tyre Inspection Report'}]}, 'src/Pages/lab_camera_mode_page.py': {'134': [{'kind': 'color', 'anchor': 'header.setStyleSheet("QFrame#LabHeader { background:#571C86; border-radius:12px; border:none; }")'}], '202': [{'kind': 'color', 'anchor': '"color:#571C86; font:800 12px \'Segoe UI\'; border:none; background:transparent;"'}], '238': [{'kind': 'color', 'anchor': 'selection-background-color:#EEE2FA; selection-color:#571C86;'}], '283': [{'kind': 'color', 'anchor': 'cam_title.setStyleSheet("font:800 13px \'Segoe UI\'; color:#571C86; background:transparent; border:none;")'}], '378': [{'kind': 'color', 'anchor': 'self.save_camera_btn.setStyleSheet("QPushButton {background:#571C86;color:white;border:none;border-radius:7px;padding:0 17px;font:700 11px \'Segoe UI\';} QPushButton:hover'}], '410': [{'kind': 'color', 'anchor': 'QPushButton#LabBrowseCapture {background:#FFFFFF;color:#5B168B;'}], '438': [{'kind': 'color', 'anchor': 'log_title.setStyleSheet("font:800 12px \'Segoe UI\';color:#571C86;border:none;background:transparent;")'}], '476': [{'kind': 'color', 'anchor': '(self.open_output_btn, "#571C86", "#6B2AA3"),'}]}, 'src/Pages/laser_capture_tab.py': {'59': [{'kind': 'color', 'anchor': 'PURPLE = "#6d2fa0"'}], '60': [{'kind': 'color', 'anchor': 'PURPLE_DARK = "#5b168b"'}], '172': [{'kind': 'color', 'anchor': 'background: #6d2fa0;'}], '174': [{'kind': 'color', 'anchor': 'border: 1px solid #6d2fa0;'}], '183': [{'kind': 'color', 'anchor': 'background: #5b168b;'}], '184': [{'kind': 'color', 'anchor': 'border-color: #5b168b;'}], '193': [{'kind': 'color', 'anchor': 'color: #5b168b;'}], '221': [{'kind': 'color', 'anchor': 'palette.setColor(QPalette.Button, QColor("#6d2fa0"))'}], '223': [{'kind': 'color', 'anchor': 'palette.setColor(QPalette.Highlight, QColor("#6d2fa0"))'}]}, 'src/Pages/new_sku_page.py': {'246': [{'kind': 'color', 'anchor': 'background:#571c86;'}], '464': [{'kind': 'color', 'anchor': '"font:800 18px \'Segoe UI\'; color:#571c86; background:transparent;"'}], '481': [{'kind': 'color', 'anchor': '"font:700 10pt \'Segoe UI\'; color:#571c86; background:transparent;"'}], '534': [{'kind': 'color', 'anchor': '"QPushButton { background:#ffffff; color:#571c86; "'}], '540': [{'kind': 'color', 'anchor': '"QPushButton { background:#571c86; color:#ffffff; border:none; "'}], '691': [{'kind': 'color', 'anchor': "QHeaderView::section { background:#f2ecf8; color:#571c86; border:none; border-bottom:1px solid #ddd2e8; padding:8px; font:700 10pt 'Segoe UI'; }"}], '694': [{'kind': 'color', 'anchor': 'QPushButton#Primary { background:#571c86; color:white; border:none; }'}], '696': [{'kind': 'color', 'anchor': 'QPushButton#Secondary { background:white; color:#571c86; border:1px solid #d7cae7; }'}], '705': [{'kind': 'color', 'anchor': 'title.setStyleSheet("font:800 20px \'Segoe UI\'; color:#571c86;")'}], '722': [{'kind': 'color', 'anchor': 'sku_lbl.setStyleSheet("font:800 11pt \'Segoe UI\'; color:#571c86;")'}], '1243': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '1255': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '1275': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '1311': [{'kind': 'color', 'anchor': 'selection-color: #571c86;'}], '1325': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '1337': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '1355': [{'kind': 'color', 'anchor': 'background: #571c86;'}], '1373': [{'kind': 'color', 'anchor': 'bg, hover, fg, border = "#571c86", "#6b2aa3", "#ffffff", "none"'}], '1379': [{'kind': 'color', 'anchor': 'bg, hover, fg, border = "#ffffff", "#faf7fd", "#571c86", "1px solid #d7cae7"'}], '2067': [{'kind': 'color', 'anchor': 'text_color = "#571c86"'}], '2072': [{'kind': 'color', 'anchor': 'bottom_border = "2px solid #571c86" if active else "2px solid transparent"'}], '2088': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '2256': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '2258': [{'kind': 'color', 'anchor': 'border-bottom: 2px solid #571c86;'}], '2272': [{'kind': 'color', 'anchor': 'QPushButton:hover { color: #571c86; }'}], '2367': [{'kind': 'color', 'anchor': 'color: #571c86;'}], '3235': [{'kind': 'text', 'old': 'Example: Apollo Amazer 4G', 'new': 'Example: CEAT tyre model'}], '3250': [{'kind': 'text', 'old': 'Example: APOLLO-*', 'new': 'Example: CEAT-*'}], '5499': [{'kind': 'color', 'anchor': 'color: #571c86;'}]}, 'src/Pages/recipe_management_page.py': {'122': [{'kind': 'color', 'anchor': 'background:#571c86;'}], '144': [{'kind': 'color', 'anchor': 'color:#571c86;'}], '205': [{'kind': 'color', 'anchor': 'color:#571c86;'}], '219': [{'kind': 'color', 'anchor': 'color:#571c86;'}], '243': [{'kind': 'color', 'anchor': 'border:2px solid #571c86;'}], '258': [{'kind': 'color', 'anchor': 'color:#571c86;'}], '969': [{'kind': 'text', 'old': 'remains Apollo internal identity', 'new': 'remains CEAT internal identity'}]}, 'src/Pages/roi_px_mm_tool.py': {'121': [{'kind': 'color', 'anchor': 'border-color: #7c3aed;'}]}, 'src/Pages/test_mode_page.py': {'203': [{'kind': 'color', 'anchor': 'border-color: #7C3AED;'}], '206': [{'kind': 'color', 'anchor': 'background: #6D28D9;'}], '207': [{'kind': 'color', 'anchor': 'border-color: #6D28D9;'}], '216': [{'kind': 'color', 'anchor': 'background: #6D28D9;'}], '218': [{'kind': 'color', 'anchor': 'border: 1px solid #6D28D9;'}], '247': [{'kind': 'color', 'anchor': 'border-color: #7C3AED;'}], '281': [{'kind': 'color', 'anchor': 'background: #7C3AED;'}], '307': [{'kind': 'color', 'anchor': 'accent.setStyleSheet("background:#6D28D9; border:none; border-radius:2px;")'}], '384': [{'kind': 'color', 'anchor': 'background:#6D28D9;'}], '462': [{'kind': 'color', 'anchor': 'color:#6D28D9;'}], '1167': [{'kind': 'text', 'old': 'export Apollo alarm/event records', 'new': 'export CEAT alarm/event records'}]}, 'src/Pages/user_management_page.py': {'97': [{'kind': 'color', 'anchor': 'color:#571C86;'}], '109': [{'kind': 'color', 'anchor': 'background:#571C86;'}], '124': [{'kind': 'color', 'anchor': 'color:#571C86;'}], '125': [{'kind': 'color', 'anchor': 'border:1px solid #571C86;'}], '158': [{'kind': 'color', 'anchor': 'QLineEdit:focus, QComboBox:focus { border:1px solid #571C86; }'}], '224': [{'kind': 'text', 'old': 'Create Apollo User', 'new': 'Create CEAT User'}], '759': [{'kind': 'color', 'anchor': 'item.setForeground(QColor("#571C86"))'}]}, 'src/COMMON/full_hardware_check.py': {'1080': [{'kind': 'color', 'anchor': "QMessageBox QPushButton { min-width:92px; min-height:32px; border-radius:7px; border:1px solid #6D28D9; background:#6D28D9; color:#FFFFFF; font:700 10px 'Segoe UI'; }"}], '1132': [{'kind': 'text', 'old': 'another Apollo feature owns hardware', 'new': 'another CEAT feature owns hardware'}]}, 'src/Pages/login_window_pyqt6.py': {'229': [{'kind': 'text', 'old': 'ApolloSmartQC', 'new': 'CEATSmartQC'}], '237': [{'kind': 'text', 'old': 'Apollo Tyres', 'new': 'CEAT Tyres'}], '238': [{'kind': 'text', 'old': 'Apollo.ico', 'new': 'CEAT.ico'}], '295': [{'kind': 'text', 'old': 'Apollo Smart Tyre Inspection', 'new': 'CEAT Smart Tyre Inspection'}], '350': [{'kind': 'text', 'old': 'Sign in to Apollo', 'new': 'Sign in to CEAT'}], '484': [{'kind': 'text', 'old': 'Apollo_white-removebg-preview.png', 'new': 'ceat_logo_white.png'}]}, 'src/Pages/repeatability_page.py': {'530': [{'kind': 'text', 'old': 'Run Apollo from its Python environment', 'new': 'Run CEAT from its Python environment'}]}}

HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")

def recolor(line):
    return HEX.sub(lambda m: PALETTE.get(m.group().upper(), m.group()), line)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read_source(path):
    raw = path.read_bytes()
    encoding = tokenize.detect_encoding(io.BytesIO(raw).readline)[0]
    return raw, raw.decode(encoding), encoding

def norm(s):
    return ' '.join(s.split())

def patch_source(text, edits, filename):
    lines = text.splitlines(keepends=True)
    for num_s, rules in sorted(edits.items(), key=lambda x:int(x[0])):
        num = int(num_s)
        if num > len(lines):
            raise ValueError(f'{filename}:{num}: source line missing')
        line = lines[num-1]
        for rule in rules:
            if rule['kind'] == 'color':
                # PowerShell Format-List may wrap long lines, so use the
                # complete first printed fragment as a prefix guard.
                anchor = norm(rule['anchor'])
                current = norm(line)
                if current.startswith(anchor):
                    line = recolor(line)
                elif current.startswith(norm(recolor(anchor))):
                    pass  # already applied
                else:
                    raise ValueError(f'{filename}:{num}: colour audit no longer matches; regenerate audit')
            else:
                old,new = rule['old'],rule['new']
                if old in line and line.count(old)==1:
                    line = line.replace(old,new,1)
                elif old not in line and new in line:
                    pass  # already applied
                else:
                    raise ValueError(f'{filename}:{num}: branding audit no longer matches')
        lines[num-1] = line
    return ''.join(lines)

def residual(root):
    """Heuristic report only; purples can be meaningful chart/defect colours."""
    report=[]
    for base in ('src/Pages','src/UI','src/COMMON/ui6','src/models/apollo_inference'):
        for p in sorted((root/base).rglob('*.py')):
            if any(s in p.stem for s in ('_12_10','_14_10','_swamy')):
                continue
            try:
                p.resolve().relative_to(root)
                _,text,_=read_source(p)
            except (OSError,UnicodeError,ValueError,SyntaxError):
                continue
            for num,line in enumerate(text.splitlines(),1):
                matches=[]
                for m in HEX.finditer(line):
                    r,g,b=(int(m.group()[i:i+2],16)/255 for i in (1,3,5))
                    h,s,v=colorsys.rgb_to_hsv(r,g,b)
                    if 250 <= h*360 <= 325 and s >= .08:
                        matches.append(m.group())
                if matches:
                    report.append(f'{p.relative_to(root)}:{num}: {", ".join(matches)}')
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true',help='Back up and write reviewed changes')
    args=parser.parse_args()
    root=Path.cwd().resolve()
    if root.name.casefold()!='ceat_v1.0.0' or not (root/'GUI.py').is_file() or not (root/'src/COMMON/branding.py').is_file():
        sys.exit('STOP: run only from the CEAT_v1.0.0 project folder.')
    changes=[]; errors=[]
    for rel,edits in PLAN.items():
        path=root/rel
        try:
            if path.resolve() != path: raise ValueError('symlink/junction path rejected')
            raw,text,enc=read_source(path)
            patched=patch_source(text,edits,rel)
            # Syntax validation in memory: no application execution.
            compile(patched,rel,'exec')
            if text!=patched:
                new=patched.encode(enc)
                changes.append((path,raw,new,text,patched))
                count=sum(a!=b for a,b in zip(text.splitlines(),patched.splitlines()))
                print(f'{rel}: {count} line(s) to update')
            else:
                print(f'{rel}: already updated')
        except (OSError,ValueError,UnicodeError,SyntaxError) as exc:
            errors.append(f'{rel}: {exc}')
    if errors:
        print('\nSTOP: no files changed. Resolve the following audit mismatches:')
        print('\n'.join(errors)); return 1
    print(f'\n{len(changes)} file(s) need updates; {len(PLAN)} checked and syntax-validated.')
    if not args.apply:
        print('PREVIEW ONLY. No project files modified. Run again with --apply to write changes.')
        return 0
    if not changes:
        print('No changes required.')
    else:
        backup=root/('_ceat_branding_backup_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
        backup.mkdir()
        for path,raw,new,old_text,new_text in changes:
            rel=path.relative_to(root); dest=backup/rel; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(raw)
        (backup/'changes.diff').write_text(''.join(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile=str(p.relative_to(root)),tofile=str(p.relative_to(root)))) for p,_,__,old,new in changes),encoding='utf-8')
        if any(p.read_bytes()!=raw for p,raw,*_ in changes):
            sys.exit('STOP: a source changed during review; no patch written.')
        written=[]
        try:
            for p,raw,new,*_ in changes:
                temp=p.with_name(p.name+'.ceat_patch_tmp')
                if temp.exists(): raise FileExistsError(temp)
                try:
                    temp.write_bytes(new)
                    os.replace(temp,p)
                    written.append((p,raw))
                finally:
                    if temp.exists(): temp.unlink()
            for p,_,new,*_ in changes:
                actual=p.read_bytes()
                if digest(actual)!=digest(new): raise ValueError(f'Write verification failed: {p}')
                compile(actual,str(p),'exec')
        except Exception:
            for p,raw in reversed(written): p.write_bytes(raw)
            print('Patch failed; written files restored from original bytes. Backups:',backup)
            raise
        print('APPLY PASS. Backups and exact diff:',backup)
    remaining=residual(root)
    report=root/'CEAT_remaining_purple_review.txt'
    report.write_text('Review only: not all purple colours are branding.\n'+'\n'.join(remaining)+'\n',encoding='utf-8')
    print(f'Residual colour candidates: {len(remaining)}; see {report.name}')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
