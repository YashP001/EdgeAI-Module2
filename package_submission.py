"""Build and audit the final hand-in ZIP; refuses unfinished checks."""
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent
STAGING=ROOT.parent/'submission/team_04_module2'
ARCHIVE=ROOT.parent/'team_04_module2.zip'


def main():
    checks=json.loads((ROOT/'results/submission_checks.json').read_text())
    pdf_audit=json.loads((ROOT/'output/pdf/pdf_validation.json').read_text())
    assert checks['technical_checks_passed'], 'Finish measured/physical checks before packaging'
    assert pdf_audit['visually_verified'], 'Render and inspect the latest PDF before packaging'
    assert pdf_audit['pdf_sha256']==hashlib.sha256((ROOT/'output/pdf/team_04_module2_report.pdf').read_bytes()).hexdigest(), 'PDF changed after visual verification'
    assert STAGING.resolve().is_relative_to(ROOT.parent.resolve())
    STAGING.mkdir(parents=True,exist_ok=True)
    for pattern in ['*.py','*.cpp','*.md','requirements*.txt','starter_integrity.json']:
        for source in ROOT.glob(pattern): shutil.copy2(source,STAGING/source.name)
    for name in ['speech_pool.npz','TEAMS.csv','team_04_preview.wav']:
        if (ROOT/name).exists(): shutil.copy2(ROOT/name,STAGING/name)
    for directory in ['doorbell_board_starter','reference','results']:
        shutil.copytree(ROOT/directory,STAGING/directory,dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    shutil.copy2(ROOT/'output/pdf/team_04_module2_report.pdf',STAGING/'team_04_module2_report.pdf')
    shutil.copy2(ROOT/'output/pdf/pdf_validation.json',STAGING/'pdf_validation.json')
    shutil.copy2(ROOT/'output/pdf/layout_audit.json',STAGING/'layout_audit.json')
    baseline=ROOT/checks['baseline_capture']
    shutil.copy2(baseline.parent/'dataset.npz',STAGING/'dataset.npz')
    for profile,source in [('final',ROOT/'build/mission4'),('starter_comparison',ROOT/'build/mission2')]:
        target=STAGING/'firmware_images'/profile
        target.mkdir(parents=True,exist_ok=True)
        for file in source.iterdir():
            if file.is_file() and ((file.suffix=='.bin' and '.merged.' not in file.name) or file.name in ['partitions.csv','build.options.json','flash_args']):
                shutil.copy2(file,target/file.name)
    readme='''# Team 04 - EdgeX: Module 2 submission

Start with team_04_module2_report.pdf, COMMITMENT_MEMO.md, DEMONSTRATION_GUIDE.md and data_card.md. README.md is the original instructor handout. TEAM_REFLECTION.md and LLM_LOG.md disclose the supplied roles/reflection and AI assistance. This assignment is separate from Assignment 1.

The final board firmware is in doorbell_board_starter/ with adjacent partitions.csv. Tools settings are documented in the memo and demonstration guide. The selected connection is COM/UART at 921600 baud, real-time speed=1, filtered 16 kHz int16 S=1. Native USB failures are retained as measured outcomes; UART passed full readback. Do not erase all flash during a normal firmware upload.

dataset.npz is the final clean board dataset (7199 rows). Its original capture metadata and identical copy remain under results/datasets/ at the path in results/submission_checks.json. All 143 ambiguous clip-boundary rows remain saved with label/clip_id=-1. Lossy and alternate-format datasets are separate. All original audio clips remain reproducible with unmodified team_audio.py and speech_pool.npz.

Set up Python from this folder:

```powershell
py -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe board_link.py ports
.\\.venv\\Scripts\\python.exe board_link.py --port COM6 ping
```

Use the actual enumerated port. Keep Serial Monitor closed. See DEMONSTRATION_GUIDE.md for full capture, deliberate-loss and physical-power-cycle commands. To regenerate analysis, run domain_shift.py, mission1_report.py, mission2_report.py, mission3_report.py, dataset_reports.py and final_documents.py in that order. For PDF creation also install requirements-report.txt, run build_report_pdf.py, then render and inspect the result with pdftoppm. Python 3.13 was used for these measurements.

The optional native FFT arithmetic check needs a C++11 compiler: run prepare_fft.py, compile feature_native.cpp to build/feature_native.exe and run check_fft_native.py. The standard Python/board workflow does not require a host C++ compiler.

Prebuilt app/bootloader/partition binaries are under firmware_images/final; the measured starter-comparison binaries are retained separately. run_uart_measurements.py describes the full measurement sequence and expects these two profiles under build/mission4 and build/mission2 respectively; for a fresh rerun, populate those directories from the corresponding firmware_images folders or compile the profiles first. Set ARDUINO_CLI if arduino-cli is not installed on PATH or in Arduino IDE's standard Windows location. Flashing the starter image is only for the recorded slow comparison; restore the final profile afterwards.

MANIFEST.sha256 checks the packaged files. Archive integrity and required artifact checks were performed after packaging. Instructor submission instructions were still to be announced; this package does not itself upload or submit anything to the teacher.
'''
    (STAGING/'START_HERE.md').write_text(readme,encoding='utf-8')
    files=sorted(p for p in STAGING.rglob('*') if p.is_file() and p.name!='MANIFEST.sha256')
    manifest=[]
    for path in files:
        manifest.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+path.relative_to(STAGING).as_posix())
    (STAGING/'MANIFEST.sha256').write_text('\n'.join(manifest)+'\n',encoding='utf-8')
    with zipfile.ZipFile(ARCHIVE,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for file in sorted(STAGING.rglob('*')):
            if file.is_file(): archive.write(file,'team_04_module2/'+file.relative_to(STAGING).as_posix())
    with zipfile.ZipFile(ARCHIVE) as archive:
        assert archive.testzip() is None
        names=archive.namelist()
        required=['team_04_module2_report.pdf','dataset.npz','data_card.md','TEAM_REFLECTION.md','LLM_LOG.md',
                  'doorbell_board_starter/doorbell_board_starter.ino','doorbell_board_starter/features.h',
                  'doorbell_board_starter/partitions.csv','START_HERE.md','results/final_power_cycle.json',
                  'speech_pool.npz','team_audio.py','TEAMS.csv']
        assert all('team_04_module2/'+name in names for name in required)
        assert not any('/.venv/' in name or '/__pycache__/' in name for name in names)
        assert hashlib.sha256(archive.read('team_04_module2/dataset.npz')).hexdigest()==hashlib.sha256((baseline.parent/'dataset.npz').read_bytes()).hexdigest()
    audit=dict(archive=str(ARCHIVE),bytes=ARCHIVE.stat().st_size,entries=len(names),zip_crc_pass=True,
               required_artifacts_present=True,dataset_copy_hash_matches=True,
               sha256=hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),source_data_unchanged=True)
    (ROOT/'results/archive_audit.json').write_text(json.dumps(audit,indent=2))
    print(json.dumps(audit,indent=2))


if __name__=='__main__': main()
