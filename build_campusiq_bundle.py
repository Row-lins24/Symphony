#!/usr/bin/env python3
"""Build a documented, privacy-conscious archive of the CampusIQ project."""

from collections import Counter
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "CampusIQ_Full_Project.zip"
ARCHIVE_ROOT = "CampusIQ_Complete_Project"

PROJECT_PATHS = (
    "CampusIQ_Database_Design",
    "CampusIQ_PDFs",
    "CampusIQ_Platform",
    "google_drive",
    "CampusIQ_Project_Proposal_REFINED.txt",
    "CampusIQ_UML_Design_Package_REFINED.txt",
    "generate_ddd_pdf.py",
    "generate_pdfs.py",
    "generate_requirements_pdfs.py",
    "build_campusiq_bundle.py",
)

EXCLUDED_DIRS = {
    ".git",
    "node_modules",
    "__pycache__",
    "dist",
    "build",
    "coverage",
    ".venv",
}
EXCLUDED_FILES = {
    "CampusIQ_Standalone_Project.zip",  # superseded by this complete bundle
    "CampusIQ_Full_Project.zip",  # never nest a previous archive inside itself
    "seed_reviewed.sql",  # contains named institutional accounts; not required to run the app
}

README = """# CampusIQ — complete project bundle

This archive gathers the CampusIQ application scaffold, supporting design artifacts,
proposal/UML documents, generated PDFs, and the original project-source text files
that were available in the workspace. Original documents are preserved alongside
refinements; they are not overwritten.

## Start the application

1. Install Node.js 20 or newer.
2. Open a terminal in `CampusIQ_Platform/`.
3. Run `npm ci`, then `npm run dev`.
4. Open the Vite URL printed in the terminal (normally `http://localhost:5173`).

The app defaults to demo mode and uses synthetic fixtures. Do not switch to production
mode without completing `CampusIQ_Platform/SETUP_CHECKLIST.md`, configuring team-owned
services, and completing institutional/privacy review. No live Supabase project,
Google OAuth credentials, production course catalogue, or model endpoint is included.

## Contents

- `CampusIQ_Platform/` — runnable React/Vite + Node/tRPC application, R1 migrations,
  tests, setup checklist, `.env.example`, and platform guide.
- `CampusIQ_Database_Design/` — database design references, RLS implementation/tests,
  technical decisions, privacy controls, and design PDFs.
- `CampusIQ_PDFs/` — generated proposal, UML, requirements, consent/interview, and
  database deliverables.
- `google_drive/` — original proposal and UML source text files; newer/refined copies
  are included separately at the bundle root.
- `CampusIQ_Project_Proposal_REFINED.txt` and
  `CampusIQ_UML_Design_Package_REFINED.txt` — refined project-authority documents.
- `generate_*.py`, `build_campusiq_bundle.py` — source scripts for documentation and
  archive generation. PDF generation scripts require Python and ReportLab; install via
  `python -m pip install -r requirements-docs.txt`.
- `MANIFEST.md` — contents overview, file counts, and packaging exclusions.

## Environment and privacy safeguards

The archive includes the safe `.env.example` template only. Actual `.env` files,
credentials, service keys, installed dependencies, caches, and build output are omitted.
The reviewed database seed is also deliberately omitted because it contains named
institutional accounts; the working app and RLS tests use synthetic fixtures instead.
No survey/interview participant data is part of this bundle. Treat the original project
source documents as confidential team materials and share them only with authorized
project members.

## Rebuild this bundle

From the extracted archive root, run `python build_campusiq_bundle.py`. The generated
`CampusIQ_Full_Project.zip` is created alongside the script.
"""

REQUIREMENTS = """# Python dependency for rebuilding generated project PDFs
reportlab>=4.0,<5
"""


def is_excluded(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if any(part in EXCLUDED_DIRS for part in relative.parts):
        return True
    if path.name in EXCLUDED_FILES or path.suffix == ".pyc" or path.name.endswith(".tsbuildinfo"):
        return True
    if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
        return True
    return False


def project_files() -> list[Path]:
    files: list[Path] = []
    for entry in PROJECT_PATHS:
        source = ROOT / entry
        if source.is_file():
            if not is_excluded(source):
                files.append(source)
            continue
        if not source.is_dir():
            continue
        for path in source.rglob("*"):
            if path.is_file() and not is_excluded(path):
                files.append(path)
    return sorted(set(files))


def make_manifest(files: list[Path]) -> str:
    counts = Counter(path.relative_to(ROOT).parts[0] for path in files)
    lines = [
        "# CampusIQ bundle manifest",
        "",
        f"Files included: {len(files) + 3} (includes this manifest, bundle README, and requirements-docs.txt).",
        "",
        "## Included areas",
        "",
    ]
    for area, count in sorted(counts.items()):
        lines.append(f"- `{area}/` or `{area}`: {count} files")
    lines.extend(
        [
            "",
            "## Deliberately excluded",
            "",
            "- `node_modules`, Python caches, build output, and `.git` history: install/build artifacts are reproducible and unnecessarily large.",
            "- All real `.env` files and credentials: only `CampusIQ_Platform/.env.example` is included.",
            "- `CampusIQ_Database_Design/seed_reviewed.sql`: it contains named institutional accounts and is not needed to run the synthetic demo or tests.",
            "- The older `CampusIQ_Standalone_Project.zip`: superseded by this complete archive.",
            "- Repository-level unrelated coursework, CVs, and personal images: they are outside the CampusIQ project deliverables.",
            "",
            "The archive root includes `README.md` for setup and privacy notes.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    files = project_files()
    manifest = make_manifest(files)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=8) as archive:
        archive.writestr(f"{ARCHIVE_ROOT}/README.md", README)
        archive.writestr(f"{ARCHIVE_ROOT}/MANIFEST.md", manifest)
        archive.writestr(f"{ARCHIVE_ROOT}/requirements-docs.txt", REQUIREMENTS)
        for path in files:
            archive_name = Path(ARCHIVE_ROOT) / path.relative_to(ROOT)
            archive.write(path, archive_name.as_posix())
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size:,} bytes; {len(files) + 3} files)")


if __name__ == "__main__":
    main()
