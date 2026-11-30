"""Summarise completed Mission 1 runs; never turn a lossy burst into a capacity claim."""
from pathlib import Path
import csv,json,statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
BASE=ROOT/'results/mission1'


def main():
    rows=[]
    for file in sorted(BASE.glob('*/measurements.csv')):
        with file.open(newline='') as f:
            for row in csv.DictReader(f):
                if row['phase']=='smoke':continue
                row['run']=file.parent.name
                for key in ['baud','fs','samples_per_packet','trial']:
                    row[key]=int(row[key])
                for key in ['wall_seconds','audio_seconds','end_to_end_payload_Bps','host_enqueue_Bps','payload_bytes','received_payload_bytes']:
                    row[key]=float(row[key])
                row['zero_loss']=row['zero_loss']=='True'
                row['realtime_within_tolerance']=row['realtime_within_tolerance']=='True'
                rows.append(row)
    if not rows:raise RuntimeError('No completed measurements found')
    groups={}
    for row in rows:
        key=tuple(row[k] for k in ['phase','interface','baud','fs','fmt','samples_per_packet'])
        groups.setdefault(key,[]).append(row)
    summary=[]
    for key,runs in sorted(groups.items()):
        summary.append(dict(zip(['phase','interface','baud','fs','fmt','samples_per_packet'],key),
            trials=len(runs),zero_loss_trials=sum(r['zero_loss'] for r in runs),
            realtime_pass_trials=sum(r['realtime_within_tolerance'] for r in runs),
            median_wall_seconds=statistics.median(r['wall_seconds'] for r in runs),
            median_received_payload_Bps=statistics.median(r['end_to_end_payload_Bps'] for r in runs),
            median_host_enqueue_Bps=statistics.median(r['host_enqueue_Bps'] for r in runs),
            min_received_fraction=min(r['received_payload_bytes']/r['payload_bytes'] for r in runs)))
    with (BASE/'summary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(summary[0]));writer.writeheader();writer.writerows(summary)
    (BASE/'summary.json').write_text(json.dumps(summary,indent=2))
    lines=['# Mission 1 working record - Team 4, EdgeX','',
        'This working record uses measured board results. It is not a completed five-mission submission. Check the coverage section before treating Mission 1 as complete.','',
        '## 1. Aim','',
        'Measure application-level receive throughput on native USB and the COM/UART bridge, the effect of number format and packet size, and whether each requested audio setting can keep up with real time.','',
        '## 2. Background','',
        'Audio payload rate is sample rate times bytes per sample. UART 8N1 uses 10 wire bits per byte. At 115200/921600/2000000 baud, ideal one-direction wire ceilings are 11520/92160/200000 B/s before protocol overhead. Every data packet and END adds 13 bytes. Native USB is a separate CDC-ACM interface; the UART baud is not its USB bus speed. The starter parses packets, checks CRCs and processes samples, so these are application throughput tests rather than a raw USB hardware benchmark.','',
        '## 3. Prediction','',
        'Predictions and the consulted Espressif source were recorded before streaming in [PREDICTIONS_AND_LLM_LOG.md](PREDICTIONS_AND_LLM_LOG.md). They are LLM forecasts and calculated bounds; student predictions and role assignments must be recorded by the team, not invented afterwards.','',
        '## 4. Method','',
        'Used only Team 4 audio, filtered before downsampling, with scale 1.0. Used the original board sketch and board_link.py, feat=False and store="none". Host benchmark: ../../mission1.py. Throughput uses speed=0, real-time checks use speed=1, and packet-size checks fix the selected baud at 2000000 with int16 samples. Each completed run saves its environment, raw JSONL and measurements CSV. The table records the actual number of trials.','',
        'The preferred rate here is received payload bytes divided by total transaction time. The board also reports its receive interval in integer milliseconds. Host send_seconds is retained separately because serial write can finish before the receiver has accepted all the data. Total transaction time includes STREAM setup and the board-summary wait.','',
        'Zero loss requires the expected sample count, expected data packets plus END in frames_ok, end completion, and zero CRC/sequence/duplicate/length/UART errors. A real-time test passes only if zero loss holds and total time is at most audio_duration*1.05+0.15 seconds. Short trials are not a guarantee that the full 144-second dataset will be loss-free.','',
        '## 5. Observations','',
        '| Phase | Interface | Baud setting | Audio | Packet samples | Trials | Zero loss | Real-time passes | Median total seconds | Median received payload B/s |',
        '|---|---|---:|---|---:|---:|---:|---:|---:|---:|']
    for s in summary:
        lines.append(f'| {s["phase"]} | {s["interface"]} | {s["baud"]} | {s["fs"]} Hz {s["fmt"]} | {s["samples_per_packet"]} | {s["trials"]} | {s["zero_loss_trials"]}/{s["trials"]} | {s["realtime_pass_trials"] if s["phase"]=="realtime" else "n/a"} | {s["median_wall_seconds"]:.3f} | {s["median_received_payload_Bps"]:.0f} |')
    lines+=['','### Real-time table','',
        'Pass means every recorded trial met the zero-loss and timing criterion above. USB has one short trial per audio setting; UART has three. These observations are not a long-recording guarantee.','',
        '| Audio setting | Payload B/s | Native USB | UART 115200 | UART 921600 | UART 2000000 |',
        '|---|---:|---|---|---|---|']
    for fs,fmt in [(16000,'f32'),(16000,'i16'),(16000,'i8'),(8000,'i16'),(8000,'i8')]:
        cells=[]
        for interface,baud in [('USB',921600),('UART',115200),('UART',921600),('UART',2000000)]:
            matches=[s for s in summary if s['phase']=='realtime' and s['interface']==interface and s['baud']==baud and s['fs']==fs and s['fmt']==fmt]
            if matches:
                r=matches[0]
                cells.append(('Pass' if r['realtime_pass_trials']==r['trials'] else 'Fail')+f' ({r["realtime_pass_trials"]}/{r["trials"]})')
            else:cells.append('Not measured')
        lines.append(f'| {fs} Hz {fmt} | {fs*{"f32":4,"i16":2,"i8":1}[fmt]} | '+ ' | '.join(cells)+' |')
    lines+=['','## 6. Analysis','',
        'Do not label a high rate from a lossy speed=0 run as sustainable capacity. Compare sample counts and CRC/sequence counts as well as timing. The native USB burst runs showed losses; their speed=1 checks should be considered separately. A UART run can receive all samples but take longer than the audio duration, which fails real time without necessarily dropping data in this file-based experiment.','',
        'For 320-sample packets, overhead is relatively smaller for float32 than int8 because the header is fixed. Smaller packets have a larger header fraction and more host writes. A larger numeric format does not inherently increase link bytes/s, but it requires more bytes/s for the same audio sampling rate.','',
        'Prediction versus observation: the 115200 UART real-time prediction was correct: only 8 kHz int8 passed. Both higher UART rates supported all five tested settings. The native USB forecast of 100000-500000 payload B/s was not established as sustainable burst capacity because most burst trials lost data. Some native USB trials waited for the three-second timeout after END was not received; the total-time rate includes that wait. The loss-free paced USB trials are stronger evidence for real-time feasibility than a high host-enqueue rate. The exact cause of the native burst losses has not been isolated; no hardware speed claim is made from those lossy trials.','',
        'Feature return rate is calculated, not measured with features enabled in this mission: default 40 values at a 20 ms hop approach 9050 wire B/s (50*(13+8+4*40)). At 10 ms hop, 40 log-mel values approach 18100 wire B/s; 13 MFCCs approach 7300 wire B/s. Finite recordings have whole-frame edge effects.','',
        '## 7. What we learnt','',
        'A visible COM port does not guarantee a responding application. Port ownership, reset/control-line state and physical connections must be checked. The initial UART PONG was followed by failed checks; reconnecting later produced a working UART while native USB was absent. This observation does not prove the cause of the earlier failures. Serial Monitor being open previously caused Access is denied; closing it fixed that earlier access issue.','',
        'The first board ROM check over UART failed to receive data. Native USB ROM access worked, and normal firmware was restored with UART DTR/RTS inactive. No firmware was erased or replaced during these diagnostics. The original starter files remain unchanged.','',
        '## 8. LLM log','',
        'The assistant helped inspect the starter, calculate rates/overhead, prepare the host benchmark and interpret actual logs. Consulted primary source: [Espressif USB Serial/JTAG documentation](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/usb-serial-jtag-console.html). Predictions are linked above. This is AI-assisted code; the team must understand it and follow the instructor\'s LLM-use rules. No student roles or reflections have been fabricated.','',
        '## Coverage still to verify','']
    coverage={
        'UART throughput, all three rates/formats':sum(s['phase']=='throughput' and s['interface']=='UART' for s in summary)==9,
        'USB throughput, all three host baud settings/formats':sum(s['phase']=='throughput' and s['interface']=='USB' for s in summary)==9,
        'UART real-time table, all three rates/five formats':sum(s['phase']=='realtime' and s['interface']=='UART' for s in summary)==15,
        'USB real-time table, five formats':sum(s['phase']=='realtime' and s['interface']=='USB' for s in summary)==5,
        'UART packet-size comparisons, four sizes':sum(s['phase']=='packets' and s['interface']=='UART' for s in summary)==4,
        'USB packet-size comparisons, four sizes':sum(s['phase']=='packets' and s['interface']=='USB' for s in summary)==4,
    }
    for name,complete in coverage.items():lines.append(f'- [{"x" if complete else " "}] {name}')
    lines+=['','### Plots','',
        '![Received throughput versus selected baud](throughput_vs_baud.png)','',
        '![Packet-size comparison with lossy runs marked](packet_size_comparison.png)','',
        'Human work pending: review these results, record genuine team predictions/roles/reflection, and include the final mission record in the required PDF after the experiments are complete.']
    (BASE/'MISSION1_WORKING_RECORD.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    fig,axes=plt.subplots(1,2,figsize=(12,4.5),sharey=True)
    for ax,interface in zip(axes,['USB','UART']):
        for fmt in ['f32','i16','i8']:
            points=[s for s in summary if s['phase']=='throughput' and s['interface']==interface and s['fmt']==fmt]
            if points:
                ax.plot([p['baud'] for p in points],[p['median_received_payload_Bps']/1000 for p in points],marker='o',label=fmt)
                for p in points:
                    if p['zero_loss_trials']!=p['trials']:
                        ax.plot(p['baud'],p['median_received_payload_Bps']/1000,'rx',markersize=10)
        ax.set(xscale='log',xlabel='Selected host baud',title=interface+' (red x: at least one lossy trial)')
        ax.grid(alpha=.3);ax.legend()
    axes[0].set_ylabel('Median received payload / total time (kB/s)')
    fig.tight_layout();fig.savefig(BASE/'throughput_vs_baud.png',dpi=150);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.5))
    for interface in ['USB','UART']:
        points=[s for s in summary if s['phase']=='packets' and s['interface']==interface]
        points.sort(key=lambda p:p['samples_per_packet'])
        if points:
            ax.plot([p['samples_per_packet'] for p in points],[p['median_received_payload_Bps']/1000 for p in points],marker='o',label=interface)
            for p in points:
                if p['zero_loss_trials']!=p['trials']:
                    ax.plot(p['samples_per_packet'],p['median_received_payload_Bps']/1000,'rx',markersize=10)
    ax.set(xscale='log',xlabel='Samples per int16 packet',ylabel='Received payload / total time (kB/s)',title='Packet-size comparison (red x: at least one lossy trial)')
    ax.grid(alpha=.3)
    if ax.lines:ax.legend()
    fig.tight_layout();fig.savefig(BASE/'packet_size_comparison.png',dpi=150);plt.close(fig)
    print('Summarised',len(rows),'trials. Coverage:',coverage)


if __name__=='__main__':
    main()
