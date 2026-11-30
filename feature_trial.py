"""One measured board feature trial; raw arrays retained even when data is lost."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import time

import numpy as np
from audio_format import pack, unpack
from board_link import Board
from features_reference import features
from team_audio import get_clip

ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', default='COM5')
    parser.add_argument('--baud', type=int, default=921600)
    parser.add_argument('--tag', default='starter_usb')
    parser.add_argument('--seconds', type=int, default=10)
    parser.add_argument('--speed', type=float, default=1.)
    parser.add_argument('--win', type=int, default=480)
    parser.add_argument('--hop', type=int, default=320)
    parser.add_argument('--mfcc', type=int, default=0)
    parser.add_argument('--no-features', action='store_true')
    parser.add_argument('--firmware-header', type=Path, default=ROOT/'doorbell_board_starter/features.h',
                        help='Header actually used in the uploaded image, for evidence provenance')
    args=parser.parse_args()
    out=ROOT/'results/mission3'/(args.tag+'_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    out.mkdir(parents=True)
    x=np.concatenate([get_clip(4, c%144, 16000, antialias=True) for c in range(args.seconds)])
    payload=pack(x, 'i16', 1.)
    decoded=unpack(payload, 'i16', 1.)
    reference=features(decoded, win=args.win, hop=args.hop, mfcc=args.mfcc)
    settings={k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()}
    metadata=dict(settings=settings, team=4, fs=16000, fmt='i16', scale=1., nfft=512, mels=40,
                  features_header_sha256=hashlib.sha256(args.firmware_header.read_bytes()).hexdigest())
    board=Board(args.port, args.baud, timeout=10)
    board.ser.write_timeout=5
    try:
        assert board.ping()
        board.set_baud(args.baud)
        start=time.perf_counter()
        result=board.stream(payload, fs=16000, fmt='i16', scale=1., win=args.win, hop=args.hop,
                            mfcc=args.mfcc, feat=not args.no_features, speed=args.speed, samples_per_packet=320)
        metadata['wall_seconds']=time.perf_counter()-start
        arrays={key:value for key,value in result.items() if isinstance(value,np.ndarray)}
        metadata.update({key:value for key,value in result.items() if not isinstance(value,np.ndarray)})
        summary=result['board']
        metadata['zero_transport_loss']=bool(summary and summary['why']=='end' and summary['samples']==len(x)
            and summary['frames_ok']==len(x)//320+1 and result['bad_crc_back']==0
            and all(summary.get(k,0)==0 for k in ['seq_gaps','bad_crc','bad_len','dup','uart_errors']))
        if len(result['features']):
            valid=(result['first_sample']%args.hop==0)&(result['first_sample']+args.win<=len(x))
            aligned=reference[result['first_sample'][valid]//args.hop]
            difference=result['features'][valid]-aligned
            arrays['aligned_reference']=aligned; arrays['difference']=difference
            metadata['alignment_caution']='Numeric errors are evidence of algorithm accuracy only if transport is loss-free; starter indices compress gaps.'
            metadata['max_abs_difference']=float(np.max(abs(difference)))
            metadata['mean_abs_difference']=float(np.mean(abs(difference)))
            metadata['compute_us_percentiles']=np.percentile(result['compute_us'],[0,50,95,100]).tolist()
            metadata['lag_s_percentiles']=np.percentile(result['lag_s'],[0,50,95,100]).tolist() if len(result['lag_s']) else []
        np.savez_compressed(out/'frames.npz', **arrays)
        (out/'trial.json').write_text(json.dumps(metadata, indent=2))
        print(json.dumps(metadata,indent=2), flush=True)
        print('Evidence:', out, flush=True)
    finally:
        board.close()


if __name__=='__main__':
    main()
