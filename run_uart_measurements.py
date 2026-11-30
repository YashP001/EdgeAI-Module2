"""Run remaining authorised UART measurements sequentially, with an audit log."""
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import shutil

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'/('uart_workflow_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
CLI=Path(os.environ.get('ARDUINO_CLI') or shutil.which('arduino-cli') or
         str(Path.home()/'AppData/Local/Programs/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe'))
FQBN='esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,PSRAM=opi,FlashSize=16M,PartitionScheme=custom'


def main():
    OUT.mkdir()
    audit={'port':'COM6','steps':[],'complete':False}
    def execute(label,command):
        print('START',label,flush=True)
        result=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
        raw=result.stdout+'\n'+result.stderr
        clean='\n'.join(line for line in raw.splitlines() if 'MAC:' not in line)
        (OUT/(label+'.log')).write_text(clean,encoding='utf-8')
        audit['steps'].append(dict(label=label,returncode=result.returncode))
        (OUT/'workflow.json').write_text(json.dumps(audit,indent=2))
        print('END',label,'exit',result.returncode,flush=True)
        if result.returncode:
            print(clean[-2000:],flush=True)
            raise RuntimeError(f'{label} failed; later steps not run')
    def python(label,script,*args): execute(label,[sys.executable,'-u',script,*args])
    def upload(label,directory):
        execute(label,[str(CLI),'upload','--fqbn',FQBN,'--port','COM6','--input-dir',str(ROOT/directory),
                       '--verify','doorbell_board_starter'])
    python('fft_25ms','feature_trial.py','--port','COM6','--tag','fft_uart_25ms','--win','400','--hop','160')
    python('fft_mfcc13','feature_trial.py','--port','COM6','--tag','fft_uart_mfcc13','--win','400','--hop','160','--mfcc','13')
    upload('upload_original_dft','build/mission2')
    # The failed slow trial is an observation; its script retains the timeout/lost frames.
    try:
        python('starter_uart','feature_trial.py','--port','COM6','--tag','starter_uart',
               '--firmware-header','reference/features_original.h')
    finally:
        upload('restore_final_firmware','build/mission4')
    python('uart_speed_sweep','rate_sweep.py','--port','COM6','--interface','uart')
    python('gap_event_smoke','capture_dataset.py','--port','COM6','--interface','uart','--tag','uart_gap_smoke',
           '--seconds','6','--skip','10','11','200')
    python('full_deliberate_loss','capture_dataset.py','--port','COM6','--interface','uart','--tag','full_deliberate_loss',
           '--seconds','144','--skip','10','11','200')
    python('int8_scale1','capture_dataset.py','--port','COM6','--interface','uart','--tag','int8_scale1',
           '--fmt','i8','--speed','2')
    python('int8_scale_half','capture_dataset.py','--port','COM6','--interface','uart','--tag','int8_scale_half',
           '--fmt','i8','--scale','0.5','--speed','2')
    python('8k_unfiltered','capture_dataset.py','--port','COM6','--interface','uart','--tag','8k_unfiltered',
           '--fs','8000','--unfiltered','--speed','2')
    python('capacity_uart','memory_capacity.py','--port','COM6','--speed','0')
    python('baseline_uart','capture_dataset.py','--port','COM6','--interface','uart','--tag','baseline',
           '--store','psram','--save')
    python('final_flash_readback','check_saved_flash.py','--port','COM6')
    python('domain_shift','domain_shift.py')
    python('mission2_record','mission2_report.py')
    python('mission3_record','mission3_report.py')
    python('dataset_records','dataset_reports.py')
    audit['complete']=True
    (OUT/'workflow.json').write_text(json.dumps(audit,indent=2))
    print('UART_WORKFLOW_COMPLETE',OUT,flush=True)


if __name__=='__main__': main()
