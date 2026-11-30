"""Capture actual board features, preserve every returned row, and audit the timeline."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import time
import zlib

import numpy as np
from audio_format import pack, unpack
from board_link import Board
from features_reference import features
from team_audio import CLASSES, clip_list, get_clip

ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',default='COM5')
    parser.add_argument('--interface',choices=['usb','uart'],default='usb')
    parser.add_argument('--baud',type=int,default=921600)
    parser.add_argument('--tag',default='baseline')
    parser.add_argument('--fs',type=int,default=16000)
    parser.add_argument('--fmt',choices=['i16','i8','f32'],default='i16')
    parser.add_argument('--scale',type=float,default=1.)
    parser.add_argument('--unfiltered',action='store_true')
    parser.add_argument('--seconds',type=int,default=144)
    parser.add_argument('--speed',type=float,default=1.)
    parser.add_argument('--skip',type=int,nargs='*',default=[])
    parser.add_argument('--store',choices=['none','psram','sram'],default='none')
    parser.add_argument('--save',action='store_true')
    parser.add_argument('--show-summary',action='store_true',help='Print actual board counters before SAVE for the video')
    parser.add_argument('--pause-before-save',action='store_true',help='Let the presenter explain the summary before SAVE')
    args=parser.parse_args()
    if not 1<=args.seconds<=144: parser.error('Use between 1 and 144 Team 4 clips')
    out=ROOT/'results/datasets'/(args.tag+'_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    out.mkdir(parents=True)
    clips=clip_list(4)[:args.seconds]
    original=np.concatenate([get_clip(4,c,args.fs,antialias=True) for c,_ in clips])
    transmitted=np.concatenate([get_clip(4,c,args.fs,antialias=not args.unfiltered) for c,_ in clips])
    payload=pack(transmitted,args.fmt,args.scale)
    quantised=unpack(payload,args.fmt,args.scale)
    win=round(args.fs*.03); hop=round(args.fs*.02); spp=hop
    nfft=2**int(np.ceil(np.log2(win)))
    ref_original=features(original,args.fs,win,hop,nfft)
    ref_quantised=features(quantised,args.fs,win,hop,nfft)
    expected=np.arange(len(ref_original),dtype=np.int64)*hop
    missing=[(seq*spp,min((seq+1)*spp,len(original))) for seq in args.skip]
    valid=np.ones(len(expected),dtype=bool)
    for lo,hi in missing: valid &= ~((expected<hi)&(expected+win>lo))
    expected_after_loss=expected[valid]
    meta=dict(team=4,settings=vars(args),fs=args.fs,win=win,hop=hop,nfft=nfft,mels=40,
              transmitted_samples=len(original),expected_packets=(len(original)+spp-1)//spp,
              expected_clean_features=len(expected),expected_features_after_intentional_loss=len(expected_after_loss),
              intentional_missing_sample_ranges=missing,
              straddle_policy='Preserve all rows; label and clip_id = -1 for windows crossing any clip boundary; valid_label=False. Never use straddles for clip-level train/test statistics.',
              features_header_sha256=hashlib.sha256((ROOT/'doorbell_board_starter/features.h').read_bytes()).hexdigest(),
              completed=False)
    def persist(): (out/'capture.json').write_text(json.dumps(meta,indent=2))
    persist()
    board=Board(args.port,args.baud,timeout=10)
    board.ser.write_timeout=5
    board.ser.set_buffer_size(rx_size=16*1024*1024,tx_size=128*1024)
    try:
        assert board.ping()
        board.set_baud(args.baud)
        start=time.perf_counter()
        print(f'{args.tag}: streaming {args.seconds} seconds at speed {args.speed:g}, {args.fmt} S={args.scale:g}.',flush=True)
        result=board.stream(payload,fs=args.fs,fmt=args.fmt,scale=args.scale,win=win,hop=hop,nfft=nfft,
                            feat=True,store=args.store,max_bytes=len(payload),speed=args.speed,
                            samples_per_packet=spp,skip=tuple(args.skip))
        meta['wall_seconds']=time.perf_counter()-start
        meta.update({k:v for k,v in result.items() if not isinstance(v,np.ndarray)})
        first=result['first_sample']
        starts=first//args.fs; ends=(first+win-1)//args.fs
        valid_label=starts==ends
        ids=np.where(valid_label,starts,-1)
        labels=np.where(valid_label,starts//24,-1)
        arrays={k:v for k,v in result.items() if isinstance(v,np.ndarray)}
        arrays.update(label=labels.astype(np.int16),clip_id=ids.astype(np.int16),valid_label=valid_label,
                      label_names=np.array(CLASSES),reference_float32=ref_original[first//hop],
                      reference_quantised=ref_quantised[first//hop])
        np.savez_compressed(out/'dataset.npz',**arrays)
        persist()
        summary=result['board']
        assert summary and summary['why']=='end'
        assert summary['frames_ok']==meta['expected_packets']-len(args.skip)+1
        assert summary['seq_gaps']==len(args.skip)
        found_missing=[seq for first_missing,count in result['missing_packet_ranges'] for seq in range(int(first_missing),int(first_missing+count))]
        assert found_missing==sorted(args.skip)
        meta['board_reported_missing_packet_sequences']=found_missing
        assert summary['samples']==len(original)-sum(hi-lo for lo,hi in missing)
        assert summary['timeline_samples']==len(original)
        assert all(summary[k]==0 for k in ['bad_crc','bad_len','dup','uart_errors','store_full'])
        assert result['bad_crc_back']==0
        assert np.array_equal(first,expected_after_loss)
        assert np.array_equal(result['frame_numbers']*hop,first)
        assert summary['features']==len(first)
        algorithm_diff=np.abs(result['features']-arrays['reference_quantised'])
        meta['max_same_quantised_difference']=float(algorithm_diff.max())
        meta['mean_same_quantised_difference']=float(algorithm_diff.mean())
        assert algorithm_diff.max()<=.05
        meta['valid_frames_per_class']={name:int(np.sum(labels==i)) for i,name in enumerate(CLASSES)}
        meta['straddling_frames_preserved']=int(np.sum(~valid_label))
        meta['all_returned_frames_preserved']=True
        if args.show_summary:
            print('ACTUAL BOARD SUMMARY:',flush=True)
            print(json.dumps(summary,indent=2),flush=True)
            print(f'FEATURE FRAMES: received={len(first)} expected={len(expected_after_loss)}; returned bad CRC={result["bad_crc_back"]}',flush=True)
        if args.save:
            if args.store=='none': raise ValueError('SAVE requires a RAM store')
            expected_crc=zlib.crc32(payload)&0xffffffff
            meta['ram_crc']=board.crc(args.store)
            assert meta['ram_crc']['n']==len(payload) and meta['ram_crc']['crc']==expected_crc
            if args.pause_before_save:
                input('Explain the summary and RAM/flash distinction. Press Enter to issue SAVE: ')
            print('Issuing SAVE to flash...',flush=True)
            meta['save_response']=board.save()
            if args.show_summary: print('ACTUAL SAVE RESPONSE: '+json.dumps(meta['save_response']),flush=True)
            assert meta['save_response']['n']==len(payload) and meta['save_response']['crc']==expected_crc
            meta['flash_crc']=board.crc('flash')
            assert meta['flash_crc']['n']==len(payload) and meta['flash_crc']['crc']==expected_crc
        meta['completed']=True; persist()
        print(f'CAPTURE_PASS: {len(first)} frames, {meta["straddling_frames_preserved"]} straddles retained, worst same-input error {algorithm_diff.max():.6f}.',flush=True)
        print(out,flush=True)
    except Exception as exc:
        meta['error']=repr(exc); persist(); raise
    finally: board.close()


if __name__=='__main__': main()
