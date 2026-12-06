#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_figures.py —— 用仓库内 figure_data.json 重画作品集的 5 张图。

依赖：matplotlib（pip install matplotlib）
用法：python src/make_figures.py     # 输出到 figure/*.png

说明：figure_data.json 只含各汇总页的数字（漏斗、资源位、时段、相关性），
      不含原始明细与用户信息；因此无需 Excel 文件即可复现全部图表。
"""

from __future__ import annotations

import json
import os

import matplotlib
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(HERE, "figure_data.json")
OUTDIR = os.path.join(ROOT, "figure")

# ---------- 中文字体 ----------
for name in ("Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "PingFang SC"):
    if any(name.lower() in f.name.lower() for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.sans-serif"] = [name]
        break
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 150

C_MAIN = "#2F5597"
C_WARN = "#C00000"
C_GREY = "#8C8C8C"


def _save(fig, name):
    os.makedirs(OUTDIR, exist_ok=True)
    path = os.path.join(OUTDIR, name)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved:", path)


def fig_funnel(d):
    funnel = d["funnel"]
    stages = [x["stage"] for x in funnel]
    users = [x["users"] for x in funnel]
    xmax = max(users)
    ypos = list(range(len(stages)))[::-1]          # 曝光在最上

    fig, ax = plt.subplots(figsize=(7.8, 3.8))
    ax.barh(ypos, users, color=C_MAIN, height=0.55)
    ax.set_yticks(ypos)
    ax.set_yticklabels(stages)
    ax.set_xlabel("用户数（去重）")
    ax.set_title("活动整体漏斗：22572 → 1907 → 489 → 396", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlim(0, xmax * 1.58)

    for y, v in zip(ypos, users):
        ax.text(v + xmax * 0.012, y, f"{v:,}", va="center", fontsize=10)

    # 相邻环节转化率：放在右侧独立一列，避免与柱标签重叠
    for i in range(1, len(users)):
        r = users[i] / users[i - 1]
        ax.text(xmax * 1.14, (ypos[i - 1] + ypos[i]) / 2,
                f"{stages[i-1]}→{stages[i]}  {r:.0%}",
                va="center", fontsize=9.5, color=C_GREY)
    ax.spines["right"].set_visible(False)
    _save(fig, "01-funnel.png")


def fig_resource(d):
    rows = d["resource"]
    labels = [r["location"].split("/")[0].replace("首页-", "").replace("发现-", "") for r in rows]
    ctrs = [r["ctr"] * 100 for r in rows]
    exposes = [r["expose"] for r in rows]

    fig, ax = plt.subplots(figsize=(7.8, 4.0))
    colors = [C_WARN if c >= 50 else C_MAIN for c in ctrs]
    bars = ax.bar(range(len(labels)), ctrs, color=colors, width=0.55)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels([f"{l}\n曝光 {e:,}" for l, e in zip(labels, exposes)], fontsize=9)
    ax.set_ylabel("点击率（%）")
    ax.set_title("各资源位点击率：曝光高的位置效率低，弹窗 91% 最高", fontsize=12, fontweight="bold", pad=12)
    for b, c in zip(bars, ctrs):
        ax.text(b.get_x() + b.get_width() / 2, c + 2, f"{c:.0f}%", ha="center", fontsize=10.5)
    ax.set_ylim(0, max(ctrs) * 1.22)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    _save(fig, "02-resource-ctr.png")


def fig_hourly(d):
    rows = sorted(d["hourly"], key=lambda x: x["hour"])
    hours = [r["hour"] for r in rows]
    ctr = [r["ctr"] * 100 for r in rows]
    expose = [r["expose"] for r in rows]

    fig, ax1 = plt.subplots(figsize=(8.2, 3.8))
    ax1.bar(hours, expose, color="#D6E0F0", label="曝光人数")
    ax1.set_xlabel("小时")
    ax1.set_ylabel("曝光人数", color=C_GREY)
    ax1.set_xticks(range(0, 24, 2))
    ax2 = ax1.twinx()
    ax2.plot(hours, ctr, color=C_MAIN, marker="o", linewidth=2, label="点击率")
    ax2.set_ylabel("点击率（%）", color=C_MAIN)
    ax2.set_title("各时段曝光量与点击率：曝光高峰与点击效率高峰并不重合", fontsize=12, fontweight="bold")
    for h in (7, 9, 20, 22):
        ax1.axvline(h, color=C_GREY, linestyle=":", linewidth=0.8)
    _save(fig, "03-hourly-ctr.png")


def fig_join_hour(d):
    rows = sorted(d["join_by_hour"], key=lambda x: x["hour"])
    hours = [r["hour"] for r in rows]
    joins = [r["join"] for r in rows]

    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    ax.plot(hours, joins, color=C_WARN, marker="o", linewidth=2)
    ax.fill_between(hours, joins, color=C_WARN, alpha=0.12)
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlabel("小时")
    ax.set_ylabel("参与人数")
    ax.set_ylim(0, max(joins) * 1.30)
    ax.set_title("参与人群时段分布：早 7 点与晚 21 点双峰", fontsize=12, fontweight="bold", pad=12)
    top = sorted(rows, key=lambda x: x["join"], reverse=True)[:2]
    for i, t in enumerate(top):
        ax.annotate(f'{t["hour"]}:00  {t["join"]} 人', (t["hour"], t["join"]),
                    textcoords="offset points", xytext=(14 if i else -8, 14 if i else 14),
                    ha="left" if i else "right", fontsize=9, color=C_WARN)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    _save(fig, "04-join-by-hour.png")


def fig_corr(d):
    rows = d["correlation"]
    x = [r["expose"] for r in rows]
    y = [r["join"] for r in rows]

    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    k = sxy / sxx
    b0 = my - k * mx
    r = sxy / ((sxx * syy) ** 0.5)

    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.scatter(x, y, s=42, color=C_MAIN, alpha=0.75, label="每小时一个点")
    xs = [min(x), max(x)]
    ax.plot(xs, [k * v + b0 for v in xs], color=C_WARN, linewidth=2,
            label=f"y = {k:.2f}x {b0:+.2f}   r = {r:.2f}")
    ax.set_xlabel("小时曝光用户数")
    ax.set_ylabel("小时参与用户数")
    ax.set_title("曝光与参与的相关性（r ≈ 0.82）", fontsize=12, fontweight="bold")
    ax.legend(frameon=False, fontsize=9)
    _save(fig, "05-exposure-join-corr.png")


def main() -> None:
    with open(DATA, encoding="utf-8") as f:
        d = json.load(f)
    fig_funnel(d)
    fig_resource(d)
    fig_hourly(d)
    fig_join_hour(d)
    fig_corr(d)


if __name__ == "__main__":
    main()

