"""Run the group's Hysing Case 2 rising-bubble LBM benchmark and save gas-fraction snapshots.

Calls `run()` from `py/bubble_rise_numba_improved.py` unchanged. Its per-sample
`front_height(gas, y)` diagnostic is wrapped so that every gas field it sees is kept.
The snapshots are turned into the site logo by `make_logo.py`.

    python bubble_sim.py --py-dir ../../../py --nx 128 --out bubble.npz
"""
import argparse
import sys
import tempfile
from pathlib import Path

import numpy as np


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--py-dir', required=True, help='folder holding bubble_rise_numba_improved.py')
    ap.add_argument('--nx', type=int, default=128, help='fluid cells across the column')
    ap.add_argument('--sample-every', type=int, default=200, help='steps between snapshots')
    ap.add_argument('--out', default='bubble.npz')
    args = ap.parse_args()

    sys.path.insert(0, str(Path(args.py_dir).resolve()))
    import bubble_rise_numba_improved as br

    snaps = []
    original = br.front_height

    def capture(gas, y):
        snaps.append(np.asarray(gas, dtype=np.float32).copy())
        return original(gas, y)

    br.front_height = capture
    with tempfile.TemporaryDirectory() as tmp:
        metrics = br.run(nx=args.nx, sample_every=args.sample_every, plot_every=0, output_dir=tmp)
        history = np.loadtxt(metrics, delimiter=',', skiprows=1, ndmin=2)
    np.savez_compressed(args.out, gas=np.array(snaps), time=history[:, 1], nx=args.nx)
    print(f'saved {len(snaps)} snapshots to {args.out}')


if __name__ == '__main__':
    main()
