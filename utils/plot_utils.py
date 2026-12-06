import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

from utils.theme import COLORS

CHART_COLORS = [
    "#274c77", "#5d7fa3", "#8aa6c1", "#c15c5c", "#7aa6c2",
    "#9db7cf", "#d19a3d", "#4f6f94", "#b8c9db", "#6989b1"
]


def _style_ax(ax):
    C = COLORS
    ax.set_facecolor(C["card"])
    ax.tick_params(colors=C["fg"], labelsize=8)
    ax.xaxis.label.set_color(C["fg"])
    ax.yaxis.label.set_color(C["fg"])
    ax.title.set_color(C["fg"])
    ax.title.set_fontweight("bold")
    ax.grid(True, color=C["border"], linewidth=0.6, alpha=0.8)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(C["border"])


def new_figure(**kwargs):
    C = COLORS
    fig = plt.Figure(facecolor=C["card"], **kwargs)
    fig.patch.set_facecolor(C["card"])
    return fig
