#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ab_test.py —— 两比例 A/B 实验的样本量计算与显著性检验

对应《docs/02-AB Test实验方案.md》§4（样本量与 MDE）、§5（周期）、§7–§9（指标计算与显著性检验）。

设计原则
--------
1. 只依赖 Python 标准库（math / statistics / dataclasses），拿到就能跑，方便面试演示；
2. 每个函数只做一件事，参数名与文档口径一致（p1 = baseline，mde = 最小可检测提升）；
3. `python src/ab_test.py` 会复算文档中的关键统计量，并与文档数值逐项对照，便于核对结论。

作者：陶泽荣   仅用于作品集演示；文档中的实验结果为演示数据。
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from statistics import NormalDist
from typing import Dict

_ND = NormalDist()  # 标准正态分布


# ----------------------------------------------------------------------------
# 基础工具
# ----------------------------------------------------------------------------
def z_ppf(p: float) -> float:
    """标准正态分布的分位点，例如 z_ppf(0.975) ≈ 1.96。"""
    if not 0 < p < 1:
        raise ValueError("p 必须在 (0, 1) 之间")
    return _ND.inv_cdf(p)


def z_cdf(x: float) -> float:
    """标准正态分布的累积概率。"""
    return _ND.cdf(x)


# ----------------------------------------------------------------------------
# 样本量
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class SampleSize:
    p1: float          # 对照组（baseline）转化率
    p2: float          # 实验组预期转化率
    alpha: float       # 显著性水平（双侧）
    power: float       # 检验功效 = 1 - beta
    n_per_group: int   # 每组所需最小样本量（向上取整）
    n_total: int       # 两组合计

    @property
    def absolute_lift(self) -> float:
        return self.p2 - self.p1

    @property
    def relative_lift(self) -> float:
        return (self.p2 - self.p1) / self.p1


def sample_size_two_proportions(
    p1: float,
    mde: float,
    alpha: float = 0.05,
    power: float = 0.8,
    relative: bool = False,
) -> SampleSize:
    """
    两组 1:1 分流的比例型指标样本量（双侧检验）。

    公式：
        n = [ z(1-α/2)·√(2·p̄·(1-p̄)) + z(1-β)·√(p1(1-p1) + p2(1-p2)) ]² / (p2-p1)²

    参数
    ----
    p1       : 对照组转化率（baseline）
    mde      : 最小可检测提升；relative=False 时按绝对百分点（如 0.03 = 3 个百分点），
               relative=True 时按相对提升（如 0.1 = 提升 10%）
    """
    if not 0 < p1 < 1:
        raise ValueError("p1 必须在 (0, 1) 之间")
    p2 = p1 * (1 + mde) if relative else p1 + mde
    if not 0 < p2 < 1:
        raise ValueError("p2 越界，请检查 mde 的取值")

    p_bar = (p1 + p2) / 2
    z_alpha = z_ppf(1 - alpha / 2)
    z_beta = z_ppf(power)

    numerator = (
        z_alpha * math.sqrt(2 * p_bar * (1 - p_bar))
        + z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    ) ** 2
    n = numerator / ((p2 - p1) ** 2)
    n_per_group = math.ceil(n)
    return SampleSize(p1, p2, alpha, power, n_per_group, n_per_group * 2)


# ----------------------------------------------------------------------------
# 显著性检验
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class ZTestResult:
    rate_a: float
    rate_b: float
    diff: float          # B - A（绝对差）
    relative_diff: float # (B - A) / A
    z: float
    p_value: float       # 双侧
    ci_low: float        # 差值 95% 置信区间下界
    ci_high: float
    alpha: float

    @property
    def significant(self) -> bool:
        """P < alpha 且 95% 置信区间不含 0。"""
        return self.p_value < self.alpha and not (self.ci_low <= 0 <= self.ci_high)

    def as_dict(self) -> Dict[str, float]:
        return {
            "rate_a": self.rate_a,
            "rate_b": self.rate_b,
            "diff": self.diff,
            "z": self.z,
            "p_value": self.p_value,
            "ci_low": self.ci_low,
            "ci_high": self.ci_high,
        }


def two_proportion_z_test(
    x_a: int, n_a: int, x_b: int, n_b: int, alpha: float = 0.05
) -> ZTestResult:
    """
    两样本比例差异的 Z 检验（双侧）。

    - Z 统计量使用合并比例（pooled）估计标准误，用于算 P 值；
    - 置信区间使用非合并（unpooled）标准误，这是区间估计的常规做法。
    两者用途不同，不要混用。
    """
    if min(n_a, n_b) <= 0:
        raise ValueError("样本量必须为正")
    if not (0 <= x_a <= n_a and 0 <= x_b <= n_b):
        raise ValueError("事件数不能超过样本量")

    p_a, p_b = x_a / n_a, x_b / n_b
    diff = p_b - p_a

    p_pool = (x_a + x_b) / (n_a + n_b)
    se_pool = math.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    z = diff / se_pool if se_pool > 0 else 0.0
    p_value = 2 * (1 - z_cdf(abs(z)))

    se_unpooled = math.sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
    z_alpha = z_ppf(1 - alpha / 2)
    ci_low = diff - z_alpha * se_unpooled
    ci_high = diff + z_alpha * se_unpooled

    return ZTestResult(
        rate_a=p_a, rate_b=p_b, diff=diff,
        relative_diff=diff / p_a if p_a else float("nan"),
        z=z, p_value=p_value,
        ci_low=ci_low, ci_high=ci_high, alpha=alpha,
    )


# ----------------------------------------------------------------------------
# 周期估算
# ----------------------------------------------------------------------------
def estimate_duration_days(
    n_total: int, daily_traffic: int, sampling_rate: float = 1.0, min_full_weeks: int = 1
) -> Dict[str, float]:
    """
    估算实验所需天数：先按「攒够样本」算天数，再按「完整自然周」向上取整。

    daily_traffic : 活动页日均进入用户数
    sampling_rate : 抽样进入实验的比例（其余留作自然/灰度流量）
    """
    daily_in_exp = daily_traffic * sampling_rate
    if daily_in_exp <= 0:
        raise ValueError("每日进入实验的用户数必须为正")
    raw_days = n_total / daily_in_exp
    days_by_sample = math.ceil(raw_days)
    days_by_week = math.ceil(days_by_sample / 7) * 7 * min_full_weeks
    return {
        "daily_in_exp": daily_in_exp,
        "raw_days": raw_days,
        "days_by_sample": days_by_sample,
        "days_final": max(days_by_sample, days_by_week),
    }


# ----------------------------------------------------------------------------
# 自检：复算文档中的关键数值
# ----------------------------------------------------------------------------
def _fmt_pct(x: float) -> str:
    return f"{x * 100:.2f}%"


def _fmt_pp(x: float) -> str:
    return f"{x * 100:+.2f}pct"


def main() -> None:
    line = "-" * 78

    print("=" * 78)
    print("A/B 实验复算：电商大促活动 `活动页首屏权益包差异化展示`")
    print("=" * 78)

    # ---------- 1. baseline ----------
    expose_like, click_like = 1907, 1907   # 进入活动页 ≈ 广告点击人数
    join_cnt = 489
    p1 = join_cnt / expose_like
    print(f"\n[1] baseline 参与率\n    参与 {join_cnt} / 进入活动页 {expose_like} = {_fmt_pct(p1)}"
          f"   （文档 §4.1：25.64%）")

    # ---------- 2. 样本量 ----------
    mde = 0.03
    ss = sample_size_two_proportions(p1=p1, mde=mde, alpha=0.05, power=0.8)
    print(f"\n[2] 样本量（MDE = {mde * 100:.0f} 个百分点，α=0.05 双侧，power=80%，1:1）")
    print(f"    p1 = {_fmt_pct(ss.p1)} → p2 = {_fmt_pct(ss.p2)}，相对提升 {ss.relative_lift * 100:.1f}%")
    print(f"    每组最小样本量 n = {ss.n_per_group}    （文档 §4.4：3445，"
          f"差异来自中间值四舍五入）")
    print(f"    建议每组 3500，总样本量 7000              （文档 §4.5）")

    # ---------- 3. 周期 ----------
    dur = estimate_duration_days(n_total=7000, daily_traffic=1500, sampling_rate=0.8)
    print(f"\n[3] 实验周期\n    日均进入活动页 1500、抽样 80% → 每日进实验 {dur['daily_in_exp']:.0f} 人"
          f"（每组 {dur['daily_in_exp'] / 2:.0f}）")
    print(f"    7000 / {dur['daily_in_exp']:.0f} = {dur['raw_days']:.2f} 天 → {dur['days_by_sample']} 天；"
          f"覆盖完整自然周 → 最终 {dur['days_final']} 天     （文档 §5.3–5.6）")
    print(f"    7 天可得 {dur['daily_in_exp'] / 2 * 7:.0f} + {dur['daily_in_exp'] / 2 * 7:.0f} = "
          f"{dur['daily_in_exp'] * 7:.0f} 人，满足最小样本      （文档 §5.5）")

    # ---------- 4. 检验 ----------
    print(f"\n[4] 显著性检验（用文档 §6.2 的 7 天明细汇总）")
    print("    " + line)
    print(f"    {'指标':<10}{'对照组 A':>12}{'实验组 B':>12}{'差值':>11}{'P 值':>11}"
          f"{'95% CI':>22}  结论")

    cases = [
        ("参与率", 1077, 4200, 1218, 4200),
        ("达标率", 873, 4200, 1005, 4200),
        ("退款率", 38, 760, 47, 885),
    ]
    for name, xa, na, xb, nb in cases:
        r = two_proportion_z_test(xa, na, xb, nb)
        verdict = "显著" if r.significant else "不显著"
        print(f"    {name:<10}{_fmt_pct(r.rate_a):>12}{_fmt_pct(r.rate_b):>12}"
              f"{_fmt_pp(r.diff):>11}{r.p_value:>11.5f}"
              f"   [{_fmt_pp(r.ci_low)}, {_fmt_pp(r.ci_high)}]  {verdict}")

    print("    " + line)
    print("    文档 §9 给出：参与率 P=0.00056 / 达标率 P=0.00055 / 退款率 P=0.7765，"
          "与上表一致（四舍五入）")

    # ---------- 5. 决策 ----------
    print(f"\n[5] 上线判定（三条同时满足）")
    print("    ① 主指标显著提升且达到 MDE；② 辅助指标不下降；③ 护栏指标无显著恶化")
    print("    注：文档 §6 的实验数据为演示数据，此处仅验证计算流程与判定逻辑。")


if __name__ == "__main__":
    main()
