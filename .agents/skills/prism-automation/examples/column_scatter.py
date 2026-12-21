# -*- coding: utf-8 -*-
"""示例：3 组「逐点散点 + 均值线 + 误差棒」，一条命令出 300 dpi 图。

用的是官方 Portfolio 里的 `Column scatter plot.pzt`（Prism 9.2 生成，Prism 8 能开）。
演示三件事：

1. 模板列标题是普通 XML 文本，可以按任务改（Control / H2O2 / H2O2+NAC）；
2. 换数据时用 `ClearTable 1,1`（只清数据区）；不带参数的 `ClearTable` 会连列标题
   一起擦掉，图上的 X 轴组标签就没了；
3. 全程在隐藏桌面上跑，桌面不会出现 Prism 窗口。

    python examples/column_scatter.py
    python examples/column_scatter.py --out D:\\tmp\\demo
    python examples/column_scatter.py --keep-tables     # 不裁掉模板自带的统计表

输出：<out>/fig.tif（300 dpi）、<out>/fig.png。
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SKILL, "scripts"))

from prism_controller import PrismController, long_path  # noqa: E402
from pzc_builder import Pzc  # noqa: E402

TEMPLATE = os.path.join(SKILL, "templates", "official", "Graphs to explore",
                        "Column scatter plot.pzt")

# 模板原来的列标题 -> 想显示的组名（纯 ASCII，见 README 的缺字说明）
RENAME = {"Control": "Control", "Treated": "H2O2", "Treated\n+Antagonist": "H2O2+NAC"}

GROUPS = [
    ("Control",  [1.02, 0.95, 1.08, 0.98, 1.03, 0.94]),
    ("H2O2",     [2.35, 2.48, 2.16, 2.62, 2.41, 2.29]),
    ("H2O2+NAC", [1.31, 1.42, 1.28, 1.51, 1.35, 1.39]),
]


def prepare_template(workdir: str) -> str:
    """把模板复制到工作目录，并改掉三列的标题。"""
    text = open(TEMPLATE, encoding="utf-8").read()
    for old, new in RENAME.items():
        text = text.replace(f"<Title>{old}</Title>", f"<Title>{new}</Title>")
    dst = os.path.join(workdir, "column_template.pzt")
    with open(dst, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return dst


def crop_to_graph(src: str, dst_stem: str) -> tuple[int, int, int, int]:
    """模板把统计表也排在同一页上，按留白把上面那张图裁出来。"""
    im = Image.open(src)
    gray = np.array(im.convert("L"))
    rows = np.where((gray < 235).any(axis=1))[0]
    if not len(rows):
        raise RuntimeError("导出图是空白")
    gaps = [(rows[i + 1] - rows[i], rows[i]) for i in range(len(rows) - 1)]
    big = [g for g in gaps if g[0] >= 40]
    cut = big[0][1] + 15 if big else rows[-1]
    band = gray[rows[0]:cut + 1]
    cols = np.where((band < 235).any(axis=0))[0]
    box = (max(0, cols[0] - 20), max(0, rows[0] - 20),
           min(im.size[0], cols[-1] + 21), min(im.size[1], cut + 20))
    out = im.crop(box)
    for ext in ("tif", "png"):
        out.save(f"{dst_stem}.{ext}", dpi=(300, 300))
    return box


def main() -> int:
    ap = argparse.ArgumentParser()
    # 默认放在 examples/_work；不要用 %TEMP%（本机实测 Prism 在该目录下导图会失败，原因待核对）
    ap.add_argument("--out", default=long_path(os.path.join(HERE, "_work")))
    ap.add_argument("--keep-tables", action="store_true")
    args = ap.parse_args()

    if not os.path.exists(TEMPLATE):
        print("找不到官方模板，先运行 scripts/fetch_official_templates.py --msi <InstallPrism9.msi>",
              file=sys.stderr)
        return 2
    args.out = long_path(args.out)   # 用户也可能传进 8.3 短名
    os.makedirs(args.out, exist_ok=True)
    work = args.out
    if " " in os.path.abspath(work):
        print("输出目录不能含空格（Prism 无法解析带引号的 @脚本 参数）", file=sys.stderr)
        return 2

    prepare_template(work)
    rows = [list(map(float, r)) for r in zip(*[v for _, v in GROUPS])]

    script = (Pzc()
              .set_path(work)
              .open("column_template.pzt")
              .goto("D", 1)
              .clear_table(1, 1)                  # 只清数据区；不带参数的 ClearTable 会擦掉列标题
              .insert_data(rows, row=1, col=1)
              .goto("G", 1)
              .export_graph("fig_raw.tif", kind="TIF", resolution=300,
                            mode="RGBhi", compress="LZW")
              .close())

    ctl = PrismController(timeout=120)
    res = ctl.run_text(script.render(), work, name="build",
                       expect=[os.path.join(work, "fig_raw.tif")],
                       allow_overwrite=True)
    res.require_ok()
    print(f"Prism 用时 {res.elapsed}s，日志：{res.log}")

    stem = os.path.join(args.out, "fig")
    if args.keep_tables:
        for ext in ("tif", "png"):
            Image.open(os.path.join(work, "fig_raw.tif")).save(f"{stem}.{ext}", dpi=(300, 300))
    else:
        print("裁剪框:", crop_to_graph(os.path.join(work, "fig_raw.tif"), stem))
    for ext in ("tif", "png"):
        p = f"{stem}.{ext}"
        print(f"  {p}  {os.path.getsize(p):,} B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
