"""Measured board/laptop feature differences and train-only nearest-centroid evaluation."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from team_audio import CLASSES

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results/mission5'


def clip_vectors(values,ids):
    result=[]
    for clip in range(144):
        frames=values[ids==clip]
        assert len(frames)==49, f'clip {clip} has {len(frames)} frames'
        result.append(np.r_[frames.mean(axis=0),frames.std(axis=0)])
    return np.asarray(result)


def confusion(expected,predicted):
    matrix=np.zeros((6,6),dtype=int)
    np.add.at(matrix,(expected,predicted),1)
    return matrix.tolist()


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(4)
    train=[]; test=[]
    for label in range(6):
        shuffled=rng.permutation(np.arange(label*24,(label+1)*24))
        train.extend(shuffled[:16]); test.extend(shuffled[16:])
    train=np.asarray(train); test=np.asarray(test)
    labels=np.arange(144)//24
    cases=[]
    # Most recent completed full capture of each setting, with no intentional loss.
    selected={}
    for path in sorted((ROOT/'results/datasets').glob('*/capture.json')):
        meta=json.loads(path.read_text())
        if meta['completed'] and meta['settings']['seconds']==144 and not meta['settings']['skip']:
            selected[meta['settings']['tag']]=path
    for tag,path in selected.items():
        meta=json.loads(path.read_text())
        with np.load(path.parent/'dataset.npz') as arrays:
            board=arrays['features']; original=arrays['reference_float32']; same=arrays['reference_quantised']
            ids=arrays['clip_id']; lab=arrays['label']; first=arrays['first_sample']
            difference=board-original; algorithm=board-same
            laptop_vectors=clip_vectors(original,ids)
            board_vectors=clip_vectors(board,ids)
        centre=laptop_vectors[train].mean(axis=0)
        spread=laptop_vectors[train].std(axis=0)
        spread=np.where(spread>1e-12,spread,1.)
        laptop_z=(laptop_vectors-centre)/spread
        board_z=(board_vectors-centre)/spread
        centroids=np.stack([laptop_z[train[labels[train]==c]].mean(axis=0) for c in range(6)])
        def predict(v): return np.argmin(((v[:,None,:]-centroids[None,:,:])**2).sum(axis=2),axis=1)
        p_laptop=predict(laptop_z[test]); p_board=predict(board_z[test])
        summary=dict(tag=tag,capture=str(path.relative_to(ROOT)),fs=meta['fs'],settings=meta['settings'],
                     frames=len(board),mean_absolute_difference=float(np.abs(difference).mean()),
                     worst_absolute_difference=float(np.abs(difference).max()),
                     per_band_mean_absolute_difference=np.abs(difference).mean(axis=0).tolist(),
                     per_band_worst_absolute_difference=np.abs(difference).max(axis=0).tolist(),
                     same_quantised_mean_absolute_difference=float(np.abs(algorithm).mean()),
                     same_quantised_worst_absolute_difference=float(np.abs(algorithm).max()),
                     per_class={},train_clip_ids=train.tolist(),test_clip_ids=test.tolist(),
                     laptop_correct=int(np.sum(p_laptop==labels[test])),board_correct=int(np.sum(p_board==labels[test])),
                     test_count=len(test),laptop_accuracy=float(np.mean(p_laptop==labels[test])),
                     board_accuracy=float(np.mean(p_board==labels[test])),
                     laptop_confusion=confusion(labels[test],p_laptop),board_confusion=confusion(labels[test],p_board),
                     test_predictions=dict(expected=labels[test].tolist(),laptop=p_laptop.tolist(),board=p_board.tolist()))
        for c,name in enumerate(CLASSES):
            dif=difference[lab==c]
            summary['per_class'][name]=dict(frames=len(dif),mean_absolute_difference=float(np.abs(dif).mean()),
                                           worst_absolute_difference=float(np.abs(dif).max()))
        fig,ax=plt.subplots(figsize=(12,5),constrained_layout=True)
        limit=max(.001,float(np.max(np.abs(difference))))
        shown=ax.imshow(difference.T,origin='lower',aspect='auto',cmap='coolwarm',vmin=-limit,vmax=limit,
                        extent=[first[0]/meta['fs'],(first[-1]+meta['win'])/meta['fs'],0,40])
        ax.set(title=f'{tag}: board minus filtered float32 laptop',xlabel='Time (s)',ylabel='Mel band')
        fig.colorbar(shown,ax=ax,label='Difference (dB)')
        fig.savefig(OUT/(tag+'_difference_heatmap.png'),dpi=160); plt.close(fig)
        np.savez_compressed(OUT/(tag+'_model.npz'),train_clip_ids=train,test_clip_ids=test,train_mean=centre,
                            train_std=spread,centroids=centroids,laptop_vectors=laptop_vectors,board_vectors=board_vectors)
        cases.append(summary)
        print(f'{tag}: laptop {summary["laptop_correct"]}/48, board {summary["board_correct"]}/48; mean |difference| {summary["mean_absolute_difference"]:.6f} dB',flush=True)
    report=dict(team=4,cases=cases,training='96 laptop training clips; train-only standardisation; 48 held-out IDs; same IDs evaluated on board',
                limitations=['Synthetic speech and one simulated room; no claim of real-world doorbell accuracy.',
                             'Frames from clip boundaries retained in dataset but omitted from per-clip vectors to prevent mixing train/test recordings.',
                             'Small test set: each correct prediction changes accuracy by about 2.08 percentage points.'])
    (OUT/'domain_shift.json').write_text(json.dumps(report,indent=2))


if __name__=='__main__': main()
