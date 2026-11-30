"""Physical-cycle proof for the final full recording; never inferred from an upload."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
from board_link import Board

ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',default='COM6')
    parser.add_argument('--confirm-power-cycle',action='store_true')
    args=parser.parse_args()
    if not args.confirm_power_cycle:
        parser.error('Physically disconnect all power, reconnect, then confirm with --confirm-power-cycle')
    original=ROOT/'results/mission2/storage_20261120_000313'
    expected=(original/'sent_audio.bin').read_bytes()
    source=json.loads((original/'manifest.json').read_text())
    result=dict(port=args.port,team_reported_physical_power_cycle=True,
                checked_at=datetime.now().astimezone().isoformat(),passed=False)
    board=Board(args.port,timeout=60)
    board.ser.write_timeout=5
    board.ser.set_buffer_size(rx_size=16*1024*1024,tx_size=128*1024)
    try:
        assert board.ping()
        result['info_after_cycle']=board.info()
        assert result['info_after_cycle']['stored']==0 and result['info_after_cycle']['where']=='none'
        result['ram_crc_after_cycle']=board.crc('psram')
        assert result['ram_crc_after_cycle']['n']==0
        result['flash_crc_after_cycle']=board.crc('flash')
        assert result['flash_crc_after_cycle']['n']==len(expected) and result['flash_crc_after_cycle']['crc']==source['crc']
        print('RAM cleared; flash length and CRC match. Checking every flash byte...',flush=True)
        got=board.dump('flash')
        assert got==expected
        result.update(bytes=len(got),sha256=hashlib.sha256(got).hexdigest(),exact_byte_match=True,passed=True)
        print(f'FINAL_POWER_CYCLE_PASS: {len(got)} identical flash bytes; RAM recording absent.',flush=True)
    except Exception as exc:
        result['error']=repr(exc); raise
    finally:
        timestamp=datetime.now().strftime('%Y%m%d_%H%M%S')
        for path in [ROOT/'results/final_power_cycle.json',ROOT/'results'/f'final_power_cycle_{timestamp}.json']:
            path.write_text(json.dumps(result,indent=2))
        board.close()


if __name__=='__main__': main()
