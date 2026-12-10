#!/usr/bin/env python3
"""
step07_retau_partial_overlap.py
===============================

Purpose
-------
#9  The indeterminate -> match demonstration was trivial: the observed
    Re_tau range [997.76, 1000.67] sits deep inside a query band 200 wide.
    This script adds bands that CUT the observed range, so the three
    outcomes and the two readings of a range query become visible:

      Q1  900 <= Re_tau <= 1100   band contains the whole range   -> match
      Q2 1000 <= Re_tau <= 1100   band cuts the range             -> WITHIN: non-match
                                                                   OVERLAPS: match
      Q3 1001 <= Re_tau <= 1100   band misses the range           -> non-match

    A stated bound, "the value lies within 1000 +/- 50" (an uncertainty
    interval), remains indeterminate for Q2 and Q3.  An observed sample range
    is not an uncertainty interval, and a search tolerance is part of the
    request (its band), not evidence about the value.

    It also reports the summary statistics with 4 significant figures
    (3-4 significant figures) and draws the new
    Figure 4b: the series, the bands, and the outcome table.

Input
-----
  --retau-file  the JHTDB friction-Reynolds-number series (two columns:
                time, Re_tau), e.g. downloaded from
                https://turbulence.idies.jhu.edu/docs/channel/retau.txt
  --demo-synthetic  a synthetic series for testing the code ONLY; the
                figure is watermarked and the numbers must not be reported

Outputs (in --out, default outputs/step07)
------------------------------------------
  retau_summary.json   statistics, checksum, outcomes
  fig4b_retau.pdf/png  the redesigned panel

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

import argparse
from pathlib import Path

import numpy as np

from fcaprofile import records as R
from fcaprofile import style
from fcaprofile.logic import TV, Interval, overlaps, within

BANDS = {"Q1": (900.0, 1100.0), "Q2": (1000.0, 1100.0), "Q3": (1001.0, 1100.0)}


def sig(x, n=4):
    """Round to n significant figures (for reporting only)."""
    return float(f"{x:.{n}g}")


def load_series(path):
    lines = Path(path).read_text().splitlines()
    header = len(lines) >= 2 and "Re_tau" in lines[0] and set(lines[1].strip()) == {"-"}
    data = np.loadtxt(path, skiprows=2 if header else 0)
    if data.ndim != 2 or data.shape[1] < 2:
        raise SystemExit("expected two columns: time, Re_tau")
    if not np.isfinite(data).all() or not np.all(np.diff(data[:, 0]) > 0):
        raise ValueError("nonfinite values or non-increasing times")
    return data[:, 0], data[:, 1], R.sha256_file(path)


def synthetic_series(n=800, seed=1):
    """AR(1) series with the published sample count and time range (code test only)."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0325, 26.0, n)
    x = np.zeros(n)
    for k in range(1, n):
        x[k] = 0.97 * x[k - 1] + 0.17 * rng.standard_normal()
    # rescale to the published range so the three bands behave as in the paper
    x = 997.7561 + (x - x.min()) / (x.max() - x.min()) * (1000.669 - 997.7561)
    return t, x, R.sha256_bytes(x.tobytes())


def outcomes(summary):
    """Outcome of each band for the pointer-only record and the summarised record."""
    rows = {}
    for q, (lo, hi) in BANDS.items():
        band = Interval(lo, hi)
        rows[q] = {"pointer_only": within(None, band).outcome,
                   "summary_within": within((summary,"range"), band).outcome,
                   "summary_overlaps": overlaps((summary,"range"), band).outcome,
                   "nominal_within":within((Interval(950,1050),"uncertain"),band).outcome}
    return rows


def plot(t, re, summary, table, out_stem, synthetic):
    fig = style.figure_mm(style.WIDTH_DOUBLE_MM, 86)
    ax_ctx = fig.add_axes([0.065, 0.43, 0.08, 0.47])
    ax_ts = fig.add_axes([0.26, 0.43, 0.70, 0.47])
    ax_tab = fig.add_axes([0.15, 0.04, 0.81, 0.24])

    # (a) context: the full Q1 band and where the data sit inside it
    lo1, hi1 = BANDS["Q1"]
    ax_ctx.axhspan(lo1, hi1, color=style.SHADE, lw=0)
    ax_ctx.plot([0.5, 0.5], [summary.lo, summary.hi], color=style.INK, lw=3,
                solid_capstyle="butt")
    ax_ctx.set_ylim(880, 1120)
    ax_ctx.set_xlim(0, 1)
    ax_ctx.set_xticks([])
    ax_ctx.spines["bottom"].set_visible(False)
    ax_ctx.set_ylabel(r"$Re_\tau$")
    ax_ctx.text(0.5, hi1 + 4, "Q1 band", ha="center", va="bottom", fontsize=5.5)
    ax_ctx.annotate("observed\nrange", xy=(0.5, summary.lo - 2), xytext=(0.5, 945),
                    fontsize=5.5, ha="center", va="center",
                    arrowprops=dict(arrowstyle="-", lw=0.4, color=style.INK))
    style.panel_label(ax_ctx, "a", dx_mm=-9)

    # (b) the series with the two bands that cut or miss the observed range
    ymin, ymax = summary.lo - 0.8, summary.hi + 1.4
    lo2, _ = BANDS["Q2"]
    lo3, _ = BANDS["Q3"]
    ax_ts.axhspan(lo2, ymax, color=style.SHADE, lw=0)
    ax_ts.axhline(lo3, color=style.INK, lw=0.5, ls=(0, (3, 2)))
    ax_ts.plot(t, re, color=style.INK, lw=0.6)
    ax_ts.set_ylim(ymin, ymax)
    ax_ts.set_xlim(t.min(), t.max())
    ax_ts.set_xlabel("time (JHTDB nondimensional units)")
    ax_ts.set_ylabel(r"$Re_\tau$")
    ax_ts.text(t.max() - 0.3, lo2 + 0.06, "Q2 band starts at 1000 (cuts the range)",
               ha="right", va="bottom", fontsize=6.5)
    ax_ts.text(t.max() - 0.3, lo3 + 0.06, "Q3 band starts at 1001 (misses the range)",
               ha="right", va="bottom", fontsize=6.5)
    ax_ts.ticklabel_format(axis="y", useOffset=False)
    style.panel_label(ax_ts, "b", dx_mm=-9)

    # (c) outcome table: black symbols, never colour; all positions in axes units
    ax_tab.axis("off")
    ax_tab.set_xlim(0, 1)
    ax_tab.set_ylim(0, 1)
    sym = {"match": TV.TRUE.symbol, "indeterminate": TV.UNKNOWN.symbol,
           "non-match": TV.FALSE.symbol}
    cols = ["Pointer only", "Summary (all)", "Summary (some)", "Stated bound 1000 ± 50 (all)"]
    keys = ["pointer_only", "summary_within", "summary_overlaps", "nominal_within"]
    for j, c in enumerate(cols):
        ax_tab.text(0.27 + 0.21 * j, 0.92, c, ha="center", va="center", fontsize=6.5)
    for i, q in enumerate(BANDS):
        y = 0.70 - 0.20 * i
        lo, hi = BANDS[q]
        ax_tab.text(0.0, y, f"{q}  [{lo:.0f}, {hi:.0f}]", va="center", fontsize=6.5)
        for j, k in enumerate(keys):
            ax_tab.text(0.27 + 0.21 * j, y, sym[table[q][k]], ha="center", va="center",
                        fontsize=8, fontfamily=style.SYMBOL_FONT)
    ax_tab.plot([0, 1], [0.82, 0.82], color=style.INK, lw=0.5)
    style.panel_label(ax_tab, "c", dx_mm=-2)

    if synthetic:
        style.watermark_demo(fig)
    return style.save(fig, out_stem)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--retau-file")
    src.add_argument("--demo-synthetic", action="store_true")
    ap.add_argument("--out", default="outputs/step07")
    args = ap.parse_args()
    out = Path(args.out)

    if args.demo_synthetic:
        print("*** SYNTHETIC DEMO: do not report these numbers ***")
        t, re, digest = synthetic_series()
    else:
        t, re, digest = load_series(args.retau_file)

    summary = Interval(float(re.min()), float(re.max()))
    # Bounds need enough digits to resolve comparisons with the band edges
    # (4 significant figures would print 1000.669 as 1001, i.e. ON the Q3 edge);
    # 6 for min/max, 4 for the mean, 2 for the standard deviation.
    stats = {"n": int(len(re)), "min": sig(re.min(), 6), "max": sig(re.max(), 6),
             "mean": sig(re.mean()), "sd": sig(re.std(ddof=1), 2),
             "full_precision": {"min": float(re.min()), "max": float(re.max())},
             "time_range": [float(t.min()), float(t.max())]}
    table = outcomes(summary)
    print(f"Re_tau series: n = {stats['n']}, range [{stats['min']}, {stats['max']}], "
          f"mean {stats['mean']}, sd {stats['sd']}")
    print("\nband          pointer-only    summary(within)  summary(overlaps)")
    for q, row in table.items():
        print(f"{q} {BANDS[q]}  {row['pointer_only']:15s} {row['summary_within']:16s} "
              f"{row['summary_overlaps']}")

    R.write_json(out / "retau_summary.json",
                 {"synthetic_demo": bool(args.demo_synthetic), "isSyntheticDemo": bool(args.demo_synthetic), "sha256": digest,
                  "statistics": stats, "bands": BANDS, "outcomes": table,
                  "note": "range bounds the sampled values only; it is not a "
                          "physical uncertainty or a convergence statement"})
    paths = plot(t, re, summary, table, out / "fig4b_retau", args.demo_synthetic)
    print("\nfigure:", ", ".join(map(str, paths)))


if __name__ == "__main__":
    main()
