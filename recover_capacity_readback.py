"""Retry the retained PSRAM dump using a larger Windows queue and bounded reads."""
from pathlib import Path
import hashlib
import json
import time
import zlib
import numpy as np
from audio_format import pack
from board_link import Board
from team_audio import get_clip

ROOT=Path(__file__).resolve().parent
path=sorted((ROOT/'results/mission2').glob('capacity_*/capacity.json'))[-1]
data=json.loads(path.read_text())
corpus=np.concatenate([get_clip(4,c,16000,antialias=True) for c in range(144)])
payload=pack(np.resize(corpus,data['whole_second_allocation_limits']['psram']*16000))
board=Board('COM5',timeout=10)
board.ser.write_timeout=5
retry={}
try:
    assert board.ping()
    retry['info']=board.info()
    retry['crc']=board.crc('psram')
    assert retry['crc']['n']==len(payload) and retry['crc']['crc']==zlib.crc32(payload)&0xffffffff
    board.ser.set_buffer_size(rx_size=16*1024*1024,tx_size=128*1024)
    retry['requested_windows_rx_queue']=16*1024*1024
    reply=board.cmd('DUMP psram')
    assert reply==f'DATA {len(payload)}'
    start=time.perf_counter()
    raw=bytearray()
    while len(raw)<len(payload):
        block=board.ser.read(min(4096,len(payload)-len(raw)))
        if not block: raise TimeoutError(f'got {len(raw)} of {len(payload)} bytes')
        raw.extend(block)
    retry.update(bytes=len(raw),seconds=time.perf_counter()-start,sha256=hashlib.sha256(raw).hexdigest())
    assert raw==payload
    retry['exact_match']=True
    data['captures']['psram']['verified']=True
    data['captures']['psram']['readback_recovery']=retry
    data['initial_error']=data.pop('error',None)
    board.free()
    data['flash_after']=board.crc('flash')
    assert data['flash_after']==data['flash_before']
    data['persistent_recording_unchanged']=True
    data['completed']=True
    print('CAPACITY_READBACK_RECOVERED: exact bytes match; persistent flash unchanged.',flush=True)
except Exception as exc:
    retry['error']=repr(exc)
    raise
finally:
    data['readback_retry']=retry
    path.write_text(json.dumps(data,indent=2))
    board.close()
