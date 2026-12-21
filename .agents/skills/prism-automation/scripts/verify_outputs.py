# -*- coding: utf-8 -*-
"""结果验证：日志 + 输出文件 + 文件头 + CSV 可解析性。

    python scripts/verify_outputs.py run.log stats.csv fig.tif result.pzf --json

退出码 0 = 全部通过；1 = 有失败项。
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

MAGIC = {
    ".png": b"\x89PNG\r\n\x1a\n",
    ".tif": (b"II*\x00", b"MM\x00*"),
    ".tiff": (b"II*\x00", b"MM\x00*"),
    ".pdf": b"%PDF",
    ".pzf": None,          # 二进制私有格式，只检查非空
    ".pzt": b"<?xml",
    ".pzfx": b"<?xml",
}


def check_log(path: str) -> dict:
    ok = True
    text = ""
    if not os.path.isfile(path):
        return {"file": path, "ok": False, "reason": "日志不存在"}
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        text = f.read().strip()
    low = text.lower()
    for bad in ("问题", "无法完成", "无法识别", "失败", "problem", "error", "no such"):
        if bad in low:
            ok = False
            break
    if ok and not any(g in low for g in ("完成", "没有错误", "done", "no error")):
        ok = False
    return {"file": path, "ok": ok, "log": text}


def check_file(path: str) -> dict:
    if not os.path.isfile(path):
        return {"file": path, "ok": False, "reason": "文件不存在"}
    size = os.path.getsize(path)
    if size == 0:
        return {"file": path, "ok": False, "reason": "空文件"}
    entry = {"file": path, "size": size, "ok": True}
    ext = os.path.splitext(path)[1].lower()
    magic = MAGIC.get(ext)
    if magic:
        with open(path, "rb") as f:
            head = f.read(16)
        if isinstance(magic, tuple):
            entry["ok"] = any(head.startswith(m) for m in magic)
        else:
            entry["ok"] = head.startswith(magic)
        if not entry["ok"]:
            entry["reason"] = "文件头不符"
    if ext == ".csv" and entry["ok"]:
        try:
            with open(path, encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))
            entry["csv_rows"] = len(rows)
            entry["ok"] = len(rows) > 1
            if not entry["ok"]:
                entry["reason"] = "CSV 只有表头或为空"
        except (OSError, csv.Error) as e:
            entry["ok"] = False
            entry["reason"] = f"CSV 解析失败: {e}"
    return entry


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("log", help="Prism 生成的 .log")
    ap.add_argument("files", nargs="*", help="应存在的输出文件")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    results = [check_log(args.log)] + [check_file(p) for p in args.files]
    ok = all(r["ok"] for r in results)
    if args.json:
        print(json.dumps({"ok": ok, "checks": results}, ensure_ascii=False, indent=2))
    else:
        for r in results:
            mark = "OK  " if r["ok"] else "FAIL"
            extra = r.get("reason") or (f'{r.get("size", "")} bytes'
                                        if "size" in r else r.get("log", ""))
            print(f"[{mark}] {r['file']}  {extra}")
        print("ALL OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
