"""Local-only CLI. Exit 2: degraded source health or invalid input; 3: no source succeeded."""
import argparse
import json
from pathlib import Path
from .core import evaluate_case, collect_snapshots, read_json, read_bounded, exit_status

def main(argv=None):
    parser=argparse.ArgumentParser(description='PRIME CORE Open — offline review toolkit')
    commands=parser.add_subparsers(dest='command', required=True)
    ev=commands.add_parser('evaluate');ev.add_argument('case',type=Path)
    scan=commands.add_parser('scan');scan.add_argument('snapshots',nargs='+',type=Path)
    args=parser.parse_args(argv)
    try:
        if args.command=='evaluate':
            report=evaluate_case(read_json(args.case));code=0
        else:
            if len(args.snapshots)>20: raise ValueError('invalid_snapshot_count')
            snapshots={}
            for i,path in enumerate(args.snapshots):
                try: snapshots[f'source_{i+1}']=read_bounded(path)
                except (OSError,ValueError): snapshots[f'source_{i+1}']=None
            report,_=collect_snapshots(snapshots);code=exit_status(report)
        print(json.dumps(report,ensure_ascii=False,indent=2));return code
    except (OSError, ValueError, RecursionError):
        print(json.dumps({'status':'invalid_input','human_review_required':True}));return 2

if __name__=='__main__':
    raise SystemExit(main())
