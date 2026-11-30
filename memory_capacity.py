"""Measure whole-second recording capacity for Team 4's selected wire format.

Does not SAVE, format the filesystem or change the persistent recording.
Beyond 144 seconds, explicitly repeats Team 4 clips for the memory stress test.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
import time
import zlib

import numpy as np
from audio_format import pack
from board_link import Board
from team_audio import clip_list, get_clip

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', default='COM5')
    parser.add_argument('--speed', type=float, default=1., help='Capture pacing; allocation size is unchanged')
    args = parser.parse_args()
    output = ROOT / 'results/mission2' / ('capacity_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    output.mkdir()
    result = dict(team=4, port=args.port, fs=16000, fmt='i16', scale=1., features=False, win=480, hop=320,
                  nfft=512, mels=40, resolution='whole seconds; not an exact byte maximum', trials=[], captures={})
    def persist():
        (output/'capacity.json').write_text(json.dumps(result, indent=2))
    board = Board(args.port, timeout=10)
    board.ser.write_timeout = 5
    board.ser.set_buffer_size(rx_size=16*1024*1024, tx_size=128*1024)
    result['requested_windows_rx_queue']=16*1024*1024
    try:
        assert board.ping()
        result['info_before'] = board.info()
        result['flash_before'] = board.crc('flash')
        # A paced quarter-second clip tests allocation without an unrealistic tiny burst.
        probe_payload=pack(get_clip(4,0,16000,antialias=True)[:4000])
        def probe(where, seconds):
            board.free()
            row = dict(where=where, requested_seconds=seconds, requested_bytes=seconds*32000)
            try:
                response = board.stream(probe_payload, fs=16000, feat=False, store=where,
                                        max_bytes=seconds*32000, speed=1, samples_per_packet=320)
                summary = response['board']
                row.update(allocated=True, summary=summary)
                result['trials'].append(row); persist()
                assert summary and summary['why']=='end' and summary['samples']==4000 and summary['stored']==8000
            except RuntimeError as exc:
                if not str(exc).startswith('ERR alloc '):
                    raise
                row.update(allocated=False, error=str(exc))
            if not row['allocated']: result['trials'].append(row)
            persist()
            return row['allocated']
        limits = {}
        for where, upper in [('sram', result['info_before']['heap_largest']//32000+2),
                             ('psram', result['info_before']['psram_largest']//32000+2)]:
            lo, hi = 0, upper
            assert not probe(where, hi)
            while hi-lo>1:
                middle=(hi+lo)//2
                if probe(where, middle): lo=middle
                else: hi=middle
            # Repeat both boundary requests, then confirm the accepted size again.
            assert probe(where, lo)
            assert not probe(where, hi)
            assert probe(where, lo)
            limits[where] = lo
            print(f'{where}: allocation boundary {lo} seconds fits; {hi} seconds refused.', flush=True)
        result['whole_second_allocation_limits']=limits; persist()
        corpus = np.concatenate([get_clip(4, c, 16000, antialias=True) for c,_ in clip_list(4)])
        for where, seconds in limits.items():
            x = np.resize(corpus, seconds*16000)
            payload = pack(x, 'i16', 1.)
            expected = zlib.crc32(payload)&0xffffffff
            print(f'Recording {seconds} seconds in {where}; repeated Team 4 clips if duration >144.', flush=True)
            start = time.perf_counter()
            response = board.stream(payload, fs=16000, feat=False, store=where,
                                    max_bytes=len(payload), speed=args.speed, samples_per_packet=320)
            summary = response['board']
            entry = dict(seconds=seconds, bytes=len(payload), repeats_corpus=seconds>144,
                         wall_seconds=time.perf_counter()-start, summary=summary, crc=expected, speed=args.speed,
                         verified=False)
            result['captures'][where]=entry; persist()
            assert summary and summary['why']=='end' and summary['samples']==len(x)
            assert summary['frames_ok']==(len(x)+319)//320+1 and summary['stored']==len(payload)
            assert response['bad_crc_back']==0
            assert all(summary.get(k,0)==0 for k in ['bad_crc','bad_len','seq_gaps','dup','store_full','uart_errors'])
            measured_crc=board.crc(where)
            assert measured_crc['n']==len(payload) and measured_crc['crc']==expected
            entry['measured_crc']=measured_crc
            entry['recording_crc_verified']=True; persist()
            assert board.dump(where)==payload
            entry['verified']=True; persist()
            print(f'{where}: full boundary recording and exact byte readback PASS.', flush=True)
        board.free()
        result['flash_after']=board.crc('flash')
        assert result['flash_after']==result['flash_before']
        result['persistent_recording_unchanged']=True
        result['completed']=True; persist()
        print('CAPACITY_PASS:', output/'capacity.json', flush=True)
    except Exception as exc:
        result['error']=repr(exc); persist(); raise
    finally:
        board.close()


if __name__=='__main__':
    main()
