"""Find the fastest tested zero-loss speed, separately with features off/on."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import time
import numpy as np
from audio_format import pack
from board_link import Board
from team_audio import get_clip

ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',default='COM5')
    parser.add_argument('--interface',choices=['usb','uart'],default='usb')
    parser.add_argument('--baud',type=int,default=921600)
    parser.add_argument('--seconds',type=int,default=4)
    parser.add_argument('--repeats',type=int,default=3)
    args=parser.parse_args()
    out=ROOT/'results/mission3'/('rates_'+args.interface+'_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    out.mkdir(parents=True)
    payload=pack(np.concatenate([get_clip(4,c,16000,antialias=True) for c in range(args.seconds)]))
    report=dict(settings=vars(args),trials=[],fastest_tested_zero_loss={},complete=False,
                caution='Finite speed grid and short trials; not a universal maximum or full-recording guarantee.')
    def persist(): (out/'rates.json').write_text(json.dumps(report,indent=2))
    board=Board(args.port,args.baud,timeout=5)
    board.ser.write_timeout=5
    board.ser.set_buffer_size(rx_size=16*1024*1024,tx_size=128*1024)
    try:
        assert board.ping()
        board.set_baud(args.baud)
        for enabled in (False,True):
            key='features_on' if enabled else 'features_off'
            fastest=0
            for speed in (1,2,4,6,8,12,16,24,32):
                all_pass=True
                for repeat in range(args.repeats):
                    start=time.perf_counter()
                    result=board.stream(payload,fs=16000,feat=enabled,speed=speed,samples_per_packet=320)
                    elapsed=time.perf_counter()-start
                    summary=result['board']
                    loss_free=bool(summary and summary['why']=='end' and summary['samples']==len(payload)//2
                        and summary['frames_ok']==args.seconds*50+1 and result['bad_crc_back']==0
                        and all(summary.get(k,0)==0 for k in ['seq_gaps','bad_crc','bad_len','dup','uart_errors'])
                        and (not enabled or result['lost_features']==0))
                    # Rate must actually be delivered; queued host writes alone do not establish speed.
                    keeps_rate=elapsed<=args.seconds/speed*1.1+.15
                    passed=loss_free and keeps_rate
                    report['trials'].append(dict(features=enabled,speed=speed,repeat=repeat+1,
                        wall_seconds=elapsed,zero_loss=loss_free,keeps_requested_rate=keeps_rate,passed=passed,
                        board=summary,received_features=len(result['features']),expected_features=result['expected_features']))
                    persist()
                    if not passed:
                        all_pass=False
                        break
                print(f'{key}: speed {speed}, all {args.repeats} trials pass = {all_pass}',flush=True)
                if not all_pass: break
                fastest=speed
            report['fastest_tested_zero_loss'][key]=fastest
        report['complete']=True; persist()
        print('RATE_SWEEP_COMPLETE',report['fastest_tested_zero_loss'],out,flush=True)
    finally: board.close()


if __name__=='__main__': main()
