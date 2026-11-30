"""Mission 2: record Team 4 audio, verify RAM, SAVE, and verify flash.

python storage_check.py capture --seconds 3 --port COM5
python storage_check.py capture --seconds 144 --port COM5
After the team physically unplugs/replugs the board:
python storage_check.py verify --manifest results/mission2/storage_TIMESTAMP/manifest.json --confirm-power-cycle
"""
import argparse
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import time
import zlib

import numpy as np
from board_link import Board
from mission1 import pack_audio
from team_audio import clip_list,get_clip

ROOT=Path(__file__).resolve().parent


def save(path,value):
    path.write_text(json.dumps(value,indent=2),encoding='utf-8')


def capture(args):
    if not 0<args.seconds<=144:
        raise ValueError('Capture duration must be between 0 and 144 seconds')
    output=ROOT/'results/mission2'/('storage_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    output.mkdir(parents=True)
    clips=clip_list(4)[:math.ceil(args.seconds)]
    x=np.concatenate([get_clip(4,c,fs=16000,antialias=True) for c,_ in clips])[:round(args.seconds*16000)]
    payload=pack_audio(x,'i16',scale=1.0)
    expected=zlib.crc32(payload)&0xffffffff
    (output/'sent_audio.bin').write_bytes(payload)
    manifest={'team':4,'port':args.port,'fs':16000,'fmt':'i16','scale':1.0,'antialias':True,
              'audio_seconds':len(x)/16000,'samples':len(x),'bytes':len(payload),
              'crc':expected,'crc_hex':f'{expected:08x}','sha256':hashlib.sha256(payload).hexdigest(),
              'clips':[{'clip_id':int(c),'label':label} for c,label in clips],
              'features_enabled':False,'store':'psram','speed':1.0,'samples_per_packet':320,
              'power_cycle_verified':False,'capture_and_save_verified':False}
    save(output/'manifest.json',manifest)
    board=Board(args.port,timeout=30)
    board.ser.write_timeout=5
    try:
        if not board.ping():raise RuntimeError('Board did not answer PING')
        manifest['info_before']=board.info()
        board.free()
        print(f'Streaming {len(x)/16000:g} seconds, {len(payload)} bytes into PSRAM.',flush=True)
        start=time.perf_counter()
        result=board.stream(payload,fs=16000,fmt='i16',scale=1.0,feat=False,store='psram',
                            max_bytes=len(payload),speed=1.0,samples_per_packet=320)
        manifest['stream_wall_seconds']=time.perf_counter()-start
        manifest['board_stream_summary']=result['board']
        manifest['packets_sent']=result['packets_sent']
        manifest['bad_crc_back']=result['bad_crc_back']
        summary=result['board']
        if summary is None:raise RuntimeError('No board summary; refusing to SAVE unverified audio')
        assert summary['why']=='end'
        assert summary['samples']==len(x)
        assert summary['frames_ok']==math.ceil(len(x)/320)+1
        assert summary['stored']==len(payload) and summary['where']=='psram'
        assert result['bad_crc_back']==0
        assert all(summary.get(k,0)==0 for k in ['bad_crc','bad_len','seq_gaps','dup','store_full','uart_errors'])
        save(output/'manifest.json',manifest)
        print('Stream complete, counts and error checks passed. Verifying PSRAM bytes...',flush=True)
        ram_crc=board.crc('psram')
        assert ram_crc['n']==len(payload) and ram_crc['crc']==expected
        assert board.dump('psram')==payload
        manifest['psram_crc']=ram_crc
        print('PSRAM bytes match. Saving and verifying flash...',flush=True)
        saved=board.save()
        assert saved['n']==len(payload) and saved['crc']==expected
        flash_crc=board.crc('flash')
        assert flash_crc['n']==len(payload) and flash_crc['crc']==expected
        assert board.dump('flash')==payload
        manifest['save_response']=saved
        manifest['flash_crc_before_power_cycle']=flash_crc
        manifest['info_after_save']=board.info()
        manifest['capture_and_save_verified']=True
        save(output/'manifest.json',manifest)
        print(f'CAPTURE_SAVE_PASS: {len(payload)} bytes, CRC {expected:08x}.',flush=True)
        print('Manifest:',output/'manifest.json',flush=True)
    except Exception as exc:
        manifest['error']=type(exc).__name__+': '+str(exc)
        save(output/'manifest.json',manifest)
        raise
    finally:board.close()


def verify(args):
    if not args.confirm_power_cycle:
        raise ValueError('Physical unplug/replug must be reported by the team before using --confirm-power-cycle')
    path=args.manifest.resolve()
    manifest=json.loads(path.read_text())
    assert manifest['capture_and_save_verified']
    payload=(path.parent/'sent_audio.bin').read_bytes()
    assert len(payload)==manifest['bytes']
    assert hashlib.sha256(payload).hexdigest()==manifest['sha256']
    board=Board(args.port,timeout=30)
    board.ser.write_timeout=5
    try:
        if not board.ping():raise RuntimeError('Board did not answer PING after reconnection')
        info=board.info()
        assert info['stored']==0 and info['where']=='none','RAM recording has not been cleared as expected after restart'
        ram=board.crc('psram')
        assert ram['n']==0
        flash=board.crc('flash')
        assert flash['n']==manifest['bytes'] and flash['crc']==manifest['crc']
        assert board.dump('flash')==payload
        manifest['info_after_power_cycle']=info
        manifest['psram_crc_after_power_cycle']=ram
        manifest['flash_crc_after_power_cycle']=flash
        manifest['physical_power_cycle_reported_by_team']=True
        manifest['power_cycle_verified']=True
        save(path,manifest)
        print(f'POWER_CYCLE_PASS: flash retained {manifest["bytes"]} identical bytes; RAM recording is gone.',flush=True)
    finally:board.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    recording=sub.add_parser('capture')
    recording.add_argument('--seconds',type=float,default=3)
    recording.add_argument('--port',default='COM5')
    checking=sub.add_parser('verify')
    checking.add_argument('--manifest',type=Path,required=True)
    checking.add_argument('--port',default='COM5')
    checking.add_argument('--confirm-power-cycle',action='store_true')
    args=parser.parse_args()
    capture(args) if args.command=='capture' else verify(args)


if __name__=='__main__':
    main()
