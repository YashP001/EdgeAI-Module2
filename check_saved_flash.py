"""Verify the existing complete recording after firmware changes; no power-cycle claim."""
from pathlib import Path
import argparse
import hashlib
import json
import time
from board_link import Board

ROOT=Path(__file__).resolve().parent
original=ROOT/'results/mission2/storage_20261120_000313'
manifest=json.loads((original/'manifest.json').read_text())
expected=(original/'sent_audio.bin').read_bytes()
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--port',default='COM5')
parser.add_argument('--baud',type=int,default=921600)
args=parser.parse_args()
board=Board(args.port,args.baud,timeout=60)
board.ser.write_timeout=5
board.ser.set_buffer_size(rx_size=16*1024*1024,tx_size=128*1024)
report={'port':args.port,'baud':args.baud}
try:
    assert board.ping()
    report['info']=board.info()
    print('PING/INFO passed; checking flash CRC...',flush=True)
    report['crc']=board.crc('flash')
    assert report['crc']['n']==len(expected) and report['crc']['crc']==manifest['crc']
    start=time.perf_counter()
    print('CRC matches; reading verified 4096-byte ranges...',flush=True)
    got=board.dump('flash')
    report['readback_seconds']=time.perf_counter()-start
    assert got==expected
    report.update(bytes=len(got),sha256=hashlib.sha256(got).hexdigest(),exact_match=True,
                  method='Bounded READ requests with per-chunk and whole-recording CRC',
                  new_physical_power_cycle=False)
    print(f'FLASH_EXACT_MATCH: {len(got)} bytes, {report["readback_seconds"]:.3f} s.',flush=True)
except Exception as exc:
    report['error']=repr(exc)
    report['partial_range_diagnostic']=getattr(board,'last_dump_failure',None)
    if report['partial_range_diagnostic']:
        partial=report['partial_range_diagnostic']
        print('Failed range:',partial['offset'],'received:',partial['received'],flush=True)
    raise
finally:
    (ROOT/'results/mission2/post_capacity_flash_check.json').write_text(json.dumps(report,indent=2))
    board.close()
