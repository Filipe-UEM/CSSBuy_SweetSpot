"""Gráficos da aplicação (Matplotlib embutido no Qt)."""
from typing import List, Optional, Tuple

import matplotlib.cm as cm

from core.analyzer import (
    SingleResult, cost_curve, dominance_bands, sweet_spot, sweet_spot_curve,
)
from core.models import ShippingMethod

FONT_TITLE = 9
FONT_LABEL = 7.5
FONT_TICK = 6.5
FONT_LEGEND = 5.5
FONT_NOTE = 6


def _colors(methods: List[ShippingMethod]):
    palette = cm.tab10.colors
    return {m.name: palette[i % len(palette)] for i, m in enumerate(methods)}


def _finish(ax, legend=False, legend_loc="best"):
    ax.tick_params(labelsize=FONT_TICK, length=2)
    ax.grid(True, alpha=0.25)
    if legend:
        ax.legend(fontsize=FONT_LEGEND, loc=legend_loc,
                  framealpha=0.85, handlelength=1.2, borderpad=0.3)


def plot_total_cost(ax, methods, w_min, w_max, current_weight=None):
    cores = _colors(methods)
    for m in methods:
        pts = cost_curve(m, w_min, w_max)
        xs = [w for w, c in pts if c is not None]
        ys = [c for _, c in pts if c is not None]
        if not xs:
            continue
        ax.plot(xs, ys, color=cores[m.name], linewidth=1.3, label=m.name)
        sw, _ = sweet_spot(m)
        if sw is not None:
            c = m.package_cost(sw)
            ax.scatter([sw], [c], s=55, marker="*",
                       color=cores[m.name], edgecolors="black",
                       linewidths=0.5, zorder=5)
    if current_weight:
        ax.axvline(current_weight, color="#888", linestyle=":", linewidth=0.9)
    ax.set_title("Custo × peso (★ = sweet spot de R$/kg)",
                 fontsize=FONT_TITLE, pad=4)
    ax.set_xlabel("Peso (kg)", fontsize=FONT_LABEL, labelpad=2)
    ax.set_ylabel("Custo", fontsize=FONT_LABEL, labelpad=2)
    _finish(ax, legend=True, legend_loc="upper left")


def plot_effective_cost(ax, methods, w_min, w_max, current_weight=None):
    """Custo × time_factor. É AQUI que o vencedor aparece."""
    cores = _colors(methods)
    for m in methods:
        pts = cost_curve(m, w_min, w_max)
        xs, ys = [], []
        for w, c in pts:
            if c is not None:
                xs.append(w)
                ys.append(c * m.time_factor)
        if not xs:
            continue
        ax.plot(xs, ys, color=cores[m.name], linewidth=1.3, label=m.name)
    if current_weight:
        ax.axvline(current_weight, color="#888", linestyle=":", linewidth=0.9)
    ax.set_title("Custo efetivo × peso (custo × fator de tempo)",
                 fontsize=FONT_TITLE, pad=4)
    ax.set_xlabel("Peso (kg)", fontsize=FONT_LABEL, labelpad=2)
    ax.set_ylabel("Custo efetivo", fontsize=FONT_LABEL, labelpad=2)
    _finish(ax, legend=True, legend_loc="upper left")


def plot_dominance(ax, bands, methods, w_min, w_max, current_weight=None):
    cores = _colors(methods)
    ax.set_title("Método vencedor por faixa de peso (custo efetivo/kg)",
                 fontsize=FONT_TITLE, pad=4)
    ax.set_xlabel("Peso (kg)", fontsize=FONT_LABEL, labelpad=2)
    ax.set_yticks([])
    ax.set_xlim(w_min, w_max)
    ax.set_ylim(0, 1)
    shown = set()
    for lo, hi, winner in bands:
        if winner is None:
            continue
        ax.axvspan(lo, hi, color=cores.get(winner, "#cccccc"), alpha=0.6)
        shown.add(winner)
    if current_weight:
        ax.axvline(current_weight, color="#111", linewidth=1.2)
    ax.tick_params(labelsize=FONT_TICK, length=2)
    ax.grid(True, alpha=0.15)
    if shown:
        handles = [cm.patches.Patch(facecolor=cores[w], alpha=0.6, label=w)
                   for w in sorted(shown)]
        ax.legend(handles=handles, fontsize=FONT_LEGEND, loc="upper center",
                  bbox_to_anchor=(0.5, -0.18), ncol=3, framealpha=0.0,
                  handlelength=1.0, borderpad=0.2)


def plot_bars_effective(ax, results, currency="USD"):
    viables = [r for r in results
               if r.viable and r.effective_cost_per_kg is not None]
    inviaveis = [r for r in results if not r.viable]
    viables.sort(key=lambda r: r.effective_cost_per_kg)

    labels = [r.method.name for r in viables] + [r.method.name for r in inviaveis]
    values = [r.effective_cost_per_kg for r in viables] + [0.0] * len(inviaveis)
    colors = ["#2ecc71"] * len(viables) + ["#7f8c8d"] * len(inviaveis)

    y = list(range(len(labels)))
    ax.barh(y, values, color=colors, height=0.7)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=FONT_NOTE)
    ax.invert_yaxis()
    for i, r in enumerate(viables):
        ax.text(r.effective_cost_per_kg, i,
                f"  {currency} {r.effective_cost_per_kg:.2f}/kg"
                f"  (×{r.time_factor:g})",
                va="center", fontsize=FONT_NOTE)
    for j, r in enumerate(inviaveis, start=len(viables)):
        ax.text(0.01, j, "  inviável — " + r.reason,
                va="center", fontsize=FONT_NOTE, color="#e74c3c")
    ax.set_xlabel("Custo efetivo/kg", fontsize=FONT_LABEL, labelpad=2)
    ax.set_title("Ranking no peso informado", fontsize=FONT_TITLE, pad=4)
    ax.tick_params(labelsize=FONT_TICK, length=2)
    ax.grid(True, axis="x", alpha=0.25)


def plot_dashboard(fig, methods, results, w_min, w_max, current_weight,
                   currency="USD"):
    fig.clear()
    bands = dominance_bands(methods, w_min, w_max, dims=None,
                            by="effective_cost_per_kg")
    axes = fig.subplots(2, 2)
    plot_total_cost(axes[0, 0], methods, w_min, w_max, current_weight)
    plot_effective_cost(axes[0, 1], methods, w_min, w_max, current_weight)
    plot_dominance(axes[1, 0], bands, methods, w_min, w_max, current_weight)
    plot_bars_effective(axes[1, 1], results, currency)