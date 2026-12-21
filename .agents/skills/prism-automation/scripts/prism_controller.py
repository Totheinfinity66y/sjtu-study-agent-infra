# -*- coding: utf-8 -*-
"""PrismController —— 用官方 CLI 运行 Prism `.pzc` 脚本，全程不出现在桌面上。

职责：
1. 找到 prism.exe（环境变量 / 配置文件 / 常见安装路径）；
2. 以 UTF-8 BOM + CRLF 写脚本；
3. 在**独立的隐藏桌面**上启动 `prism.exe @脚本.pzc`（主桌面不会有任何窗口），带超时；
4. 失败时（Prism 弹 ERROR! STOPPED! 并挂起）识别并强制结束；
5. 解析同名 .log，给出可信的成功/失败结论；
6. 检查声明过的输出文件是否存在且非空。

为什么用隐藏桌面：Prism 是 GUI 程序，启动必建窗口；若在用户桌面启动，
窗口会抢焦点、可能被误点。CreateDesktop + STARTUPINFO.lpDesktop 把进程放到
另一张桌面上，脚本照常执行，用户完全看不到。实测 8.0.2 可用。

为什么要小心写命令行：Prism 用 GetCommandLine 直接解析，**参数两侧不能带引号**
（带引号会把引号当成路径的一部分 → 退回欢迎页空转、没有 .log、进程挂住）。
所以脚本路径不能含空格；8.3 短名（SHORT~1）Prism 也不认。

退出码不可靠（实测成功=0，失败也可能是 0/1/127），
成功判定 = 日志成功标记 + 声明的输出存在。

命令行用法：
    python prism_controller.py doctor
    python prism_controller.py run path\\to\\script.pzc --timeout 180
    python prism_controller.py find
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import subprocess
import sys
import time
from ctypes import wintypes
from dataclasses import dataclass, field
from typing import Iterable

DEFAULT_PRISM = r"C:\Program Files\GraphPad\Prism\prism.exe"

SUCCESS_MARKERS = ("完成", "没有错误", "no error", "no errors", "complete!",
                   "done!", "done.")
# 注意：英文版成功日志是 "COMPLETE! No Errors."，字面含 "errors"，
# 所以不能把裸 "error" 放进失败标记；失败标记只放明确的失败短语。
FAILURE_MARKERS = ("问题", "无法完成", "无法识别", "失败", "problem!",
                   "error!", "error:", "errors occurred", "no such")

# ---------------- Windows 隐藏桌面 ----------------
GENERIC_ALL = 0x10000000
STARTF_USESHOWWINDOW = 0x00000001
SW_HIDE = 0
CREATE_NO_WINDOW = 0x08000000
WAIT_TIMEOUT = 0x102

_user32 = ctypes.WinDLL("user32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)


class _STARTUPINFOW(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD), ("lpReserved", wintypes.LPWSTR),
        ("lpDesktop", wintypes.LPWSTR), ("lpTitle", wintypes.LPWSTR),
        ("dwX", wintypes.DWORD), ("dwY", wintypes.DWORD),
        ("dwXSize", wintypes.DWORD), ("dwYSize", wintypes.DWORD),
        ("dwXCountChars", wintypes.DWORD), ("dwYCountChars", wintypes.DWORD),
        ("dwFillAttribute", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
        ("wShowWindow", wintypes.WORD), ("cbReserved2", wintypes.WORD),
        ("lpReserved2", ctypes.c_void_p), ("hStdInput", wintypes.HANDLE),
        ("hStdOutput", wintypes.HANDLE), ("hStdError", wintypes.HANDLE),
    ]


class _PROCESS_INFORMATION(ctypes.Structure):
    _fields_ = [("hProcess", wintypes.HANDLE), ("hThread", wintypes.HANDLE),
                ("dwProcessId", wintypes.DWORD), ("dwThreadId", wintypes.DWORD)]


_ENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


def _window_titles(hdesk=None, pid: int | None = None) -> list[str]:
    """列出（隐藏）桌面上的窗口标题；给 pid 时只取该进程的。"""
    out: list[str] = []

    def cb(hwnd, _):
        if pid is not None:
            p = wintypes.DWORD()
            _user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
            if p.value != pid:
                return True
        if _user32.IsWindowVisible(hwnd):
            n = _user32.GetWindowTextLengthW(hwnd)
            if n:
                buf = ctypes.create_unicode_buffer(n + 1)
                _user32.GetWindowTextW(hwnd, buf, n + 1)
                t = buf.value.strip()
                if t:
                    out.append(t)
        return True

    proc = _ENUMPROC(cb)
    if hdesk:
        _user32.EnumDesktopWindows(hdesk, proc, 0)
    else:
        _user32.EnumWindows(proc, 0)
    return out


def long_path(path: str) -> str:
    """把 8.3 短名（C:\\Users\\SHORT~1\\...）展开成完整路径。

    Prism 解析不了短名，`SetPath "C:\\Users\\SHORT~1\\..."` 会报 `无法识别的命令`。
    注意 `tempfile.gettempdir()` 在部分机器上返回的就是短名。
    """
    path = os.path.abspath(path)
    if "~" not in path:
        return path
    buf = ctypes.create_unicode_buffer(1024)
    n = _kernel32.GetLongPathNameW(path, buf, 1024)
    return buf.value if n else path


def find_prism(explicit: str | None = None) -> str:
    """按优先级找 prism.exe，找不到抛 FileNotFoundError。"""
    candidates: list[str] = []
    if explicit:
        candidates.append(explicit)
    if os.environ.get("PRISM_EXE"):
        candidates.append(os.environ["PRISM_EXE"])
    cfg = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prism.local.json")
    if os.path.exists(cfg):
        try:
            with open(cfg, encoding="utf-8") as f:
                candidates.append(json.load(f).get("prism_exe", ""))
        except (OSError, ValueError):
            pass
    candidates += [
        DEFAULT_PRISM,
        r"C:\Program Files\GraphPad\Prism\Prism CN\prism.exe",
        r"C:\Program Files\GraphPad\Prism11\prism.exe",
        r"C:\Program Files\GraphPad\Prism10\prism.exe",
        r"C:\Program Files\GraphPad\Prism9\prism.exe",
        r"C:\Program Files\GraphPad\Prism8\prism.exe",
        r"C:\Program Files (x86)\GraphPad\Prism8\prism.exe",
    ]
    for c in candidates:
        if c and os.path.isfile(c):
            return os.path.abspath(c)
    raise FileNotFoundError("找不到 prism.exe：设置 PRISM_EXE，或在 prism.local.json 写 prism_exe")


def _kill_tree(pid: int) -> None:
    try:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                       capture_output=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        pass


@dataclass
class RunResult:
    script: str
    ok: bool
    rc: int | None
    stuck: bool
    log: str
    elapsed: float
    windows: list[str] = field(default_factory=list)
    missing_outputs: list[str] = field(default_factory=list)
    empty_outputs: list[str] = field(default_factory=list)
    error: str | None = None

    def require_ok(self) -> "RunResult":
        if not self.ok:
            detail = self.error or self.log or "（无日志）"
            raise PrismError(f"Prism 脚本失败: {detail}")
        return self

    def to_dict(self) -> dict:
        return {k: getattr(self, k) for k in
                ("script", "ok", "rc", "stuck", "log", "elapsed",
                 "windows", "missing_outputs", "empty_outputs", "error")}


class PrismError(RuntimeError):
    pass


def evaluate_log(log: str) -> tuple[bool, str | None]:
    low = log.lower()
    if any(m in low for m in FAILURE_MARKERS):
        return False, log.strip().splitlines()[-1] if log.strip() else "日志含失败标记"
    if any(m in low for m in SUCCESS_MARKERS):
        return True, None
    if not log.strip():
        return False, "日志为空"
    return False, log.strip().splitlines()[-1]


class PrismController:
    def __init__(self, prism_exe: str | None = None, timeout: float = 180.0,
                 poll: float = 0.4, hidden: bool = True) -> None:
        self.exe = find_prism(prism_exe)
        self.timeout = timeout
        self.poll = poll
        self.hidden = hidden   # False 时在用户桌面上开窗，只用于调试

    # ---------- 运行 ----------
    def _spawn(self, script_path: str):
        """启动 Prism，返回 (hdesk, hProcess, pid)。"""
        q_exe = f'"{self.exe}"'
        cmdline = ctypes.create_unicode_buffer(f"{q_exe} @{script_path}")
        si = _STARTUPINFOW()
        si.cb = ctypes.sizeof(si)
        pi = _PROCESS_INFORMATION()
        hdesk = None

        if self.hidden:
            desk = "PrismHiddenSkill"
            hdesk = _user32.CreateDesktopW(desk, None, None, 0, GENERIC_ALL, None)
            if not hdesk:
                raise OSError(ctypes.get_last_error(), "CreateDesktopW 失败")
            si.lpDesktop = desk
            si.dwFlags = STARTF_USESHOWWINDOW
            si.wShowWindow = SW_HIDE

        ok = _kernel32.CreateProcessW(self.exe, cmdline, None, None, False,
                                      CREATE_NO_WINDOW if self.hidden else 0,
                                      None, None, ctypes.byref(si), ctypes.byref(pi))
        if not ok:
            if hdesk:
                _user32.CloseDesktop(hdesk)
            raise OSError(ctypes.get_last_error(), "CreateProcessW 失败")
        return hdesk, pi

    def run_script(self, script_path: str, timeout: float | None = None,
                   expect: Iterable[str] = (), allow_overwrite: bool = False) -> RunResult:
        script_path = long_path(script_path)
        if not os.path.isfile(script_path):
            raise FileNotFoundError(script_path)
        if " " in script_path:
            raise PrismError(
                "脚本路径不能含空格（Prism 无法解析带引号的 @参数）："
                f"{script_path}")
        expect = [os.path.abspath(p) for p in expect]
        if not allow_overwrite:
            existing = [p for p in expect if os.path.exists(p)]
            if existing:
                raise PrismError("输出已存在，拒绝覆盖（allow_overwrite=True 才覆盖）："
                                 + ", ".join(existing))
        timeout = self.timeout if timeout is None else timeout
        log_path = os.path.splitext(script_path)[0] + ".log"
        try:
            os.remove(log_path)
        except OSError:
            pass

        t0 = time.time()
        hdesk, pi = self._spawn(script_path)
        try:
            while True:
                if _kernel32.WaitForSingleObject(pi.hProcess, int(self.poll * 1000)) == 0:
                    break
                if time.time() - t0 > timeout:
                    break

            stuck = _kernel32.WaitForSingleObject(pi.hProcess, 0) == WAIT_TIMEOUT
            windows: list[str] = []
            if stuck:
                windows = _window_titles(hdesk, pi.dwProcessId)
                _kernel32.TerminateProcess(pi.hProcess, 1)
                _kernel32.WaitForSingleObject(pi.hProcess, 5000)
                rc: int | None = None
            else:
                code = wintypes.DWORD()
                _kernel32.GetExitCodeProcess(pi.hProcess, ctypes.byref(code))
                rc = code.value
        finally:
            _kernel32.CloseHandle(pi.hThread)
            _kernel32.CloseHandle(pi.hProcess)
            if hdesk:
                _user32.CloseDesktop(hdesk)

        log = ""
        if os.path.exists(log_path):
            with open(log_path, encoding="utf-8-sig", errors="replace") as f:
                log = f.read().strip()

        ok, err = evaluate_log(log)
        if stuck:
            ok = False
            err = "Prism 未退出（通常是 ERROR! STOPPED! 对话框）：" + (err or "")

        missing, empty = [], []
        for out in expect:
            if not os.path.exists(out):
                missing.append(out)
            elif os.path.getsize(out) == 0:
                empty.append(out)
        if missing or empty:
            ok = False
            err = err or f"输出缺失={missing} 空文件={empty}"

        return RunResult(script=script_path, ok=ok, rc=rc, stuck=stuck,
                         log=log, elapsed=round(time.time() - t0, 2), windows=windows,
                         missing_outputs=missing, empty_outputs=empty, error=err)

    def run_text(self, script: str, directory: str, name: str = "run",
                 expect: Iterable[str] = (), timeout: float | None = None,
                 allow_overwrite: bool = False) -> RunResult:
        os.makedirs(directory, exist_ok=True)
        path = os.path.join(directory, name + ".pzc")
        body = script.replace("\r\n", "\n").replace("\n", "\r\n")
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            f.write(body)
        return self.run_script(path, timeout=timeout, expect=expect,
                               allow_overwrite=allow_overwrite)

    # ---------- 自检 ----------
    def doctor(self) -> dict:
        info = {"exe": self.exe, "exists": os.path.isfile(self.exe),
                "hidden": self.hidden}
        try:
            info["version"] = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 f"(Get-Item '{self.exe}').VersionInfo.ProductVersion"],
                capture_output=True, timeout=30, text=True).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            info["version"] = None
        # 脚本路径不能有空格，工作目录同样
        info["workdir_has_space"] = " " in os.getcwd()
        info["workdir"] = os.getcwd()
        return info


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Prism 脚本控制器")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("find", help="打印找到的 prism.exe")
    sub.add_parser("doctor", help="检查 Prism 安装与版本")

    r = sub.add_parser("run", help="运行 .pzc")
    r.add_argument("script")
    r.add_argument("--timeout", type=float, default=180)
    r.add_argument("--expect", nargs="*", default=[], help="必须存在的输出文件")
    r.add_argument("--force", action="store_true", help="允许覆盖已存在的输出")
    r.add_argument("--visible", action="store_true", help="在用户桌面上开窗（调试用）")
    r.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    try:
        ctl = PrismController(hidden=not getattr(args, "visible", False))
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        return 2

    if args.cmd == "find":
        print(ctl.exe)
        return 0
    if args.cmd == "doctor":
        print(json.dumps(ctl.doctor(), ensure_ascii=False, indent=2))
        return 0

    res = ctl.run_script(args.script, timeout=args.timeout, expect=args.expect,
                         allow_overwrite=args.force)
    if args.json:
        print(json.dumps(res.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"ok={res.ok} rc={res.rc} stuck={res.stuck} {res.elapsed}s")
        print("log:", res.log.replace("\n", " | "))
        if res.error:
            print("error:", res.error)
        if res.windows:
            print("windows:", res.windows)
    return 0 if res.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
