# -*- coding: utf-8 -*-
"""从 GraphPad Prism 官方安装包里取出官方模板库（不安装 Prism）。

来源：Prism 9 安装包 `InstallPrism9.msi` 内含
    Portfolio/Graphs to explore/*.pzt
    Portfolio/Graphs with tutorials/*.pzt
    Equations/*.pzt
    SampleData/ SampleScripts/
共 67 个官方 `.pzt` 模板。

用法：
    python fetch_official_templates.py --msi "D:\\...\\InstallPrism9.msi"
    python fetch_official_templates.py --from-dir "D:\\...\\prism9msi"
    python fetch_official_templates.py --list          # 只列已有的模板

行为：
- 用 `msiexec /a` 行政安装到临时目录（不写注册表、不安装程序）；
- 把 `.pzt` 复制到 `<skill>/templates/official/<分类>/`；
- 生成 `templates/catalog.json`；
- 默认不覆盖已有文件，`--force` 才覆盖。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_DIR = os.path.join(SKILL_DIR, "templates")
OFFICIAL_DIR = os.path.join(TEMPLATE_DIR, "official")
CATALOG = os.path.join(TEMPLATE_DIR, "catalog.json")

DEFAULT_MSI = os.environ.get("PRISM_MSI", "")


def extract_msi(msi: str, dest: str) -> None:
    os.makedirs(dest, exist_ok=True)
    cmd = ["msiexec", "/a", os.path.abspath(msi), "/qn", f"TARGETDIR={os.path.abspath(dest)}"]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if proc.returncode != 0:
        raise RuntimeError(f"msiexec 解包失败 rc={proc.returncode}: {proc.stderr.strip()}")


def collect(root: str) -> list[str]:
    out = []
    for dirpath, _, files in os.walk(root):
        for f in files:
            if f.lower().endswith(".pzt"):
                out.append(os.path.join(dirpath, f))
    return sorted(out)


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def install(src_root: str, force: bool = False) -> dict:
    files = collect(src_root)
    if not files:
        raise RuntimeError(f"{src_root} 下没有找到 .pzt")
    catalog = []
    copied = skipped = 0
    for src in files:
        rel = os.path.relpath(src, src_root)
        parts = rel.split(os.sep)
        # 去掉 msiexec 解包时可能多出的层级，保留最后两级分类
        category = parts[-2] if len(parts) >= 2 else "uncategorized"
        name = parts[-1]
        dst_dir = os.path.join(OFFICIAL_DIR, category)
        dst = os.path.join(dst_dir, name)
        os.makedirs(dst_dir, exist_ok=True)
        entry = {
            "name": os.path.splitext(name)[0],
            "file": os.path.relpath(dst, SKILL_DIR).replace("\\", "/"),
            "category": category,
            "format": "pzt",
            "size": os.path.getsize(src),
            "sha256": sha256(src),
            "source": os.path.basename(os.path.dirname(src_root.rstrip(os.sep)))
                      or "official-installer",
        }
        if os.path.exists(dst) and not force:
            skipped += 1
        else:
            shutil.copy2(src, dst)
            copied += 1
        catalog.append(entry)
    catalog.sort(key=lambda e: (e["category"], e["name"]))
    with open(CATALOG, "w", encoding="utf-8") as f:
        json.dump({"count": len(catalog), "templates": catalog}, f,
                  ensure_ascii=False, indent=2)
    return {"found": len(catalog), "copied": copied, "skipped": skipped, "catalog": CATALOG}


def list_existing() -> int:
    if not os.path.exists(CATALOG):
        print("尚无 catalog.json，请先运行 --msi 或 --from-dir")
        return 1
    with open(CATALOG, encoding="utf-8") as f:
        data = json.load(f)
    for e in data["templates"]:
        print(f'{e["category"]:28s} {e["name"]}')
    print(f'\n共 {data["count"]} 个模板')
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="提取 GraphPad Prism 官方模板库")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--msi", default=None, help="InstallPrism9.msi 路径（默认读环境变量 PRISM_MSI）")
    g.add_argument("--from-dir", default=None, help="已解包的安装目录")
    g.add_argument("--list", action="store_true", help="列出现有模板")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的模板")
    args = ap.parse_args(argv)

    if args.list:
        return list_existing()

    if args.from_dir:
        print(json.dumps(install(args.from_dir, args.force), ensure_ascii=False, indent=2))
        return 0

    msi = args.msi or DEFAULT_MSI
    if not msi:
        print("未指定 MSI：请用 --msi 指定，或设置环境变量 PRISM_MSI，或用 --from-dir 指向已解包目录。",
              file=sys.stderr)
        return 2
    if not os.path.isfile(msi):
        print(f"找不到 MSI: {msi}\n请用 --msi 指定，或用 --from-dir 指向已解包目录。",
              file=sys.stderr)
        return 2
    tmp = tempfile.mkdtemp(prefix="prism_tpl_")
    try:
        extract_msi(msi, tmp)
        print(json.dumps(install(tmp, args.force), ensure_ascii=False, indent=2))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
