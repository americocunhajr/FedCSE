#!/usr/bin/env python3
"""
figures.py
==============

Draw Figures 1-5 of the manuscript at their final printed size.

Why this script exists
----------------------
Earlier versions drew every figure 183 mm wide and LaTeX shrank it to the
144 mm text width of the DCE class (409.72 pt), so 6 pt labels printed at
about 4.7 pt.  Here every figure is drawn 144 mm wide and placed at 100 %,
so a 6.5 pt label prints at 6.5 pt.  The smallest label is 6 pt.

Data sources (nothing is typed by hand)
---------------------------------------
  Figure 2  outputs/step01/metrics.json             open W-H score
  Figure 3  outputs/step11/readiness_from_records.json   every matrix cell
            manuscript/figure_scripts/simp40x40_states.npz TOP density field
  Figure 4  manuscript/audit/sources/jhtdb_re_tau.txt  the 800 published samples
            fcaprofile.logic                          query outcomes

Run
---
  python figures.py        # writes manuscript/figure{1..4}_*.pdf and .png

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : November 2026
"""

import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import (Arc, Circle, Ellipse, FancyArrowPatch, FancyBboxPatch,
                                Polygon, Rectangle, Wedge)
from matplotlib.path import Path as MPath

from fcaprofile.logic import TV, Interval, overlaps, within

ROOT = Path(__file__).resolve().parent
MAN = ROOT.parent / "manuscript"

# ----------------------------------------------------------------------
# Style: one place for sizes, so every figure obeys the same minimum
# ----------------------------------------------------------------------
WIDTH = 144.0          # mm, = \textwidth of CUP-JNL-DCE (409.72 TeX pt)
FS = 6.5               # body labels
FS_SMALL = 6.0         # edge labels and legends (the minimum)
FS_HEAD = 7.0          # column and node headers
FS_TITLE = 7.5         # panel titles
FS_PANEL = 8.5         # panel letters
INK = "#1A1A1A"
GREY = "#5A5A5A"
RULE = "#D0D0D0"
PALE = "#F4F4F4"
SHADE = "#E6E6E6"
ORIGIN = {"simulation": "#0072B2", "experiment": "#E69F00",
          "field-monitoring": "#CC79A7"}          # Okabe-Ito, colour-blind safe

for font in (ROOT / "fonts_bundle").rglob("*.ttf"):
    font_manager.fontManager.addfont(str(font))
mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
    "mathtext.fontset": "custom", "mathtext.rm": "Liberation Sans",
    "mathtext.it": "Liberation Sans:italic", "mathtext.bf": "Liberation Sans:bold",
    "font.size": FS, "axes.labelsize": FS, "xtick.labelsize": FS_SMALL,
    "ytick.labelsize": FS_SMALL, "axes.linewidth": .5, "lines.linewidth": .7,
    "xtick.major.width": .5, "ytick.major.width": .5, "xtick.major.size": 2.2,
    "ytick.major.size": 2.2, "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.hashsalt": "dce-figures",
})
MM = 1 / 25.4


def canvas(height, width=WIDTH):
    """Figure whose data coordinates are millimetres on the printed page."""
    fig = plt.figure(figsize=(width * MM, height * MM))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def T(ax, x, y, s, size=FS, weight="normal", ha="left", va="center", color=INK, **kw):
    assert size >= FS_SMALL, f"label {s!r} below the {FS_SMALL} pt minimum"
    return ax.text(x, y, s, fontsize=size, fontweight=weight, ha=ha, va=va, color=color, **kw)


def L(ax, x0, y0, x1, y1, lw=.6, ls="-", color=INK, z=2):
    return ax.plot([x0, x1], [y0, y1], lw=lw, ls=ls, color=color, zorder=z,
                   solid_capstyle="butt")[0]


def box(ax, x, y, w, h, fc="white", ec=INK, lw=.6, round_=0.0, z=3, **kw):
    if round_:
        p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={round_}",
                           fc=fc, ec=ec, lw=lw, zorder=z, **kw)
    else:
        p = Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z, **kw)
    ax.add_patch(p)
    return p


def arrow(ax, points, lw=.65, ls="-", head=5.0, style="-|>", z=4, color=INK):
    """Poly-line arrow through `points` (mm); head size in points."""
    path = MPath(points, [MPath.MOVETO] + [MPath.LINETO] * (len(points) - 1))
    ax.add_patch(FancyArrowPatch(path=path, arrowstyle=style, mutation_scale=head, lw=lw,
                                 linestyle=ls, color=color, zorder=z, shrinkA=0, shrinkB=0,
                                 joinstyle="miter", capstyle="butt"))


def cylinder(ax, x, y, w=6, h=6, fc="white"):
    box(ax, x, y + .9, w, h - 1.8, fc=fc, ec="none", lw=0, z=4)
    L(ax, x, y + .9, x, y + h - .9, lw=.5, z=5)
    L(ax, x + w, y + .9, x + w, y + h - .9, lw=.5, z=5)
    ax.add_patch(Ellipse((x + w / 2, y + h - .9), w, 1.8, fc=fc, ec=INK, lw=.5, zorder=5))
    ax.add_patch(Arc((x + w / 2, y + .9), w, 1.8, theta1=180, theta2=360, lw=.5, color=INK, zorder=5))


def lock(ax, x, y, s=1.0):
    box(ax, x, y, 2.6 * s, 2.2 * s, lw=.5)
    ax.add_patch(Arc((x + 1.3 * s, y + 2.2 * s), 1.7 * s, 2.0 * s, theta1=0, theta2=180,
                     lw=.55, color=INK, zorder=3))


def record_icon(ax, x, y, w=3.2, h=4.0):
    """A profile record: a page with a folded corner."""
    c = 1.0
    ax.add_patch(Polygon([(x, y), (x + w, y), (x + w, y + h - c), (x + w - c, y + h), (x, y + h)],
                         fc="white", ec=INK, lw=.5, zorder=4))
    L(ax, x + w - c, y + h, x + w - c, y + h - c, lw=.4, z=5)
    L(ax, x + w - c, y + h - c, x + w, y + h - c, lw=.4, z=5)
    for k in range(2):
        L(ax, x + .6, y + 1.0 + k * .9, x + w - .6, y + 1.0 + k * .9, lw=.3, color=GREY, z=5)


def evidence(ax, x, y, s, r=1.05):
    """Supported (filled), partial (half), absent (open), not assessed (dash).

    Permission rows reuse filled (explicit) and half (conditional) and add
    "?" (undetermined) and a cross (prohibition)."""
    if s == "U":
        T(ax, x, y, "?", FS_HEAD, "bold", ha="center", family="DejaVu Sans")
        return
    if s == "X":
        T(ax, x, y, "✕", FS_HEAD, ha="center", family="DejaVu Sans")
        return
    if s == "C":
        s = "P"
    if s == "S":
        ax.add_patch(Circle((x, y), r, fc=INK, ec=INK, lw=.5, zorder=4))
    elif s == "P":
        ax.add_patch(Circle((x, y), r, fc="white", ec=INK, lw=.5, zorder=4))
        ax.add_patch(Wedge((x, y), r, -90, 90, fc=INK, ec="none", zorder=5))
    elif s == "A":
        ax.add_patch(Circle((x, y), r, fc="white", ec=INK, lw=.5, zorder=4))
    else:
        L(ax, x - .9, y, x + .9, y, lw=.7)


def stripe(ax, x, y, w, h, origin):
    box(ax, x, y, w, h, fc=ORIGIN[origin], ec="none", lw=0, z=5)


def panel(ax, x, y, letter, title=None):
    T(ax, x, y, letter, FS_PANEL, "bold")
    if title:
        T(ax, x + 4.5, y, title, FS_TITLE, "bold")


def save(fig, stem):
    MAN.mkdir(exist_ok=True)
    fig.savefig(MAN / f"{stem}.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(MAN / f"{stem}.png", dpi=300)
    plt.close(fig)
    return MAN / f"{stem}.pdf"


# ======================================================================
# Figure 1: the reuse decision and the federation that supports it
# ======================================================================
def figure1():
    fig, ax = canvas(98)

    # ---------- (a) the scientific decision --------------------------
    panel(ax, 1, 95.5, "a", "Recorded evidence decides between reuse and recomputation")
    L(ax, 72, 54, 72, 90, color=RULE, lw=.5)
    questions = ["regime", "resolution", "conditions", "provenance", "reuse terms"]
    slots = [(4, 74), (26, 74), (48, 74), (4, 69.5), (26, 69.5)]

    T(ax, 3, 89.5, "Evidence cannot be checked", FS, "bold")
    cylinder(ax, 4, 78.5, 6.5, 6.5)
    T(ax, 12.5, 81.75, "Existing dataset")
    for q, (x, y) in zip(questions, slots):
        evidence(ax, x + 1.1, y, "A")
        T(ax, x + 3.3, y, q + "?")
    for k, x in enumerate((4, 26)):
        box(ax, x, 58.5, 20, 7, fc=PALE, ec=GREY)
        T(ax, x + 10, 63.4, f"Group {k + 1}", ha="center")
        T(ax, x + 10, 60.6, "new HPC run", ha="center")
        arrow(ax, [(x + 10, 58.5), (x + 10, 56.3)], head=4)
        cylinder(ax, x + 7.5, 52.6, 5, 3.6)
    box(ax, 48, 58.5, 20, 7, fc="white", ec=GREY)
    T(ax, 58, 63.4, "Group 3", ha="center")
    T(ax, 58, 60.6, "unchecked reuse", ha="center")
    T(ax, 58, 55.0, "regime may not match", FS_SMALL, ha="center", color=GREY)

    T(ax, 75, 89.5, "Shared profile supports informed reuse", FS, "bold")
    box(ax, 76, 78.5, 19, 6.5, fc=PALE, ec=GREY)
    T(ax, 85.5, 81.75, "One HPC run", ha="center")
    arrow(ax, [(95, 81.75), (101.5, 81.75)], head=4)
    cylinder(ax, 102, 78.5, 6.5, 6.5)
    record_icon(ax, 109.5, 79.6, 3.2, 4.2)
    T(ax, 114.5, 81.75, "Dataset + profile record")
    for q, (x, y) in zip(questions, slots):
        evidence(ax, x + 73.1, y, "S")
        T(ax, x + 75.3, y, q)
    for k, x in enumerate((76, 98)):
        box(ax, x, 58.5, 20, 7, fc="white", ec=GREY)
        T(ax, x + 10, 63.4, f"Group {k + 1}", ha="center")
        T(ax, x + 10, 60.6, "reuses record", ha="center")
    box(ax, 120, 58.5, 20, 7, fc=PALE, ec=GREY)
    T(ax, 130, 63.4, "Group 3", ha="center")
    T(ax, 130, 60.6, "new HPC run", ha="center")
    arrow(ax, [(130, 58.5), (130, 56.3)], head=4)
    cylinder(ax, 127.5, 52.6, 5, 3.6)
    T(ax, 126, 55.0, "record shows that Group 3's regime is not covered", FS_SMALL, ha="right", color=GREY)
    # ---------- (b) the federation ------------------------------------
    L(ax, 1, 50.5, 143, 50.5, color=RULE, lw=.5)
    panel(ax, 1, 47.5, "b", "Federation connects independently governed repositories")
    providers = [("JHTDB", "simulation"), ("Topology\noptimization", "simulation"),
                 ("BistableX", "experiment"), ("nonlinear\nbenchmark.org", "experiment"),
                 ("ESM", "field-monitoring"), ("Real\nVibrations", "field-monitoring")]
    bw, gap, x0, yb, hb, bus = 22.2, 1.36, 1.0, 23.5, 20.0, 19.5
    for i, (name, origin) in enumerate(providers):
        x = x0 + i * (bw + gap)
        cx = x + bw / 2
        box(ax, x, yb, bw, hb, ec=GREY, lw=.5)
        stripe(ax, x, yb, 1.1, hb, origin)
        T(ax, cx + .5, yb + 16.2, name, FS, "bold", ha="center", linespacing=1.0)
        cylinder(ax, x + 4.5, yb + 7.3, 5, 5)
        lock(ax, x + 12.5, yb + 7.6, .85)
        box(ax, x + 2.4, yb + 1.6, 13.0, 4.2, fc=PALE, lw=.5)
        T(ax, x + 8.9, yb + 3.7, "adapter", FS_SMALL, ha="center")
        arrow(ax, [(x + 15.4, yb + 3.7), (x + 16.6, yb + 3.7)], lw=.5, head=3)
        record_icon(ax, x + 16.8, yb + 1.6, 3.4, 4.2)
        L(ax, x + 18.5, yb, x + 18.5, bus, lw=.55, ls=(0, (3, 2)))
    L(ax, 1, bus, 143, bus, lw=.7, ls=(0, (4, 2)))
    T(ax, 142.5, bus - 2.1, "Level 1 interface (specified): profile records, OPTIMADE-style filter subset",
      FS_SMALL, ha="right", color=GREY)

    # Registry routes queries; the user receives answers with reasons.
    box(ax, 55, 3.5, 22, 8, fc=PALE)
    T(ax, 66, 7.5, "Registry", FS_HEAD, "bold", ha="center")
    arrow(ax, [(66, 11.5), (66, bus)], ls=(0, (3, 2)), head=4, style="<|-|>")
    T(ax, 67.2, 15.0, "routes to adapters", FS_SMALL)
    box(ax, 1, 3.5, 22, 8)
    T(ax, 12, 7.5, "User", FS_HEAD, "bold", ha="center")
    arrow(ax, [(23, 9.4), (55, 9.4)], head=4)
    T(ax, 39, 10.9, "query", FS_SMALL, ha="center")
    arrow(ax, [(55, 5.6), (23, 5.6)], head=4)
    T(ax, 39, 4.0, "answers with reasons", FS_SMALL, ha="center")
    # Levels 2-3 connect the user directly to one provider (JHTDB web services).
    arrow(ax, [(4.5, 11.5), (4.5, yb)], lw=.75, head=4, style="<|-|>")
    arrow(ax, [(8.5, 11.5), (8.5, yb)], lw=1.5, head=4.5, style="<|-|>")
    # Legend
    lx = 88
    for k, (lw, ls, lab) in enumerate([(.7, (0, (4, 2)), "Level 1 metadata discovery (specified)"),
                                       (.75, "-", "Level 2 controlled access (future)"),
                                       (1.5, "-", "Level 3 compute-to-data (future)")]):
        y = 11.6 - k * 3.6
        L(ax, lx, y, lx + 7, y, lw=lw, ls=ls)
        T(ax, lx + 8.5, y, lab, FS_SMALL)
    return save(fig, "figure1_problem_federation")


# ======================================================================
# Figure 2: the open Wiener-Hammerstein lineage (no in-figure title)
# ======================================================================
def figure2():
    metrics = json.loads((ROOT / "outputs/step01/metrics.json").read_text())
    score = metrics["details"]["loader_prefix"]["output_error"]["rmse_mV"]
    fig, ax = canvas(75)
    h = 10.0
    nodes = {  # key: (x, y, w, label, origin-stripe)
        "env": (2, 57, 23, "Execution\nenvironment", None),
        "def": (104, 57, 22, "Benchmark\ndefinition", None),
        "data": (20, 34, 19, "Measured\ndataset", "experiment"),
        "train": (46, 34, 18, "Training\nrun", None),
        "model": (71, 34, 18, "Trained\nLTI model", "experiment"),
        "eval": (96, 34, 18, "Evaluation\nrun", None),
        "result": (121, 34, 19, f"Open result\n{score:.1f} mV", "experiment"),
        "prun": (58, 6, 25, "Published\nevaluation run", None),
        "pres": (116, 6, 24, "Published result\n43.4 mV", "experiment"),
    }
    for key, (x, y, w, label, origin) in nodes.items():
        shape = "round"
        if key in ("train", "eval", "prun"):
            box(ax, x, y, w, h, fc=PALE, lw=.6)                # activities
        else:
            box(ax, x, y, w, h, lw=.6, round_=1.0)              # entities
        if origin:
            stripe(ax, x + .45, y + .7, .9, h - 1.4, origin)
        T(ax, x + w / 2 + (.4 if origin else 0), y + h / 2, label, FS, ha="center",
          linespacing=1.05)

    def label(x, y, s, ha="center"):
        T(ax, x, y, s, FS_SMALL, ha=ha, bbox=dict(fc="white", ec="none", pad=.4), zorder=6)

    mid = 34 + h / 2
    # Open workflow (solid): process runs left to right, provenance points back.
    arrow(ax, [(46, mid), (39, mid)]);  label(42.5, 46.5, "training-data")
    arrow(ax, [(71, mid), (64, mid)]);  label(67.5, 31.0, "generated-by")
    arrow(ax, [(96, mid), (89, mid)]);  label(92.5, 31.0, "input")
    arrow(ax, [(121, mid), (114, mid)]); label(117.5, 31.0, "generated-by")
    arrow(ax, [(55, 44), (55, 62), (25, 62)]); label(40, 64.0, "execution-environment")
    arrow(ax, [(99, 44), (99, 70), (13.5, 70), (13.5, 67)])
    label(50, 71.9, "execution-environment")
    arrow(ax, [(110, 44), (110, 57)]); label(111.2, 50.5, "evaluation-benchmark", ha="left")
    arrow(ax, [(105, 34), (105, 26), (33, 26), (33, 34)]); label(69, 26, "input (test slice)")
    env = json.loads((ROOT / "outputs/step05/canonical_records/wh__trained-model.jsonld").read_text())
    env = env["eng:trainingEnvelope"]["eng:parameters"]
    amp, band = env["eng:inputAmplitude"], env["eng:inputBand"]
    T(ax, 78, 49.4, f"training-input envelope: $u \\in [{amp['eng:min']:.2f}, {amp['eng:max']:.2f}]$ V\n"
      f"99 % input power in {band['eng:min']:.0f}–{band['eng:max']:.0f} Hz",
      FS_SMALL, ha="center", linespacing=1.1)
    # Source-reported workflow (dashed).
    d = (0, (3.5, 2))
    arrow(ax, [(116, 11), (83, 11)], ls=d); label(99.5, 13.3, "generated-by")
    arrow(ax, [(58, 11), (26, 11), (26, 34)], ls=d); label(42, 13.3, "input")
    arrow(ax, [(76, 16), (76, 20), (143, 20), (143, 62), (126, 62)], ls=d)
    label(110, 20, "evaluation-benchmark")
    # Key
    L(ax, 2, 5.4, 8, 5.4); T(ax, 9.2, 5.4, "open workflow (this work)", FS_SMALL)
    L(ax, 2, 2.2, 8, 2.2, ls=d); T(ax, 9.2, 2.2, "source-reported workflow", FS_SMALL)
    box(ax, 98, .8, 3.2, 2.6, fc=PALE, lw=.5); T(ax, 102.2, 2.1, "activity", FS_SMALL)
    box(ax, 113, .8, 3.2, 2.6, lw=.5, round_=.6); T(ax, 117.2, 2.1, "asset", FS_SMALL)
    stripe(ax, 125.5, .8, .9, 2.6, "experiment"); T(ax, 127.4, 2.1, "experimental", FS_SMALL)
    return save(fig, "figure2_cross_asset_contract")


# ======================================================================
# Figure 3: physical systems (a) and readiness derived from records (b)
# ======================================================================
def _cell_header(ax, x, y, name, origin, sub):
    T(ax, x, y, name, FS_HEAD, "bold")
    L(ax, x, y - 2.3, x + 45, y - 2.3, color=RULE, lw=.5)
    L(ax, x, y - 2.3, x + 8, y - 2.3, color=ORIGIN[origin], lw=1.8, z=3)
    T(ax, x, y - 24.0, sub, FS_SMALL, color=GREY)


def _clamp(ax, x, y, h):
    L(ax, x, y, x, y + h, lw=.7)
    for yy in np.arange(y + .4, y + h, 1.3):
        L(ax, x - 1.3, yy - .9, x, yy, lw=.4)


def _channel(ax, x, y):
    for yy, sgn in ((y + 4, -1), (y + 16, 1)):
        L(ax, x + 1, yy, x + 25, yy, lw=.7)
        for xx in np.arange(x + 1.5, x + 25, 2.2):
            L(ax, xx, yy, xx + 1.2, yy + sgn * 1.0, lw=.4)
    for dy, length in ((6.5, 7), (10, 12), (13.5, 7)):         # mean-velocity profile
        arrow(ax, [(x + 4, y + dy), (x + 4 + length, y + dy)], lw=.55, head=3.5)
    L(ax, x + 4, y + 4, x + 4, y + 16, lw=.5, color=GREY)
    arrow(ax, [(x + 28, y + 10), (x + 28, y + 16)], lw=.45, head=3, style="<|-|>")
    arrow(ax, [(x + 28, y + 10), (x + 28, y + 4)], lw=.45, head=3)
    T(ax, x + 29.3, y + 10, "$2h$")
    T(ax, x + 34, y + 16.5, r"$Re_\tau \approx 1000$")
    T(ax, x + 34, y + 12.5, "no-slip walls")
    T(ax, x + 34, y + 8.8, "periodic $x$, $z$")
    T(ax, x + 9, y + 1.0, r"$U(y)$", FS_SMALL, ha="center")


def _top(ax, x, y):
    with np.load(MAN / "figure_scripts/simp40x40_states.npz") as data:
        rho = data["iter100"]
    xs = np.linspace(x + 3, x + 19, rho.shape[1] + 1)
    ys = np.linspace(y + 2.5, y + 17.5, rho.shape[0] + 1)
    ax.pcolormesh(xs, ys, rho, cmap="Greys", vmin=0, vmax=1, shading="flat", zorder=2)
    box(ax, x + 3, y + 2.5, 16, 15, fc="none", lw=.5)
    _clamp(ax, x + 3, y + 2.5, 15)
    arrow(ax, [(x + 20.2, y + 12), (x + 20.2, y + 5.5)], lw=.6, head=4)
    T(ax, x + 21.4, y + 9.5, "$F$")
    T(ax, x + 25.5, y + 16.5, "illustrative run:")
    T(ax, x + 25.5, y + 12.5, r"$\rho_e \in [0, 1]$, 40 × 40")
    T(ax, x + 25.5, y + 8.8, "$p = 3$, volume 0.5")


def _bistable(ax, x, y):
    box(ax, x + 1, y + 2, 9, 4.5, fc=SHADE, lw=.5)
    T(ax, x + 5.5, y + 4.25, "shaker", FS_SMALL, ha="center")
    L(ax, x + 5.5, y + 6.5, x + 5.5, y + 10.5, lw=.6)
    arrow(ax, [(x + 2.2, y + 8.0), (x + 2.2, y + 11.5)], lw=.45, head=3, style="<|-|>")
    T(ax, x + 1.0, y + 13.0, r"$a(t)$", FS_SMALL)
    box(ax, x + 4.2, y + 10.5, 2.6, 4.5, fc=SHADE, lw=.5)
    box(ax, x + 6.8, y + 12.3, 15, 1.0, fc=SHADE, lw=.45)               # beam
    box(ax, x + 21.8, y + 11.4, 2.2, 2.8, fc=SHADE, lw=.45)             # tip magnet
    box(ax, x + 26, y + 15.0, 2.2, 2.8, lw=.45)
    box(ax, x + 26, y + 7.8, 2.2, 2.8, lw=.45)
    T(ax, x + 30, y + 13.0, "magnets", FS_SMALL)
    T(ax, x + 14, y + 16.5, "piezo beam", FS_SMALL, ha="center")
    L(ax, x + 10, y + 12.3, x + 10, y + 8.5, lw=.45)
    L(ax, x + 10, y + 8.5, x + 14, y + 8.5, lw=.45)
    box(ax, x + 14, y + 7.6, 5, 1.8, lw=.45)
    L(ax, x + 19, y + 8.5, x + 21, y + 8.5, lw=.45)
    L(ax, x + 21, y + 8.5, x + 21, y + 12.3, lw=.45)
    T(ax, x + 16.5, y + 5.9, "$R$", FS_SMALL, ha="center")
    T(ax, x + 30, y + 6.0, r"$V(t)$ on $R$", FS_SMALL)


def _wh(ax, x, y):
    T(ax, x + .5, y + 13.3, "$u(t)$")
    arrow(ax, [(x + 1, y + 10), (x + 4.5, y + 10)], head=3.5)
    for bx, s, fill in ((4.5, "$G_1$", "white"), (15.5, "$f$", SHADE), (26.5, "$G_2$", "white")):
        box(ax, x + bx, y + 6.5, 8, 7, fc=fill, lw=.6)
        T(ax, x + bx + 4, y + 10, s, FS_HEAD, ha="center")
    arrow(ax, [(x + 12.5, y + 10), (x + 15.5, y + 10)], head=3.5)
    arrow(ax, [(x + 23.5, y + 10), (x + 26.5, y + 10)], head=3.5)
    arrow(ax, [(x + 34.5, y + 10), (x + 38, y + 10)], head=3.5)
    T(ax, x + 36.5, y + 13.3, "$y(t)$")
    for bx, s in ((8.5, "LTI"), (19.5, "static"), (30.5, "LTI")):
        T(ax, x + bx, y + 4.6, s, FS_SMALL, ha="center")
    T(ax, x + .5, y + 17.3, r"$T_s = 19.53\,\mu$s", FS_SMALL)


def _esm(ax, x, y):
    L(ax, x + 1, y + 14, x + 44, y + 14, lw=.7)
    for xx in np.arange(x + 1.5, x + 44, 2.2):
        L(ax, xx, y + 14, xx + 1.0, y + 13.0, lw=.35)
    ax.scatter([x + 5], [y + 4.5], s=14, marker="*", c=INK, zorder=5, linewidths=0)
    arrow(ax, [(x + 6, y + 5), (x + 31, y + 13.8)], lw=.6, head=3.5)
    box(ax, x + 30, y + 14, 3, 2.6, fc=SHADE, lw=.5)
    T(ax, x + 31.5, y + 18.3, "station", FS_SMALL, ha="center")
    T(ax, x + 1, y + 1.3, "$M_w$ 6.1, depth 9.5 km", FS_SMALL)
    T(ax, x + 16.5, y + 5.6, r"$R_\mathrm{epi}$ = 42.4 km", FS_SMALL)
    T(ax, x + 1.2, y + 16.3, r"$V_{s30}$ = 190 m/s, EC8 C", FS_SMALL)
    T(ax, x + 34.5, y + 9.6, r"$a(t)$, cm/s$^2$", FS_SMALL)
    T(ax, x + 34.5, y + 5.6, r"$\Delta t$ = 5 ms", FS_SMALL)
    T(ax, x + 34.5, y + 2.0, "0.04–30 Hz", FS_SMALL)


def _vibration(ax, x, y):
    ax.plot([x + 1, x + 3, x + 7, x + 15, x + 20, x + 24],
            [y + 6, y + 10, y + 12.5, y + 12.5, y + 10, y + 6], lw=.6, color=INK)
    L(ax, x + 1, y + 6, x + 24, y + 6, lw=.6)
    ax.add_patch(Circle((x + 6, y + 4.6), 1.6, fc="white", ec=INK, lw=.55, zorder=3))
    ax.add_patch(Circle((x + 19, y + 4.6), 1.6, fc="white", ec=INK, lw=.55, zorder=3))
    box(ax, x + 4.5, y + 10.9, 3.2, 1.8, fc=INK, lw=.4, z=5)           # sensor on hood
    L(ax, x + 6.1, y + 12.7, x + 6.1, y + 15.5, lw=.45)
    L(ax, x + 6.1, y + 15.5, x + 27, y + 15.5, lw=.45)
    arrow(ax, [(x + 27, y + 15.5), (x + 30, y + 15.5)], lw=.45, head=3)
    box(ax, x + 30, y + 13.3, 13, 4.4, lw=.55)
    T(ax, x + 36.5, y + 15.5, "KIT-1", FS_SMALL, ha="center")
    T(ax, x + 27, y + 10.2, r"$a(t)$ in $g$, 3 axes", FS_SMALL)
    T(ax, x + 27, y + 6.8, "20 kHz", FS_SMALL)
    T(ax, x + 27, y + 3.4, "idle, 700 rpm", FS_SMALL)
    T(ax, x + 1, y + 17.6, "hood sensor", FS_SMALL)


ROW_LABEL = {"Training permitted": "Model training", "Redistribution permitted": "Redistribution"}
MARK = {"curator-computed": "c", "newly-generated": "†"}


def _mark(row, name):
    """Enrichment mark of one cell, read from its stored evidence origin."""
    use = row.get("use", {}).get(name)
    if use and use["interpretation"] == "curator-interpretation" and row["cells"][name] in ("S", "C"):
        return "i"
    return MARK.get(row["evidence_origin"][name])


def figure3():
    data = json.loads((ROOT / "outputs/step11/readiness_from_records.json").read_text())
    rows, order = data["rows"], data["row_order"]
    H = 166.0   # v37: 11 mm less vertical whitespace so that figure and caption fit one page
    fig, ax = canvas(H)

    # ---------- (a) engineering schematics, 3 x 2 grid ------------------
    panel(ax, 1, H - 2.5, "a", "Physical systems and recorded quantities")
    cells = [("JHTDB", "simulation", "Channel-flow DNS · simulation", _channel),
             ("TOP", "simulation", "Illustrative SIMP cantilever · simulation", _top),
             ("BistableX", "experiment", "Piezoelectric harvester · experiment", _bistable),
             ("Wiener–Hammerstein", "experiment", "Nonlinear circuit · experiment", _wh),
             ("ESM", "field-monitoring", "Strong-motion record · field monitoring", _esm),
             ("Real Vibrations", "field-monitoring", "Vehicle-hood record · field monitoring",
              _vibration)]
    for k, (name, origin, sub, draw) in enumerate(cells):
        cx, cy = 1 + (k % 3) * 48, (H - 9) - (k // 3) * 28.5
        _cell_header(ax, cx, cy, name, origin, sub)
        draw(ax, cx, cy - 22.0)

    # ---------- (b) readiness matrix from the canonical records ---------
    top = H - 66.5
    L(ax, 1, top + 3, 143, top + 3, color=RULE, lw=.5)
    panel(ax, 1, top, "b", "Assessments stored in the reference records")
    label_w, ncol = 41.0, len(rows)
    colw = (WIDTH - 1 - label_w) / ncol
    xc = [label_w + colw * (i + .5) for i in range(ncol)]
    names = {"Real Vibrations": "Real\nVibrations"}
    for i, r in enumerate(rows):
        stripe(ax, xc[i] - 6, top - 3.2, 12, 1.0, r["origin"])
        T(ax, xc[i], top - 7.6, names.get(r["label"], r["label"]), FS, "bold", ha="center",
          linespacing=1.0)
    y = top - 11.5
    L(ax, 1, y, 143, y, lw=.6)
    groups = [("Scientific context (ten macro aspects)", order[:10]),
              ("Governance and integrity", order[10:18]),
              ("Execution evidence", order[18:])]
    step = 3.1
    for g, (gname, members) in enumerate(groups):   # y = bottom edge of the last row
        y -= 3.1
        T(ax, 2, y, gname, FS, style="italic", color=GREY)
        y -= 1.7
        for name in members:
            yc = y - step / 2
            if name == "Fidelity and uncertainty":
                box(ax, 1, y - step, 142, step, fc="#EFEFEF", ec="none", lw=0, z=1)
            T(ax, 2.5, yc, ROW_LABEL.get(name, name))
            for i, r in enumerate(rows):
                evidence(ax, xc[i], yc, r["cells"][name])
                mark = _mark(r, name)
                if mark:
                    T(ax, xc[i] + 1.7, yc + .55, mark, FS_SMALL)
            y -= step
            if name != members[-1]:
                L(ax, 1, y, 143, y, color=RULE, lw=.3, z=0)
        L(ax, 1, y, 143, y, lw=.6 if g == len(groups) - 1 else .45, color=INK if g == len(groups) - 1 else GREY)
    # Legend: evidence grades, permission status, evidence origin, data origin
    ly = y - 3.0
    for x, s_, lab in ((3, "S", "supported"), (22, "P", "partial"), (38, "A", "absent"),
                       (53, "-", "not assessed")):
        evidence(ax, x, ly, s_)
        T(ax, x + 2.2, ly, lab, FS_SMALL)
    T(ax, 75, ly, "c  computed from the source in this study", FS_SMALL)
    ly -= 3.3
    T(ax, 1.5, ly, "Permission rows:", FS_SMALL)
    for x, s_, lab in ((22, "C", "conditional"), (38, "U", "undetermined"), (56, "X", "prohibited")):
        evidence(ax, x, ly, s_)
        T(ax, x + 2.2, ly, lab, FS_SMALL)
    T(ax, 75, ly, "i  permission read from a general licence", FS_SMALL)
    ly -= 3.3
    for x, o, lab in ((3, "simulation", "simulation"), (22, "experiment", "experiment"),
                      (41, "field-monitoring", "field monitoring")):
        stripe(ax, x - 1.5, ly - .6, 3, 1.2, o)
        T(ax, x + 2.2, ly, lab, FS_SMALL)
    T(ax, 75, ly, "†  generated by the open W–H workflow of this work", FS_SMALL)
    ly -= .6
    assert ly - 1.0 > 0, "matrix does not fit the canvas"
    return save(fig, "figure3_metadata_readiness")


# ======================================================================
# Figure 4: observed ranges versus uncertain values
# ======================================================================
BANDS = {"Q1": (900.0, 1100.0), "Q2": (1000.0, 1100.0), "Q3": (1001.0, 1100.0), "Q4": (999.0, 999.5)}


def figure4():
    series = np.loadtxt(MAN / "audit/sources/jhtdb_re_tau.txt", skiprows=2)
    t, re = series[:, 0], series[:, 1]
    assert len(re) == 800
    rng = Interval(float(re.min()), float(re.max()))
    bound = Interval(950.0, 1050.0)      # the value is stated to lie in 1000 +/- 50
    q4 = Interval(*BANDS["Q4"])
    assert rng.lo < q4.lo and q4.hi < rng.hi, "Q4 must lie strictly inside the observed range"
    table = {q: {"pointer": within(None, Interval(*b)),
                 "all": within((rng, "range"), Interval(*b)),
                 "some": overlaps((rng, "range"), Interval(*b)),
                 "declared": overlaps((rng, "declared"), Interval(*b)),
                 "bound": within((bound, "uncertain"), Interval(*b))}
             for q, b in BANDS.items()}
    H_ = 86.0
    fig = plt.figure(figsize=(WIDTH * MM, H_ * MM))
    W_ = WIDTH

    def axes(x, y, w, h):          # rectangle in mm
        return fig.add_axes((x / W_, y / H_, w / W_, h / H_))

    # (a) where the observed range sits in the Q1 band
    a = axes(12, 42, 11, 38)
    a.axhspan(*BANDS["Q1"], color=SHADE, lw=0)
    a.plot([.5, .5], [rng.lo, rng.hi], color=INK, lw=3.0, solid_capstyle="butt")
    a.set(xlim=(0, 1), ylim=(880, 1120), xticks=[])
    a.spines["bottom"].set_visible(False)
    a.set_ylabel(r"$Re_\tau$", labelpad=1)
    a.text(.5, 1103, "Q1", ha="center", va="bottom", fontsize=FS_SMALL)
    a.annotate("observed\nextrema", xy=(.5, rng.lo - 3), xytext=(.5, 945), fontsize=FS_SMALL,
               ha="center", va="center", arrowprops=dict(arrowstyle="-", lw=.4, color=INK))
    fig.text(1 / W_, 83 / H_, "a", fontsize=FS_PANEL, fontweight="bold", va="center")

    # (b) the 800 published samples and the band edges that matter
    b = axes(40, 42, 101, 38)
    ymin, ymax = rng.lo - .8, rng.hi + 1.4
    b.axhspan(BANDS["Q2"][0], ymax, color=SHADE, lw=0)
    with mpl.rc_context({"hatch.linewidth": .35, "hatch.color": "#8A8A8A"}):
        b.axhspan(*BANDS["Q4"], fc="none", ec="#8A8A8A", hatch="////", lw=0)
    b.axhline(BANDS["Q3"][0], color=INK, lw=.5, ls=(0, (3, 2)))
    b.plot(t, re, color=INK, lw=.6)
    b.set(xlim=(t.min(), t.max()), ylim=(ymin, ymax))
    b.ticklabel_format(axis="y", useOffset=False)
    b.set_xlabel("time (JHTDB nondimensional units)", labelpad=1.5)
    b.set_ylabel(r"$Re_\tau$", labelpad=1)
    b.text(t.max() - .3, BANDS["Q3"][0] + .07, "Q3 starts at 1001: misses the range",
           ha="right", va="bottom", fontsize=FS_SMALL)
    b.text(t.max() - .3, BANDS["Q2"][0] + .07, "Q2 starts at 1000: contains the maximum",
           ha="right", va="bottom", fontsize=FS_SMALL)
    b.text(.3, ymin + .62, "hatched: Q4 = [999, 999.5], inside the range, holds neither extremum",
           fontsize=FS_SMALL, va="bottom")
    b.text(.3, ymin + .2, f"n = 800, extrema [{rng.lo:.2f}, {rng.hi:.2f}]",
           fontsize=FS_SMALL, va="bottom")
    fig.text(31 / W_, 83 / H_, "b", fontsize=FS_PANEL, fontweight="bold", va="center")

    # (c) outcome table: symbols in black, never colour alone
    c = axes(1, 4.5, 142, 27.5)
    c.axis("off")
    c.set(xlim=(0, 142), ylim=(0, 27.5))
    cols = ["Pointer\nonly", "Extrema,\nall samples", "Extrema,\nsome sample",
            "Declared domain,\nsome value", "Stated bound\n1000 ± 50"]
    keys = ["pointer", "all", "some", "declared", "bound"]
    xs = [42, 63, 84, 106, 128]
    for x, s_ in zip(xs, cols):
        c.text(x, 24.0, s_, ha="center", va="center", fontsize=FS, linespacing=1.0)
    c.plot([5, 141], [20.6, 20.6], color=INK, lw=.5)
    for i, (q, (lo, hi)) in enumerate(BANDS.items()):
        yy = 17.6 - 4.4 * i
        c.text(7, yy, f"{q}   [{lo:g}, {hi:g}]", va="center", fontsize=FS)
        for x, k in zip(xs, keys):
            c.text(x, yy, table[q][k].symbol, ha="center", va="center", fontsize=8,
                   fontfamily="DejaVu Sans")
    fig.text(1 / W_, 30.0 / H_, "c", fontsize=FS_PANEL, fontweight="bold", va="center")
    fig.text(8 / W_, 1.8 / H_, "✓ match    ? indeterminate    ✕ non-match", ha="left",
             fontsize=FS_SMALL, family="DejaVu Sans")
    json_out = {q: {k: v.outcome for k, v in row.items()} for q, row in table.items()}
    (ROOT / "outputs/step07/figure4_outcomes.json").write_text(json.dumps(json_out, indent=1))
    return save(fig, "figure4_three_valued_query")


# ======================================================================
# Figure 5: simulation-to-surrogate lineage on the Burgers equation
# ======================================================================
def figure5():
    data = json.loads((ROOT / "outputs/surrogate/figure5_data.json").read_text())
    ex, bins, env = data["example"], data["bins"], data["envelope"]
    H_ = 109.0
    fig = plt.figure(figsize=(WIDTH * MM, H_ * MM))

    def axes(x, y, w, h):
        return fig.add_axes((x / WIDTH, y / H_, w / WIDTH, h / H_))

    blue = ORIGIN["simulation"]
    # (a) one test sample inside the v2 envelope and outside the v1 envelope
    a = axes(12, 74, 52, 29)
    x = np.array(ex["x"])
    a.plot(x, ex["truth"], color=blue, lw=1.1, label="simulation")
    a.plot(x, ex["v2"], color=INK, lw=.7, ls=(0, (3, 1.5)),
           label=f"v2, error {100 * ex['error']['v2']:.1f}%")
    a.plot(x, ex["v1"], color=GREY, lw=.7, ls=(0, (1, 1)),
           label=f"v1, error {100 * ex['error']['v1']:.1f}%")
    a.set(xlim=(0, 2 * np.pi), xticks=[0, np.pi, 2 * np.pi], xticklabels=["0", "π", "2π"])
    a.set_xlabel("$x$", labelpad=1)
    a.set_ylabel("$u(x, 1)$", labelpad=1)
    a.legend(loc="lower left", fontsize=FS_SMALL, frameon=False, handlelength=2.2,
             borderaxespad=.2, labelspacing=.25)
    a.text(.98, .97, f"Re = {ex['re']:.1f}", transform=a.transAxes, ha="right", va="top", fontsize=FS_SMALL)
    fig.text(1 / WIDTH, 106 / H_, "a", fontsize=FS_PANEL, fontweight="bold", va="center")

    # (b) median error per Re bin, training envelopes and the CQ7 band
    b = axes(83, 74, 58, 22.5)
    centres = [(r["lo"] + r["hi"]) / 2 for r in bins]
    b.axvspan(30, 45, color=SHADE, lw=0, zorder=0)
    b.plot(centres, [r["v1"] for r in bins], color=GREY, lw=.7, marker="o", ms=2.4, mfc="white",
           mew=.6, label="surrogate v1")
    b.plot(centres, [r["v2"] for r in bins], color=INK, lw=.7, marker="s", ms=2.2, label="surrogate v2")
    b.set_yscale("log")
    b.set(xlim=(10, 75), ylim=(2e-3, 1.0))
    b.set_xlabel("Reynolds number Re", labelpad=1)
    b.set_ylabel("median relative $L_2$ error", labelpad=1)
    tr = mpl.transforms.blended_transform_factory(b.transData, b.transAxes)
    for k, (tag, yy) in enumerate((("v1", 1.25), ("v2", 1.09))):
        lo, hi = env[tag]
        b.plot([lo, hi], [yy, yy], transform=tr, color=GREY if tag == "v1" else INK, lw=2.0,
               solid_capstyle="butt", clip_on=False)
        b.text(hi + .8, yy, f"{tag} training envelope", transform=tr, va="center", fontsize=FS_SMALL)
    b.text(37.5, .05, "CQ7 band", transform=tr, ha="center", va="bottom", fontsize=FS_SMALL)
    b.legend(loc="lower right", fontsize=FS_SMALL, frameon=False, handlelength=2.2, borderaxespad=.2,
             labelspacing=.25)
    fig.text(70 / WIDTH, 106 / H_, "b", fontsize=FS_PANEL, fontweight="bold", va="center")

    # (c) CQ7-band statistics stored in the validation records, and the
    #     CQ7/CQ8 outcomes returned by the evaluator (open world)
    reg, req = data["regime"], data["requirement"]
    res = json.loads((ROOT / "outputs/step06/query_results.json").read_text())["results"]
    outcome = {(q["query"], o["id"].rsplit(":", 1)[-1]): o["outcome"]
               for q in res if q["world"] == "open" and q["query"] in ("CQ7", "CQ8")
               for o in q["outcomes"] if ":burgers:model:" in o["id"]}
    SYM = {"match": "✓", "non-match": "✕", "indeterminate": "?"}
    d = fig.add_axes((0, 50.0 / H_, 1, 14.5 / H_))
    d.set_xlim(0, WIDTH); d.set_ylim(0, 14.5); d.axis("off")
    lo, hi = reg["v2"]["band"]
    n = reg["v2"]["n"]
    pc = lambda v: f"{100 * v:.1f}"
    T(d, 1, 13.2, "c", FS_PANEL, "bold")
    T(d, 5.5, 13.2, f"Test samples with {lo:.0f} ≤ Re ≤ {hi:.0f} (n = {n}); relative $L_2$ error in %",
      FS_SMALL, color=GREY)
    heads = [(36, "median [95 % CI]"), (58, "p90"), (71, "max"),
             (95, f"fraction ≤ {100 * req['threshold']:.0f} % [95 % CI]"), (122, "CQ7"), (136, "CQ8")]
    for x, h_ in heads:
        T(d, x, 10.0, h_, FS_SMALL, ha="center")
    L(d, 5.5, 8.6, 143, 8.6, lw=.4)
    for k, tag in enumerate(("v1", "v2")):
        r_ = reg[tag]
        yy = 7.0 - 3.0 * k
        T(d, 5.5, yy, f"surrogate {tag}", FS_SMALL)
        mi, fi = r_["medianInterval95"], r_["fractionInterval95"]
        for x, v in ((36, f"{pc(r_['median'])} [{pc(mi[0])}, {pc(mi[1])}]"), (58, pc(r_["p90"])),
                     (71, pc(r_["max"])), (95, f"{pc(r_['fractionWithin'])} [{pc(fi[0])}, {pc(fi[1])}]")):
            T(d, x, yy, v, FS_SMALL, ha="center")
        for x, q in ((122, "CQ7"), (136, "CQ8")):
            T(d, x, yy, SYM[outcome[(q, tag)]], FS, ha="center", family="DejaVu Sans")
    T(d, 5.5, 1.0, f"CQ7: training envelope covers the band.   CQ8: CQ7 and at least "
      f"{100 * req['fraction']:.0f} % of band samples within {100 * req['threshold']:.0f} % "
      "(illustrative requirement).", FS_SMALL, color=GREY)
    json_c = {f"{q}/{m}": v for (q, m), v in outcome.items()}
    (ROOT / "outputs/surrogate/figure5_query_outcomes.json").write_text(json.dumps(json_c, indent=1))

    # (d) the lineage records (campaign run and environment edges not drawn)
    c = fig.add_axes((0, 0, 1, 48 / H_))
    c.set_xlim(0, WIDTH); c.set_ylim(0, 48); c.set_aspect("equal"); c.axis("off")
    w, h = 13.0, 8.0
    col = [0.5, 26.6, 52.7, 78.8, 104.9, 131.0]
    row = {0: 38.5, 1: 26.0, 2: 13.5, 3: 1.0}
    mid12 = (row[1] + row[2] + h) / 2 - h / 2
    nodes = {"out": (col[0], mid12, "Solver\noutput", True, False),
             "A": (col[1], row[1], "Split A", True, False), "B": (col[1], row[2], "Split B", True, False),
             "t1": (col[2], row[1], "Training\nrun v1", False, True),
             "t2": (col[2], row[2], "Training\nrun v2", False, True),
             "m1": (col[3], row[1], "Surrogate\nv1", True, False),
             "m2": (col[3], row[2], "Surrogate\nv2", True, False),
             "v1": (col[4], row[1], "Validation\nrun v1", False, True),
             "v2": (col[4], row[2], "Validation\nrun v2", False, True),
             "r1": (col[4], row[0], "Validation\nrecord v1", True, False),
             "r2": (col[4], row[3], "Validation\nrecord v2", True, False),
             "test": (col[5], mid12, "Test\nsplit", True, False)}
    for key, (x0, y0, label, asset, activity) in nodes.items():
        if activity:
            box(c, x0, y0, w, h, fc=PALE, lw=.6)
        else:
            box(c, x0, y0, w, h, lw=.6, round_=1.0)
            stripe(c, x0 + .45, y0 + .7, .9, h - 1.4, "simulation")
        T(c, x0 + w / 2 + (.45 if asset else 0), y0 + h / 2, label, FS_SMALL, ha="center", linespacing=1.0)

    def lab(x0, y0, text, ha="center"):
        T(c, x0, y0, text, FS_SMALL, ha=ha, linespacing=1.0, bbox=dict(fc="white", ec="none", pad=.3), zorder=6)

    cy = lambda k: nodes[k][1] + h / 2
    right = lambda k: nodes[k][0] + w
    # derived-from: splits -> solver output
    arrow(c, [(col[1], cy("A")), (right("out"), cy("out") + 2)])
    arrow(c, [(col[1], cy("B")), (right("out"), cy("out") - 2)])
    lab((right("out") + col[1]) / 2, cy("out"), "derived-\nfrom")
    # training-data: runs -> splits
    arrow(c, [(col[2], cy("t1")), (right("A"), cy("A"))]); lab((right("A") + col[2]) / 2, cy("A"), "training-\ndata")
    arrow(c, [(col[2], cy("t2")), (right("B"), cy("B"))]); lab((right("B") + col[2]) / 2, cy("B"), "training-\ndata")
    arrow(c, [(col[2], cy("t2") + 3), (right("A"), cy("A") - 3)])
    # generated-by: models -> training runs
    arrow(c, [(col[3], cy("m1")), (right("t1"), cy("t1"))]); lab((right("t1") + col[3]) / 2, cy("t1"), "generated-\nby")
    arrow(c, [(col[3], cy("m2")), (right("t2"), cy("t2"))]); lab((right("t2") + col[3]) / 2, cy("t2"), "generated-\nby")
    # revision-of: v2 -> v1
    xm = col[3] + w / 2
    arrow(c, [(xm, row[2] + h), (xm, row[1])]); lab(xm + 1.2, (row[2] + h + row[1]) / 2, "revision-of", ha="left")
    # validation-target: validation runs -> models
    arrow(c, [(col[4], cy("v1")), (right("m1"), cy("m1"))]); lab((right("m1") + col[4]) / 2, cy("m1"), "validation-\ntarget")
    arrow(c, [(col[4], cy("v2")), (right("m2"), cy("m2"))]); lab((right("m2") + col[4]) / 2, cy("m2"), "validation-\ntarget")
    # input: validation runs -> test split
    arrow(c, [(right("v1"), cy("v1")), (col[5], cy("test") + 2)])
    arrow(c, [(right("v2"), cy("v2")), (col[5], cy("test") - 2)])
    lab((right("v1") + col[5]) / 2, cy("test"), "input")
    # generated-by: validation records -> validation runs
    xv = col[4] + w / 2
    arrow(c, [(xv, row[0]), (xv, row[1] + h)]); lab(xv + 1.2, (row[0] + row[1] + h) / 2, "generated-by", ha="left")
    arrow(c, [(xv, row[3] + h), (xv, row[2])]); lab(xv + 1.2, (row[3] + h + row[2]) / 2, "generated-by", ha="left")
    # key
    box(c, 1, 2.0, 3.2, 2.6, fc=PALE, lw=.5); T(c, 5.2, 3.3, "activity", FS_SMALL)
    box(c, 17, 2.0, 3.2, 2.6, lw=.5, round_=.6); T(c, 21.2, 3.3, "asset", FS_SMALL)
    stripe(c, 29.5, 2.0, .9, 2.6, "simulation"); T(c, 31.4, 3.3, "simulation origin", FS_SMALL)
    T(c, 1, 46.5, "d", FS_PANEL, "bold")
    return save(fig, "figure5_surrogate_lineage")


# ----------------------------------------------------------------------
def check_font_sizes(paths, minimum=FS_SMALL - 0.05, script_minimum=4.0):
    """Fail if any label prints below `minimum` pt once placed at 100 %.

    Mathematical sub- and superscripts (spans smaller than 80 % of the largest
    span on their line) follow the usual typesetting ratio and are checked
    against `script_minimum` instead.
    """
    import fitz  # PyMuPDF
    report = {}
    for p in paths:
        page = fitz.open(p)[0]
        width_mm = page.rect.width / 72 * 25.4
        assert abs(width_mm - WIDTH) < 0.2, f"{p.name} is not {WIDTH} mm wide"
        text, script = [], []
        for b in page.get_text("dict")["blocks"]:
            for line in b.get("lines", []):
                spans = [s for s in line["spans"] if s["text"].strip()]
                if not spans:
                    continue
                base = max(s["size"] for s in spans)
                for s in spans:
                    (script if s["size"] < .8 * base else text).append(s["size"])
        report[p.name] = {"width_mm": round(width_mm, 1),
                          "height_mm": round(page.rect.height / 72 * 25.4, 1),
                          "min_text_pt": round(min(text), 2),
                          "min_script_pt": round(min(script), 2) if script else None}
        assert min(text) >= minimum, f"{p.name}: text at {min(text):.2f} pt"
        assert not script or min(script) >= script_minimum, f"{p.name}: script at {min(script):.2f} pt"
    (ROOT / "outputs/step11/figure_font_check.json").write_text(json.dumps(report, indent=1))
    return report


if __name__ == "__main__":
    out = [figure1(), figure2(), figure3(), figure4(), figure5()]
    for name, r in check_font_sizes(out).items():
        print(f"{name}: {r['width_mm']} x {r['height_mm']} mm, smallest text "
              f"{r['min_text_pt']} pt, smallest script {r['min_script_pt']} pt")
