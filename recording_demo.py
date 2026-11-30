"""Guide a real, continuous video demonstration. Does NOT record or fabricate video.

python recording_demo.py --plan-only
python recording_demo.py --port COM6
"""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import zlib

import numpy as np
from audio_format import pack
from board_link import Board
from team_audio import CLASSES,clip_list,get_clip

ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',default='COM6')
    parser.add_argument('--plan-only',action='store_true',help='Print expected counts only; no board access or measured pass')
    args=parser.parse_args()
    if args.plan_only:
        print('PLAN ONLY - NO HARDWARE TEST AND NO VIDEO RECORDING')
        print('16000 Hz, filtered int16 S=1, UART 921600, speed=1, PSRAM then LittleFS SAVE')
        print('Expected: 144 clips, 2304000 samples, 4608000 bytes, 7200 data packets + END, 7199 feature frames')
        print('Feature settings: win=480 (30 ms), hop=320 (20 ms), nfft=512, mels=40, mfcc=0')
        print('Sequence: info -> all clips -> actual summary -> SAVE -> physical unplug/replug -> flash dump/CRC -> open dataset')
        print('Every member appears/speaks. Record externally in one continuous 5-8 minute take.')
        return
    input('Start your continuous recording with the board and team visible. Press Enter when recording is rolling: ')
    started=time.monotonic()
    output=ROOT/'results/video_demo_runs'/datetime.now().strftime('%Y%m%d_%H%M%S')
    output.mkdir(parents=True)
    record={'recording_created_by_this_script':False,'passed':False,'events':[],
            'timestamp_note':'Console offsets are approximate guides only. Read the actual unplug/replug timestamp from the finished video.'}
    def save(): (output/'run.json').write_text(json.dumps(record,indent=2))
    def event(name):
        elapsed=time.monotonic()-started
        record['events'].append({'name':name,'console_elapsed_s':round(elapsed,3)})
        print(f'[{int(elapsed)//60:02d}:{int(elapsed)%60:02d} console] {name}',flush=True)
        save()
    def connect(port):
        board=Board(port,timeout=60)
        board.ser.write_timeout=5
        if hasattr(board.ser,'set_buffer_size'): board.ser.set_buffer_size(rx_size=16*1024*1024,tx_size=128*1024)
        return board
    board=None
    try:
        event('1. INFO: show the connected board, PSRAM and filesystem')
        board=connect(args.port)
        if not board.ping(): raise RuntimeError('No PONG; check port/cable and close Serial Monitor')
        record['info_before']=board.info(); print(json.dumps(record['info_before'],indent=2),flush=True)
        assert record['info_before']['psram_size']>=4608000 and record['info_before']['fs_total']>4608000
        board.close(); board=None
        input('Priyanshi: explain setup and memory. All four members introduce themselves. Press Enter to stream: ')
        event('2. STREAM all 144 Team 4 clips, speed=1 (real time)')
        before=set((ROOT/'results/datasets').glob('video_demo_*'))
        subprocess.run([sys.executable,'-u',str(ROOT/'capture_dataset.py'),'--port',args.port,'--interface','uart',
                        '--tag','video_demo','--store','psram','--save','--show-summary','--pause-before-save'],cwd=ROOT,check=True)
        created=sorted(set((ROOT/'results/datasets').glob('video_demo_*'))-before)
        assert len(created)==1
        capture=created[0]; meta=json.loads((capture/'capture.json').read_text())
        assert meta['completed'] and meta['board']['features']==7199
        record['capture']=str(capture.relative_to(ROOT)); record['board_summary']=meta['board']
        record['save_response']=meta['save_response']
        event('3-4. Actual summary and SAVE completed; keep recording')
        payload=pack(np.concatenate([get_clip(4,c,16000,antialias=True) for c,_ in clip_list(4)]))
        expected=zlib.crc32(payload)&0xffffffff
        assert meta['save_response']['crc']==expected
        input('Camera on board. Press Enter immediately BEFORE physically unplugging ALL power: ')
        event('5. About to unplug - actual video timestamp must be read from footage')
        print('UNPLUG NOW. Show LED off. Wait at least five seconds, then reconnect only COM/UART.',flush=True)
        input('After the physical unplug/replug is visible and complete, press Enter: ')
        event('5. Team reports physical reconnect completed')
        port=input(f'UART port after reconnect [{args.port}]: ').strip() or args.port
        board=connect(port)
        assert board.ping()
        record['info_after']=board.info(); print('INFO AFTER PHYSICAL POWER CYCLE:',flush=True)
        print(json.dumps(record['info_after'],indent=2),flush=True)
        assert record['info_after']['stored']==0 and record['info_after']['where']=='none'
        record['ram_crc_after']=board.crc('psram'); assert record['ram_crc_after']['n']==0
        event('6. dump("flash") and compare against what was sent')
        crc=board.crc('flash'); print('FLASH CRC:',json.dumps(crc),'EXPECTED HEX:',f'{expected:08x}',flush=True)
        assert crc['n']==len(payload) and crc['crc']==expected
        dumped=board.dump('flash')
        assert dumped==payload
        record['flash_crc']=crc; record['flash_sha256']=hashlib.sha256(dumped).hexdigest()
        print(f'EXACT BYTE MATCH: {len(dumped)} bytes, CRC {expected:08x}. RAM recording cleared.',flush=True)
        board.close(); board=None
        event('7. Open the ACTUAL dataset file and show loss counts / frames per class')
        with np.load(capture/'dataset.npz') as data:
            per_class={label:int(np.sum(data['label']==i)) for i,label in enumerate(CLASSES)}
            assert len(data['features'])==7199 and all(n==1176 for n in per_class.values())
            difference=np.abs(data['features']-data['reference_float32'])
            same=np.abs(data['features']-data['reference_quantised'])
            record['form_numbers']={'sampling_rate_hz':16000,'format':'int16','scale':1,'filter':True,
                'storage':'PSRAM, then LittleFS flash','speed':1,'win_samples':480,'hop_samples':320,'nfft':512,'mels':40,'mfcc':0,
                'data_packets':7200,'frames_ok_including_end':meta['board']['frames_ok'],'feature_frames':len(data['features']),
                'bad_crc':meta['board']['bad_crc'],'sequence_gaps':meta['board']['seq_gaps'],
                'compute_avg_us':meta['board']['avg_us'],'compute_max_us':meta['board']['max_us'],
                'mean_original_difference_db':float(difference.mean()),'max_original_difference_db':float(difference.max()),
                'max_same_quantised_difference':float(same.max()),'frames_per_class':per_class,
                'ambiguous_rows_retained':int(np.sum(~data['valid_label'])),
                'unplug_replug_video_timestamp':'REQUIRED: read from the finished video; not known by this script'}
            print('DATASET:',capture/'dataset.npz',flush=True)
            print('SHAPE:',data['features'].shape,'FRAMES PER CLASS:',json.dumps(per_class),flush=True)
            print('ACTUAL FORM NUMBERS:',json.dumps(record['form_numbers'],indent=2),flush=True)
        print('Yash Purwar: explain zero loss, 143 preserved ambiguous rows and original sample positions.',flush=True)
        input('Complete the explanation; keep the take between 5 and 8 minutes. Press Enter to finish the console run: ')
        record['passed']=True; event('DEMO CHECKS PASSED - keep actual video and verify its duration and link')
        print('Evidence:',output/'run.json',flush=True)
        print('This script did not record a video, check who appeared, or verify Drive sharing.',flush=True)
    except Exception as exc:
        record['error']=repr(exc); save(); raise
    finally:
        if board: board.close()


if __name__=='__main__': main()
