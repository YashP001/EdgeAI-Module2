"""Mission 1 - receive-only measurements on Team 4 audio.

Examples:
  python mission1.py --phase smoke
  python mission1.py --phase all --seconds 3 --repeats 3

No feature computation, audio storage, SAVE or flash writes are requested.
"""
import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
import json
import math
from pathlib import Path
import platform
import time

import numpy as np
from serial.tools.list_ports import comports
from board_link import Board
from team_audio import clip_list, get_clip

ROOT=Path(__file__).resolve().parent
BYTES={'f32':4,'i16':2,'i8':1}


def pack_audio(x,fmt,scale=1.0):
    x=np.asarray(x)
    if scale<=0 or not np.isfinite(scale) or not np.isfinite(x).all():
        raise ValueError('Finite audio and positive finite scale required')
    if fmt=='f32':
        return x.astype('<f4').tobytes()
    bits=16 if fmt=='i16' else 8
    maximum=2**(bits-1)-1
    q=np.clip(np.rint(x/scale*maximum),-2**(bits-1),maximum)
    return q.astype('<i2' if fmt=='i16' else np.int8).tobytes()


def audio(seconds,fs):
    clips=clip_list(4)
    needed=math.ceil(seconds)
    if needed>len(clips):
        raise ValueError('Requested duration exceeds available Team 4 audio')
    x=np.concatenate([get_clip(4,clip_id,fs=fs,antialias=True) for clip_id,_ in clips[:needed]])
    return x[:round(seconds*fs)]


def measure(board,port,kind,baud,phase,fmt,fs,seconds,spp,speed,trial,payload):
    count=len(payload)//BYTES[fmt]
    packets=math.ceil(count/spp)
    start=time.perf_counter()
    result=board.stream(payload,fs=fs,fmt=fmt,scale=1.0,feat=False,store='none',
                        speed=speed,samples_per_packet=spp)
    wall=time.perf_counter()-start
    stats=result['board']
    if stats is None:
        raise RuntimeError('No board summary returned: cannot claim received bytes')
    received=stats.get('samples',0)*BYTES[fmt]
    zero_loss=(stats.get('why')=='end' and stats.get('frames_ok')==packets+1
               and stats.get('samples')==count and result['bad_crc_back']==0
               and all(stats.get(key,0)==0 for key in ['seq_gaps','bad_crc','bad_len','dup','uart_errors']))
    board_seconds=stats.get('ms',0)/1000
    row={
        'phase':phase,'port':port,'interface':kind,'baud':baud,'fmt':fmt,'fs':fs,
        'audio_seconds':count/fs,'samples_per_packet':spp,'speed':speed,'trial':trial,
        'payload_bytes':len(payload),'received_payload_bytes':received,
        'expected_data_packets':packets,'expected_packets_with_end':packets+1,
        'wire_bytes_with_end':len(payload)+13*(packets+1),
        'host_send_seconds':result['send_seconds'],'wall_seconds':wall,
        'board_receive_seconds':board_seconds,
        'host_enqueue_Bps':len(payload)/result['send_seconds'],
        'end_to_end_payload_Bps':received/wall,
        'board_payload_Bps':received/board_seconds if board_seconds>0 else None,
        'zero_loss':zero_loss,
        'realtime_within_tolerance':zero_loss and wall<=count/fs*1.05+.15 if speed==1 else None,
        'bad_crc_back':result['bad_crc_back'],
        **{'board_'+key:value for key,value in stats.items()},
    }
    return row


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=['smoke','throughput','realtime','packets','all'],default='smoke')
    parser.add_argument('--interface',choices=['both','usb','uart'],default='both')
    parser.add_argument('--usb',default='COM5')
    parser.add_argument('--uart',default='COM6')
    parser.add_argument('--seconds',type=float,default=3)
    parser.add_argument('--repeats',type=int,default=3)
    args=parser.parse_args()
    if args.seconds<=0 or args.repeats<1:
        parser.error('seconds and repeats must be positive')
    stamp=datetime.now(timezone(timedelta(hours=5,minutes=30))).strftime('%Y%m%d_%H%M%S')
    output=ROOT/'results/mission1'/f'{args.phase}_{stamp}'
    output.mkdir(parents=True,exist_ok=True)
    environment={'team':4,'platform':platform.platform(),'python':platform.python_version(),
                 'numpy':np.__version__,'ports':[{'device':p.device,'description':p.description} for p in comports()],
                 'arguments':vars(args),'measurement_note':'Wall time includes STREAM setup and waiting for the board summary. Board ms uses integer milliseconds. Host send_seconds alone can overstate receipt throughput.',
                 'realtime_criterion':'Zero loss and wall_seconds <= audio_seconds * 1.05 + 0.15; a short-run test, not a 144-second guarantee.'}
    (output/'environment.json').write_text(json.dumps(environment,indent=2))
    cached={}
    for fs,fmt in [(16000,'f32'),(16000,'i16'),(16000,'i8'),(8000,'i16'),(8000,'i8')]:
        duration=.25 if args.phase=='smoke' else args.seconds
        cached[(fs,fmt)]=pack_audio(audio(duration,fs),fmt)
    boards={}
    selected=[(kind,port) for kind,port in [('USB',args.usb),('UART',args.uart)]
              if args.interface=='both' or args.interface==kind.lower()]
    uart_ready=False
    rows=[]
    try:
        for kind,port in selected:
            print('Checking',kind,port,flush=True)
            boards[kind]=Board(port,baud=921600,timeout=3)
            boards[kind].ser.write_timeout=10
            if not boards[kind].ping():
                raise RuntimeError(f'{port} did not answer PING')
            if kind=='UART':
                uart_ready=True
        environment['initial_info']={kind:board.info() for kind,board in boards.items()}
        (output/'environment.json').write_text(json.dumps(environment,indent=2))
        phases=['throughput','realtime','packets'] if args.phase=='all' else [args.phase]
        with (output/'raw.jsonl').open('w') as raw:
            for phase in phases:
                for kind,port in selected:
                    rates=[921600] if phase=='smoke' or (phase=='realtime' and kind=='USB') else [115200,921600,2000000]
                    for baud in rates:
                        board=boards[kind]
                        if kind=='UART':
                            board.set_baud(baud)
                        else:
                            board.ser.baudrate=baud
                        if not board.ping():
                            raise RuntimeError(f'{port} PING failed after baud selection {baud}')
                        if phase=='smoke':
                            cases=[(16000,'i16',320,0)]
                        elif phase=='throughput':
                            cases=[(16000,fmt,320,0) for fmt in BYTES]
                        elif phase=='realtime':
                            cases=[(fs,fmt,320,1) for fs,fmt in cached]
                        else:
                            # Isolate packet-size cost at a fixed high UART baud.
                            if baud!=2000000:
                                continue
                            cases=[(16000,'i16',spp,0) for spp in [8,64,320,1024]]
                        repeats=1 if phase=='smoke' else args.repeats
                        for fs,fmt,spp,speed in cases:
                            for trial in range(1,repeats+1):
                                row=measure(board,port,kind,baud,phase,fmt,fs,args.seconds,spp,speed,trial,cached[(fs,fmt)])
                                rows.append(row)
                                raw.write(json.dumps(row)+'\n');raw.flush()
                                print(f'{phase} {kind} {port} baud={baud} {fs}Hz {fmt} packet={spp} trial={trial}: '
                                      f'received={row["received_payload_bytes"]} wall={row["wall_seconds"]:.3f}s '
                                      f'board={row["board_payload_Bps"]} B/s loss_free={row["zero_loss"]}',flush=True)
                                if not board.ping():
                                    raise RuntimeError('Stream ended without returning cleanly to command mode')
    finally:
        for kind,board in boards.items():
            try:
                if kind=='UART' and uart_ready:
                    board.set_baud(921600)
            except Exception as error:
                print('Could not restore UART baud:',error,flush=True)
            finally:
                board.close()
        if rows:
            keys=list(dict.fromkeys(key for row in rows for key in row))
            with (output/'measurements.csv').open('w',newline='') as file:
                writer=csv.DictWriter(file,fieldnames=keys)
                writer.writeheader();writer.writerows(rows)
    print('Saved',output,flush=True)


if __name__=='__main__':
    main()
