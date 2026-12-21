# -*- coding: utf-8 -*-
"""最小闭环测试：模板 → 换数据 → 重算 → 导统计 → 导图 → 保存 → 查日志。

前置：已运行 `scripts/fetch_official_templates.py`，`templates/official/` 存在。
运行：python tests/test_minimal_loop.py

用的官方模板 `Dose-response curves.pzt`：
- 数据表：11 个 X（浓度 M），2 个 Y 组，各 3 个重复
- R1 = 数据视图，R2 = 拟合参数表（LogIC50、HillSlope、R² 等）
- G1 = 剂量-反应曲线

本机 Prism 8.0.2 实测出来的规则（详见 references/04-cli.md）：
1. `Open` 用绝对路径、命令名/文件名不加引号都会失败 → 模板先复制到工作目录，相对名 + 引号；
2. 数据行逗号后不能有空格；
3. `ClearTable` 会让结果页无法再导出 → 用 `InsertData` 原位覆盖；
4. `ExportTable` 与 `ExportTIF` 同一次运行不稳定 → 拆两阶段（先导表+存盘，再导图）。
"""
from __future__ import annotations

import csv
import math
import os
import shutil
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SKILL, "scripts"))

from prism_controller import PrismController  # noqa: E402
from pzc_builder import Pzc  # noqa: E402

TEMPLATE = os.path.join(SKILL, "templates", "official", "Graphs with tutorials",
                        "Dose-response curves.pzt")
WORK = os.path.join(HERE, "_work")

CONC = [1e-10, 1e-8, 3e-8, 1e-7, 3e-7, 1e-6, 3e-6, 1e-5, 3e-5, 1e-4, 3e-4]


def mock_y(top: float, bottom: float, log_ec50: float, slope: float) -> list[float]:
    out = []
    for i, c in enumerate(CONC):
        x = math.log10(c)
        y = bottom + (top - bottom) / (1 + 10 ** ((log_ec50 - x) * slope))
        out.append(round(y + (i % 3 - 1) * 1.5, 3))
    return out


def mock_rows() -> list[list[float]]:
    a = mock_y(400, 0, -6.5, 1.1)
    b = mock_y(360, 20, -4.8, 1.0)
    rows = []
    for i, c in enumerate(CONC):
        rows.append([c, a[i], a[i] + 2, a[i] - 2, b[i], b[i] + 3, b[i] - 3])
    return rows


class MinimalLoop(unittest.TestCase):
    def setUp(self) -> None:
        if not os.path.isfile(TEMPLATE):
            self.skipTest("缺少官方模板，先运行 scripts/fetch_official_templates.py")
        shutil.rmtree(WORK, ignore_errors=True)
        os.makedirs(WORK, exist_ok=True)
        shutil.copy2(TEMPLATE, os.path.join(WORK, "template.pzt"))

    def test_full_loop(self) -> None:
        ctl = PrismController(timeout=90)
        stats = os.path.join(WORK, "stats.csv")
        pzf = os.path.join(WORK, "result.pzf")
        fig = os.path.join(WORK, "fig.tif")

        # 阶段 1：打开模板 → 原位覆盖数据 → 导统计 → 存盘
        phase1 = (Pzc()
                  .set_path(WORK)
                  .open("template.pzt")
                  .goto("D", 1)
                  .insert_data(mock_rows())
                  .goto("R", 2)
                  .export_table("stats.csv")
                  .save("result.pzf")
                  .close())
        res1 = ctl.run_text(phase1.render(), WORK, name="phase1", expect=[stats, pzf])

        # 阶段 2：打开存盘 → 导图（避免与 ExportTable 同脚本）
        phase2 = (Pzc()
                  .set_path(WORK)
                  .open("result.pzf")
                  .goto("G", 1)
                  .export_graph("fig.tif", kind="TIF", resolution=300,
                                mode="RGBhi", compress="LZW")
                  .close())
        res2 = ctl.run_text(phase2.render(), WORK, name="phase2", expect=[fig])

        for res in (res1, res2):
            self.assertTrue(res.ok, msg=f"{res.error}\nlog={res.log}\nwindows={res.windows}")
        self.assertGreater(os.path.getsize(fig), 50_000, "导出的 TIFF 太小")
        self.assertGreater(os.path.getsize(pzf), 10_000, "保存的 pzf 太小")

        with open(stats, encoding="utf-8-sig", newline="") as f:
            table = list(csv.reader(f))
        flat = ",".join(",".join(r) for r in table)
        self.assertIn("Sigmoidal", flat)
        self.assertIn("LogIC50", flat)
        # 中文版输出“R平方值”，英文版（Prism 11）输出“R squared”
        self.assertTrue("R平方值" in flat or "R squared" in flat, flat[:500])

        print(f"\nphase1 {res1.elapsed}s / phase2 {res2.elapsed}s")
        print(f"stats rows={len(table)}, fig={os.path.getsize(fig)} bytes, "
              f"pzf={os.path.getsize(pzf)} bytes")
        print("stats head:", table[:6])


if __name__ == "__main__":
    unittest.main(verbosity=2)
