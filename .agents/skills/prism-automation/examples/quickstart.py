# -*- coding: utf-8 -*-
"""示例：用官方剂量-反应模板跑完整两阶段流程。

    python examples/quickstart.py
    python examples/quickstart.py --out D:\\tmp\\prism_demo
    python examples/quickstart.py --csv my_data.tsv      # 列：X + 各组重复，制表符分隔

输出：stats.csv（拟合参数）、fig.tif（300 dpi）、result.pzf（可继续编辑的工程）。
"""
from __future__ import annotations

import argparse
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SKILL, "scripts"))

from prism_controller import PrismController  # noqa: E402
from pzc_builder import Pzc  # noqa: E402

DEFAULT_TEMPLATE = os.path.join(SKILL, "templates", "official", "Graphs with tutorials",
                                "Dose-response curves.pzt")
CONC = [1e-10, 1e-8, 3e-8, 1e-7, 3e-7, 1e-6, 3e-6, 1e-5, 3e-5, 1e-4, 3e-4]


def demo_rows() -> list[list[float]]:
    """生成两组 4PL 曲线（含 3 重复）的模拟数据。"""
    def curve(top: float, bottom: float, log_ec50: float, slope: float, i: int) -> float:
        y = bottom + (top - bottom) / (1 + 10 ** ((log_ec50 - math.log10(CONC[i])) * slope))
        return round(y + (i % 3 - 1) * 1.5, 3)

    rows = []
    for i, c in enumerate(CONC):
        a = curve(400, 0, -6.5, 1.1, i)
        b = curve(360, 20, -4.8, 1.0, i)
        rows.append([c, a, a + 2, a - 2, b, b + 3, b - 3])
    return rows


def rows_from_csv(path: str) -> list[list[float]]:
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append([float(x) for x in line.replace(",", "\t").split()])
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", default=DEFAULT_TEMPLATE)
    ap.add_argument("--out", default=os.path.join(HERE, "_out"))
    ap.add_argument("--csv", default=None, help="数据文件；缺省用内置模拟数据")
    ap.add_argument("--name", default="run")
    args = ap.parse_args()

    if not os.path.isfile(args.template):
        print("模板不存在，先运行 scripts/fetch_official_templates.py", file=sys.stderr)
        return 2
    os.makedirs(args.out, exist_ok=True)
    work_tpl = os.path.join(args.out, "template.pzt")
    shutil.copy2(args.template, work_tpl)

    rows = rows_from_csv(args.csv) if args.csv else demo_rows()
    ctl = PrismController(timeout=90)

    phase1 = (Pzc()
              .set_path(args.out)
              .open("template.pzt")
              .goto("D", 1)
              .insert_data(rows)
              .goto("R", 2)
              .export_table("stats.csv")
              .save("result.pzf")
              .close())
    r1 = ctl.run_text(phase1.render(), args.out, name=args.name + "_p1",
                      expect=[os.path.join(args.out, "stats.csv"),
                              os.path.join(args.out, "result.pzf")])

    phase2 = (Pzc()
              .set_path(args.out)
              .open("result.pzf")
              .goto("G", 1)
              .export_graph("fig.tif", kind="TIF", resolution=300,
                            mode="RGBhi", compress="LZW")
              .close())
    r2 = ctl.run_text(phase2.render(), args.out, name=args.name + "_p2",
                      expect=[os.path.join(args.out, "fig.tif")])

    for r in (r1, r2):
        status = "OK" if r.ok else "FAIL"
        print(f"[{status}] {os.path.basename(r.script)} {r.elapsed}s  {r.log or r.error}")
        if not r.ok:
            return 1

    for f in ("stats.csv", "fig.tif", "result.pzf"):
        p = os.path.join(args.out, f)
        print(f"  {f:12s} {os.path.getsize(p):>8d} bytes")
    print(f"\n输出目录：{args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
