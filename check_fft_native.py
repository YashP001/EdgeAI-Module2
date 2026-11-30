"""Validate the portable C++ FFT pipeline against NumPy on every Team 4 clip."""
import json
from pathlib import Path
import subprocess
import numpy as np
from audio_format import pack, unpack
from features_reference import features
from team_audio import get_clip

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results/mission3/native_accuracy'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    x=np.concatenate([get_clip(4,c,16000,antialias=True) for c in range(144)])
    x=unpack(pack(x),'i16').astype('<f4')
    x.tofile(OUT/'input_f32.bin')
    rows=[]
    for win,hop,mfcc in [(480,320,0),(400,160,0),(400,160,13)]:
        name=f'w{win}_h{hop}_mfcc{mfcc}'
        target=OUT/(name+'.bin')
        subprocess.run([str(ROOT/'build/feature_native.exe'),'16000',str(win),str(hop),'512','40',str(mfcc),
                        str(OUT/'input_f32.bin'),str(target),str(len(x))],check=True)
        native=np.fromfile(target,'<f4').reshape(-1,mfcc or 40)
        reference=features(x,win=win,hop=hop,mfcc=mfcc)
        assert native.shape==reference.shape
        diff=np.abs(native-reference)
        row=dict(win=win,hop=hop,mfcc=mfcc,frames=len(reference),max_abs_difference=float(diff.max()),
                 mean_abs_difference=float(diff.mean()),within_005=bool(diff.max()<=.05))
        rows.append(row)
        print(json.dumps(row),flush=True)
    # These exercise the logarithm floor, shape and DCT normalisation.
    assert features(np.zeros(479)).shape==(0,40)
    assert np.all(features(np.zeros(480))==-100)
    silence_mfcc=features(np.zeros(480),mfcc=13)[0]
    assert abs(silence_mfcc[0]+100*np.sqrt(40))<1e-9
    assert np.max(abs(silence_mfcc[1:]))<1e-9
    (OUT/'validation.json').write_text(json.dumps(dict(tests=rows,reference_sanity_checks=True,
        platform='Native Windows C++; timings are not ESP32 timings',passed=all(r['within_005'] for r in rows)),indent=2))
    assert all(r['within_005'] for r in rows)


if __name__=='__main__': main()
