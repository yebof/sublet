"""Refresh the fixture extract tests/fixtures_figs_compact/sf_e7_grid_dev_c.json of
tests/test_figs_compact_sf_e7_grid_dev.py (the compact redraw figs/supp/sf_e7_grid_dev_c.py; supplement compaction).

Run from code/sim after a change to figs/supp/sf_e7_grid_dev_c.py or to its input, inside the 3G scope like every Python
process:

    python tests/fixtures_figs_compact/sf_e7_grid_dev_c_refresh.py [--check]

The script's main() runs in this process on the repository's versioned input (the base extract
code/sim/out/figs/sf_e7_grid_dev.json; SUBLET_FIGS_IN_ROOT unset), its PDF, extract and preview written to a temporary
folder (SUBLET_FIGS_PDF_DIR, SUBLET_FIGS_OUT_DIR), so finalize() runs on the figure; the extract it writes is the
fixture, unchanged (the same file as code/sim/out/figs/sf_e7_grid_dev_c.json). --check writes nothing and exits 1 if the
fixture differs from what it would be refreshed to.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent                 # code/sim/tests/fixtures_figs_compact
SIM = HERE.parents[1]                                   # code/sim
if str(SIM) not in sys.path:
    sys.path.insert(0, str(SIM))

NAME = "sf_e7_grid_dev_c"
ENV = ("SUBLET_FIGS_IN_ROOT", "SUBLET_FIGS_PDF_DIR", "SUBLET_FIGS_OUT_DIR")


def text_of(payload: dict) -> str:
    """The file text, as style.save writes an extract."""
    return json.dumps(payload, indent=1, allow_nan=False) + "\n"


def build() -> str:
    from figs.supp import sf_e7_grid_dev_c
    old = {k: os.environ.get(k) for k in ENV}
    with tempfile.TemporaryDirectory(prefix=f"refresh_{NAME}_") as tmp:
        t = Path(tmp)
        os.environ.pop("SUBLET_FIGS_IN_ROOT", None)
        os.environ.update({"SUBLET_FIGS_PDF_DIR": str(t / "pdf"), "SUBLET_FIGS_OUT_DIR": str(t / "out")})
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")        # GlyphSizeWarning: not checked for the fixture
                sf_e7_grid_dev_c.main([])
            return text_of(json.loads((t / "out" / f"{NAME}.json").read_text()))
        finally:
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if the fixture is stale")
    args = ap.parse_args(argv)
    text = build()
    path = HERE / f"{NAME}.json"
    if args.check:
        stale = not path.is_file() or path.read_text() != text
        print(f"{path.name}: {'stale' if stale else 'current'}")
        return 1 if stale else 0
    path.write_text(text)
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
