"""
fcaprofile.style
================

One figure style for every plot in the paper, sized for print.

Rules encoded here (figure guidelines)
----------------------------------------------------------
* Design at final size: 183 mm (double column) or 89 mm (single column).
* Helvetica/Arial, body 6.5 pt, nothing below 5 pt, panel labels 8 pt bold.
* Lines 0.5 pt (structure) and 0.75 pt (data); no chart junk.
* Hue encodes ONLY data origin.  The palette below was checked with a
  colour-vision-deficiency validator (all checks pass; the
  field-monitoring/hybrid pair sits in the 6-8 Delta-E band, so those two
  must always carry a text label as well -- they always do in our figures).
* Status and query outcomes use black shapes/symbols, never colour.
* Fonts stay editable in the PDF (fonttype 42), never outlined.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

MM = 1.0 / 25.4                  # inches per millimetre
WIDTH_DOUBLE_MM = 183.0
WIDTH_SINGLE_MM = 89.0
MAX_HEIGHT_MM = 170.0

# Okabe-Ito subset, validated for colour-vision deficiency (see docstring)
ORIGIN_COLOR = {
    "simulation": "#0072B2",        # blue
    "experiment": "#E69F00",        # orange
    "field-monitoring": "#CC79A7",  # reddish purple
    "hybrid": "#009E73",            # bluish green
    "synthetic": "#FFFFFF",         # white fill + black hatch (texture, not hue)
}
INK = "#1A1A1A"         # text and lines: near-black
# Symbols (check mark, cross, filled/half/open circles) come from DejaVu Sans,
# which ships with matplotlib; Helvetica/Arial lack several of these glyphs.
SYMBOL_FONT = "DejaVu Sans"
INK_SECONDARY = "#555555"
GRID = "#D9D9D9"
SHADE = "#EDEDED"       # neutral fill for query bands etc.

RC_PARAMS = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Liberation Sans",
    "mathtext.it": "Liberation Sans:italic",
    "mathtext.bf": "Liberation Sans:bold",
    "mathtext.cal": "Liberation Sans:italic",
    "font.size": 6.5,
    "axes.labelsize": 7,
    "axes.titlesize": 7,
    "xtick.labelsize": 6,
    "ytick.labelsize": 6,
    "legend.fontsize": 6,
    "axes.linewidth": 0.5,
    "lines.linewidth": 0.75,
    "xtick.major.width": 0.5,
    "ytick.major.width": 0.5,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "axes.edgecolor": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "text.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": False,
    "pdf.fonttype": 42,          # editable TrueType text in PDF
    "ps.fonttype": 42,
    "svg.fonttype": "none",
    "savefig.dpi": 600,
    "savefig.bbox": None,
    "savefig.pad_inches": 0.02,
}


def use_style():
    """Apply the style; returns the pyplot module for convenience."""
    import matplotlib
    from matplotlib import font_manager
    from pathlib import Path
    for font in (Path(__file__).resolve().parents[1]/"fonts_bundle").rglob("*.ttf"):
        font_manager.fontManager.addfont(str(font))
    matplotlib.use("Agg")            # file output only, no screen needed
    import matplotlib.pyplot as plt
    plt.rcParams.update(RC_PARAMS)
    return plt


def figure_mm(width_mm=WIDTH_DOUBLE_MM, height_mm=80.0):
    """A figure of the exact printed size (no rescaling later)."""
    plt = use_style()
    if height_mm > MAX_HEIGHT_MM:
        raise ValueError(f"height {height_mm} mm exceeds {MAX_HEIGHT_MM} mm")
    return plt.figure(figsize=(width_mm * MM, height_mm * MM))


def panel_label(ax, letter, dx_mm=-6.0, dy_mm=2.0):
    """Bold 8 pt panel label (a, b, c ...) at the top-left of an axes."""
    import matplotlib.transforms as mtransforms
    fig = ax.figure
    offset = mtransforms.ScaledTranslation(dx_mm * MM, dy_mm * MM, fig.dpi_scale_trans)
    ax.text(0.0, 1.0, letter, transform=ax.transAxes + offset, fontsize=8,
            fontweight="bold", va="bottom", ha="left")


def watermark_demo(fig, text="SYNTHETIC DEMO DATA — NOT FOR THE MANUSCRIPT"):
    """Stamp figures made from synthetic test data so they cannot be mistaken."""
    fig.text(0.5, 0.5, text, ha="center", va="center", fontsize=14, color="#C00000",
             alpha=0.25, rotation=20, fontweight="bold")


def save(fig, stem, formats=("pdf", "png")):
    """Save vector PDF (for the journal) and PNG (for quick viewing)."""
    from pathlib import Path
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    paths = []
    for ext in formats:
        path = stem.with_suffix(f".{ext}")
        # No creation date in PDFs, so reruns are byte-reproducible.
        fig.savefig(path, metadata={"CreationDate": None, "ModDate": None} if ext == "pdf" else None)
        paths.append(path)
    return paths
