# -*- coding: utf-8 -*-
"""PzcBuilder —— 生成合法 Prism `.pzc` 脚本的最小 DSL。

只覆盖经过官方文档确认的命令；不认识的命令直接报错，避免写出“看起来像”的假脚本。

用法：
    from pzc_builder import Pzc

    s = (Pzc()
         .set_path(r"D:\work")
         .open("dose_template.pzt")
         .goto("D", 1)
         .clear_table()
         .insert_data([[1e-10, 0, 3, 2], [1e-9, 11, 33, 25]])
         .goto("R", 1, "V3")
         .export_table("result.csv")
         .goto("G", 1)
         .export_graph("fig.tif", kind="TIF", resolution=300, mode="RGBhi", compress="LZW")
         .save("done.pzf")
         .close())
    s.write(r"D:\work\run.pzc")

设计约束（来自官方文档与实测）：
- 文件必须 UTF-8 **带 BOM** + CRLF；
- 一条命令一行，不超过 64,000 字符；
- 路径含空格必须加引号；
- 文件名里不能有双引号（Prism 脚本没有转义机制）。
"""
from __future__ import annotations

import os
from typing import Iterable, Sequence

MAX_SCRIPT_CHARS = 64000

GRAPH_KINDS = {
    "PNG": ("ExportPNG", "resolution", "CLEAR"),
    "JPG": ("ExportJPG", "mode", "resolution"),
    "BMP": ("ExportBMP", "mode", "resolution"),
    "TIF": ("ExportTIF", "resolution", "mode", "compress", "CLEAR"),
    "EPS": ("ExportEPS", "mode", "CLEAR", "nofonts"),
    "PDF": ("ExportPDF", "mode", "CLEAR"),
    "SVG": ("ExportSVG", "CLEAR"),
    "EMF": ("ExportEMF", "CLEAR"),
    "WMF": ("ExportWMF", "CLEAR"),
}

TIF_MODES = {"RGBlow", "RGBhi", "CMYK", "GRAY", "MONO"}
PDF_EPS_MODES = {"RGB", "CMYK", "Grayscale"}
RESOLUTIONS = {100, 300, 600, 1200}


def q(text: str) -> str:
    """把参数包成 Prism 可接受的字面量。

    Prism 8.0.2 实测：未加引号的路径/文件名（即使不含空格）会被判为
    “无法识别的命令”，所以这里**一律加引号**。
    """
    text = str(text)
    if '"' in text:
        raise ValueError(f'Prism 脚本无法表示含双引号的参数: {text!r}')
    return f'"{text}"'


def fmt_num(value) -> str:
    if isinstance(value, bool):
        raise TypeError("bool 不是合法的 Prism 数值")
    if isinstance(value, int):
        return str(value)
    f = float(value)
    if f != f or f in (float("inf"), float("-inf")):
        raise ValueError(f"非法数值: {value!r}")
    return format(f, ".10g")


class Pzc:
    def __init__(self) -> None:
        self._lines: list[str] = []

    # ---------- 基础 ----------
    def raw(self, line: str) -> "Pzc":
        """追加一条未经封装的命令（调用方自负正确性）。"""
        line = line.strip()
        if not line:
            raise ValueError("空命令")
        if "\n" in line or "\r" in line:
            raise ValueError("一条命令不能跨行")
        self._lines.append(line)
        return self

    def comment(self, text: str) -> "Pzc":
        return self.raw("// " + text.replace("\n", " "))

    def blank(self) -> "Pzc":
        self._lines.append("")
        return self

    # ---------- 文件与导航 ----------
    def set_path(self, path: str) -> "Pzc":
        return self.raw(f"SetPath {q(path)}")

    def open(self, filename: str) -> "Pzc":
        return self.raw(f"Open {q(filename)}")

    def save(self, filename: str | None = None) -> "Pzc":
        return self.raw("Save" if filename is None else f"Save {q(filename)}")

    def close(self) -> "Pzc":
        return self.raw("Close")

    def goto(self, section: str | None = None, sheet: int | None = None,
             view: int | None = None, step: str | None = None) -> "Pzc":
        if step in ("+", "-"):
            return self.raw(f"GoTo {step}")
        parts = []
        if section is not None:
            section = section.upper()
            if section not in {"D", "I", "R", "G", "L"}:
                raise ValueError(f"section 只能是 D/I/R/G/L: {section}")
            parts.append(section)
        if sheet is not None:
            parts.append(str(int(sheet)))
        if view is not None:
            parts.append(f"V{int(view)}")
        if not parts:
            raise ValueError("GoTo 至少需要一个参数")
        return self.raw("GoTo " + ", ".join(parts))

    def recalc_all(self) -> "Pzc":
        return self.raw("RecalcAll")

    def set_sheet_title(self, title: str, keep: int | None = None) -> "Pzc":
        return self.raw(f"SetSheetTitle {q(title)}" + (f" {int(keep)}" if keep else ""))

    def create_log(self) -> "Pzc":
        return self.raw("CreateLog")

    # ---------- 数据 ----------
    def clear_table(self, row: int | None = None, col: int | None = None,
                    subcol: int | None = None) -> "Pzc":
        """清空数据表。

        实测（Prism 8.0.2）：**不带参数**的 `ClearTable` 会把列标题（组名）也擦掉，
        结果是图上的 X 轴组标签消失、结果表表头变空。
        换数据时请用 `clear_table(1, 1)`：只清数据区，保留列标题。
        """
        if row is None and col is None and subcol is None:
            return self.raw("ClearTable")
        return self.raw(f"ClearTable {int(row)}, {int(col)}"
                        + (f", {int(subcol)}" if subcol is not None else ""))

    def set_y_replicates(self, n: int) -> "Pzc":
        return self.raw(f"SetYReplicates {int(n)}")

    def import_file(self, filename: str | None = None, row: int | None = None,
                    col: int | None = None, subcol: int | None = None) -> "Pzc":
        if filename is None and row is None and col is None and subcol is None:
            return self.raw("Import")
        args = [q(filename)] if filename is not None else []
        for v in (row, col, subcol):
            if v is not None:
                args.append(str(int(v)))
        return self.raw("Import " + ", ".join(args))

    def insert_data(self, rows: Iterable[Sequence[object]], row: int = 1, col: int = 1,
                    subcol: int = 1) -> "Pzc":
        """生成 InsertData 块。

        实测（Prism 8.0.2）：`<Data>` 行内的逗号后面**不能有空格**，
        否则 Prism 报“无法识别的命令”。官方示例 `1, 2, 4` 的写法在本机不能用。
        """
        body = []
        seen = 0
        width = None
        for r in rows:
            vals = [fmt_num(v) for v in r if v is not None]
            if not vals:
                continue
            if width is None:
                width = len(vals)
            elif len(vals) != width:
                raise ValueError(f"第 {seen + 1} 行有 {len(vals)} 个值，之前是 {width} 个；"
                                 "Prism 的 <Data> 要求行列对齐")
            body.append(",".join(vals))
            seen += 1
        if not body:
            raise ValueError("InsertData 没有数据")
        self.raw(f"InsertData {int(row)}, {int(col)}, {int(subcol)}")
        self.raw("<Data>")
        for line in body:
            self.raw(line)
        self.raw("</Data>")
        return self

    def duplicate_family(self, prepend: str | None = None, clear: bool = False) -> "Pzc":
        args = []
        if prepend:
            args.append(q(prepend))
        if clear:
            args.append("CLEAR")
        return self.raw("DuplicateFamily" + (" " + " ".join(args) if args else ""))

    # ---------- 导出 ----------
    def export_table(self, filename: str, all_tables: bool = False) -> "Pzc":
        return self.raw(f"ExportTable {q(filename)}" + (" ALL" if all_tables else ""))

    def export_graph(self, filename: str, kind: str = "PNG", resolution: int | None = None,
                     mode: str | None = None, compress: str | None = None,
                     clear: bool = False, nofonts: bool = False) -> "Pzc":
        kind = kind.upper()
        if kind not in GRAPH_KINDS:
            raise ValueError(f"不支持的图格式: {kind}（可选 {', '.join(GRAPH_KINDS)}）")
        cmd = GRAPH_KINDS[kind][0]
        args = [q(filename)]
        if resolution is not None:
            if resolution not in RESOLUTIONS:
                raise ValueError(f"分辨率只能是 {sorted(RESOLUTIONS)}: {resolution}")
            args.append(str(resolution))
        if mode is not None:
            if kind == "TIF" and mode not in TIF_MODES:
                raise ValueError(f"TIF mode 只能是 {sorted(TIF_MODES)}")
            if kind in ("EPS", "PDF") and mode not in PDF_EPS_MODES:
                raise ValueError(f"{kind} mode 只能是 {sorted(PDF_EPS_MODES)}")
            args.append(mode)
        if compress is not None:
            if kind != "TIF":
                raise ValueError("只有 TIF 支持压缩参数")
            if compress.lower() not in ("compress", "lzw"):
                raise ValueError("TIF 压缩只能是 compress 或 LZW")
            args.append("LZW" if compress.lower() == "lzw" else "compress")
        if clear:
            args.append("CLEAR")
        if nofonts:
            if kind != "EPS":
                raise ValueError("nofonts 只用于 EPS")
            args.append("nofonts")
        return self.raw(cmd + " " + " ".join(args))

    def open_output(self, filename: str, clear: bool = True,
                    delimiter: str | None = None) -> "Pzc":
        args = [q(filename)]
        if clear:
            args.append("CLEAR")
        if delimiter is not None:
            if len(delimiter) != 1 or delimiter == '"':
                raise ValueError("分隔符必须是单个字符")
            args.append(q(delimiter))
        return self.raw("OpenOutput " + ", ".join(args))

    def close_output(self) -> "Pzc":
        return self.raw("CloseOutput")

    def w_table(self, title: str, row: int, col: int,
                subcol: int | None = None) -> "Pzc":
        args = [q(title), str(int(row)), str(int(col))]
        if subcol is not None:
            args.append(str(int(subcol)))
        return self.raw("WTable " + ", ".join(args))

    def table_csv(self, delimiter: str = ",") -> "Pzc":
        return self.raw(f"Table CSV {q(delimiter)}")

    def w_text(self, text: str, sep: str | None = None) -> "Pzc":
        line = f"WText {q(text)}"
        if sep in (";", "&"):
            line += f" {sep}"
        return self.raw(line)

    # ---------- 输出 ----------
    def render(self) -> str:
        text = "\r\n".join(self._lines) + "\r\n"
        if len(text) > MAX_SCRIPT_CHARS:
            raise ValueError(f"脚本 {len(text)} 字符，超过 Prism 上限 {MAX_SCRIPT_CHARS}")
        return text

    def write(self, path: str) -> str:
        text = self.render()
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            f.write(text)
        return path


if __name__ == "__main__":
    demo = (Pzc()
            .comment("demo: 打开模板、换数据、导出结果与图")
            .set_path(r"D:\work")
            .open("dose.pzt")
            .goto("D", 1)
            .clear_table()
            .insert_data([[1e-10, 0, 3, 2], [1e-9, 11, 33, 25]])
            .goto("R", 1, "V2")
            .export_table("result.csv")
            .goto("G", 1)
            .export_graph("fig.tif", kind="TIF", resolution=300, mode="RGBhi", compress="LZW")
            .save("done.pzf")
            .close())
    print(demo.render())
