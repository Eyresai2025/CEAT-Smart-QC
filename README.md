<p align="center">
  <img src="media/img/ceat_logo.png" alt="CEAT logo" width="240">
</p>

# CEAT Smart QC+

**Industrial AI-powered tyre inspection | EyRes.AI**

![Version](https://img.shields.io/badge/version-1.0.0-blue) ![Python](https://img.shields.io/badge/Python-3.11-blue) ![Database](https://img.shields.io/badge/PostgreSQL-17-blue) ![Status](https://img.shields.io/badge/status-offline%20validated-orange)

## Overview

CEAT Smart QC+ is a Windows desktop application for industrial tyre inspection. It combines a PyQt interface, SKU-based engineering workflows, computer vision, line-scan image acquisition, PLC integration and inspection data management. The CEAT installation uses its own source tree, Python environment, database, authentication storage and runtime directories.

**Release status:** v1.0.0 offline baseline, validated on 2 December 2026. Hardware commissioning, model inference and production qualification remain pending. The application is not approved for unattended production operation at this stage.

## Application modules

| Module | Purpose |
| --- | --- |
| System Monitor | Component health, alarms and system readiness |
| Live | Inspection progress and five-zone tyre result visualization |
| Device | Camera/device configuration and diagnostics |
| Capture | Image acquisition and engineering capture workflows |
| Axis Status | PLC axis status and readiness visualization |
| Run New SKU | SKU onboarding and engineering workflow |
| Recipe Management | Inspection recipe management |
| Laser Measurement | Laser-based measurement workflow |
| OSC Page | Defect/action catalog workflow |
| Dashboard | Inspection statistics and operational overview |
| Inspection History | Review recorded inspection results |
| Data Recall | Retrieve saved inspection information and assets |
| Annotation Tool | Image annotation for AI engineering |
| Inference | AI model inference workflow |
| User Management | User accounts and role-based access management |

All 15 pages were reported to open successfully during offline GUI testing. This is not a claim that every underlying operation was exercised.

## System architecture

```mermaid
flowchart TD
    A[CEAT desktop GUI] --> B[Authentication and authorization]
    A --> C[Inspection and SKU workflows]
    C --> D[Offline sample images]
    C --> E[Hardware acquisition - commissioning pending]
    E --> F[Lucid line-scan cameras / Siemens PLC]
    E --> G[Laser measurement]
    D --> H[Image processing and AI inference]
    F --> H
    H --> I[Inspection results]
    G --> I
    I --> J[PostgreSQL persistence]
    I --> K[Local inspection outbox]
    K --> J
    I --> L[Dashboard and history]
```

The intended inspection workflow covers Sidewall 1, Sidewall 2, Innerwall, Tread and Bead. Model weights, thresholds, recipes, templates and calibration data must be provisioned and validated for the relevant SKU and inspection zone. Offline startup does not initialize PLC, camera or laser hardware or load the production AI models.

## Technology stack

| Area | Technology |
| --- | --- |
| Desktop application | Python 3.11, PyQt5/PyQt6 |
| Computer vision | OpenCV, NumPy, PatchCore/SubPatch inference components |
| GPU | PyTorch 2.9.1 + CUDA 12.8, ONNX Runtime GPU |
| Industrial interfaces | LUCID Arena SDK, Siemens PLC / python-snap7 |
| Persistence | PostgreSQL 17, local SQLite security and outbox storage |
| Source control | Git |

Validated workstation: Windows, Python 3.11.0, NVIDIA GeForce RTX 5060, NumPy 1.26.4, OpenCV 4.11.0 and Arena API 2.7.0. ONNX providers were detected; actual model execution is pending.

## Repository layout

```text
CEAT-Smart-QC/
├── GUI.py                       # Desktop application entry point
├── src/                         # Application modules and shared services
├── database/                    # Database schema and supporting assets
├── docs/                        # Engineering documentation (review legacy material)
├── img/                         # Application image resources
├── media/img/                   # UI resources, logos and icons
├── tests/                       # Automated tests
├── tools/                       # Setup, diagnostics and validation utilities
├── .env.example                 # Configuration template; no live credentials
├── prepare_ceat_local.py         # Local configuration preparation
├── check_ceat_isolation.py       # Configuration and DB identity validation
├── Run_CEAT_Postgres_Setup.bat   # CEAT database setup entry point
├── Run_CEAT_GUI.bat              # Offline launcher with safety checks
├── requirements-ceat.txt        # Environment dependency snapshot
├── ceat_constraints.txt         # Dependency constraints
├── requirements-laser.txt       # Laser measurement dependencies
├── requirements-postgres.txt    # PostgreSQL dependencies
└── README.md
```

## Local installation and configuration

The following describes the validated workstation configuration. A clean-machine installation has not yet been qualified. Obtain the approved SDK installers, dependency packages and any necessary model assets from your engineering team.

### 1. Python environment

From Anaconda Prompt at the project root:

```bat
conda create --prefix "%CD%\.conda" python=3.11.0 -y
conda activate "%CD%\.conda"
python -m pip install torch==2.9.1 torchvision==0.24.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements-ceat.txt -c ceat_constraints.txt
python -m pip install -r requirements-laser.txt -c ceat_constraints.txt
python -m pip check
```

Install the authorized LUCID Arena native SDK and matching Arena API wheel separately. On the validated workstation, Arena API 2.7.0 required a local compatibility correction in its version lookup because the installed pip rejected `pip show -V`. This is not an official SDK patch. Verify imports before launching.

### 2. Database and runtime isolation

An authorized PostgreSQL administrator must provision a dedicated database and non-superuser login. Do not reuse other projects' application credentials or databases.

| Resource | Validated local setting |
| --- | --- |
| Source directory | `D:\CEAT_v1.0.0` |
| Runtime root | `D:\CEAT_Runtime` |
| PostgreSQL database | `eyresqc_ceat` |
| PostgreSQL application role | `ceat_user` |
| PostgreSQL schema | `apollo` (retained internal compatibility identifier) |
| Runtime media | `D:\CEAT_Runtime\media` |
| Security database | `D:\CEAT_Runtime\data\security\ceat_security.db` |
| External secrets | `%PROGRAMDATA%\CEAT\config\secrets.env` |

Prepare the configuration using:

```bat
python prepare_ceat_local.py
python check_ceat_isolation.py --connect
```

Use the dedicated CEAT database password when prompted. Review the CEAT database setup launcher and its underlying scripts before running schema initialization; verify the target database and application role before any write. Create the first application administrator using `python tools\create_admin_user.py` after confirming the configured security database is the CEAT database. Never publish credentials or local configuration files.

### 3. Offline application startup

Keep deployment mode disabled. Close other inspection applications and disconnect industrial hardware before starting.

```bat
conda activate "%CD%\.conda"
python check_ceat_isolation.py --connect
Run_CEAT_GUI.bat
```

Confirm the launcher safety prompt only when hardware is disconnected. The isolation check must pass. Hardware readiness alarms are expected during offline testing and must not be bypassed.

## Validation status

| Check | Status |
| --- | --- |
| Dependency and SDK imports | Passed |
| CUDA tensor execution | Passed |
| Database/user identity and runtime isolation | Passed |
| Application authentication | Passed |
| Offline application startup | Passed |
| All 15 GUI pages opened | User-confirmed |
| AI model execution and threshold compatibility | Pending |
| Inspection result persistence end-to-end | Pending |
| Camera, PLC and laser commissioning | Pending |
| Production acceptance and qualification | Pending |

## Data protection and engineering notes

- Keep live `.env` files, external secrets, security databases, logs, captures, model weights and customer data out of Git.
- Use only authorized model assets and sample images. Model compatibility testing does not establish CEAT defect detection accuracy.
- Existing internal identifiers such as the `apollo` schema and `APOLLO_*` configuration names are retained for compatibility. Do not perform global renaming without regression testing.
- Use CEAT-specific launchers and keep hardware disabled until a controlled commissioning plan is approved.
- Review inherited engineering documents and diagrams before distributing them as CEAT documentation.

## Release baseline

- Application version: **1.0.0**
- Offline baseline tag: **`v1.0.0-offline`**
- Baseline commit: **`b202010`**

Developed by **EyRes.AI** for authorized industrial inspection use. Follow the organization's source-code, asset licensing and data-handling policies.
