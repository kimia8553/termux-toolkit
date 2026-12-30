#!/usr/bin/env python3
"""Termux Toolkit: safe, read-only Android/Termux diagnostics."""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List


def read_android_property(name: str) -> str:
    """Read an Android property using getprop, returning 'unknown' if unavailable."""
    if not shutil.which("getprop"):
        return "unknown"
    try:
        result = subprocess.run(
            ["getprop", name],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        value = result.stdout.strip()
        return value or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def device_info() -> Dict[str, str]:
    return {
        "Device model": read_android_property("ro.product.model"),
        "Manufacturer": read_android_property("ro.product.manufacturer"),
        "Android release": read_android_property("ro.build.version.release"),
        "Android SDK": read_android_property("ro.build.version.sdk"),
        "Build fingerprint": read_android_property("ro.build.fingerprint"),
        "Python": platform.python_version(),
        "System": platform.system(),
        "Machine": platform.machine(),
    }


def cpu_info() -> Dict[str, str]:
    info = {
        "Processor": platform.processor() or "unknown",
        "CPU cores (logical)": str(os.cpu_count() or "unknown"),
        "Architecture": platform.machine() or "unknown",
    }
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        try:
            for line in cpuinfo.read_text(errors="replace").splitlines():
                if line.lower().startswith(("hardware", "model name", "processor")):
                    key, _, value = line.partition(":")
                    if value.strip():
                        info.setdefault(key.strip().title(), value.strip())
                    if len(info) >= 6:
                        break
        except OSError:
            pass
    return info


def memory_info() -> Dict[str, str]:
    """Return memory details from /proc/meminfo when readable."""
    meminfo = Path("/proc/meminfo")
    if not meminfo.exists():
        return {"Status": "Memory information is unavailable on this system."}

    values: Dict[str, int] = {}
    try:
        for line in meminfo.read_text(errors="replace").splitlines():
            key, _, rest = line.partition(":")
            if key in {"MemTotal", "MemAvailable", "MemFree"}:
                parts = rest.strip().split()
                if parts:
                    values[key] = int(parts[0]) * 1024
    except (OSError, ValueError):
        return {"Status": "Could not read memory information."}

    def gib(n: int) -> str:
        return f"{n / (1024 ** 3):.2f} GiB"

    result = {}
    if "MemTotal" in values:
        result["Total RAM"] = gib(values["MemTotal"])
    if "MemAvailable" in values:
        result["Available RAM"] = gib(values["MemAvailable"])
    elif "MemFree" in values:
        result["Free RAM (not including cache)"] = gib(values["MemFree"])
    return result or {"Status": "No recognized memory fields were found."}


def storage_info(path: str = ".") -> Dict[str, str]:
    try:
        usage = shutil.disk_usage(Path(path).resolve())
        gib = 1024 ** 3
        return {
            "Path": str(Path(path).resolve()),
            "Total": f"{usage.total / gib:.2f} GiB",
            "Used": f"{usage.used / gib:.2f} GiB",
            "Free": f"{usage.free / gib:.2f} GiB",
        }
    except OSError as exc:
        return {"Error": str(exc)}


def network_info() -> Dict[str, str]:
    tools = ("ping", "curl", "wget", "ip")
    return {
        tool: ("installed" if shutil.which(tool) else "not found")
        for tool in tools
    }


def format_section(title: str, values: Dict[str, str]) -> str:
    lines = [f"[{title}]"]
    lines.extend(f"{key}: {value}" for key, value in values.items())
    return "\n".join(lines)


def build_report() -> str:
    sections = [
        "Termux Toolkit - Diagnostic Report",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "Note: Review this report before sharing; it can contain device details.",
        "",
        format_section("Device", device_info()),
        "",
        format_section("CPU", cpu_info()),
        "",
        format_section("Memory", memory_info()),
        "",
        format_section("Storage", storage_info()),
        "",
        format_section("Network tools", network_info()),
    ]
    return "\n".join(sections) + "\n"


def print_menu() -> None:
    print(
        """
╔══════════════════════════════════╗
║          TERMUX TOOLKIT          ║
║        Read-only diagnostics     ║
╚══════════════════════════════════╝
1) Device information
2) CPU information
3) Memory information
4) Storage information
5) Network tools
6) Save diagnostic report
0) Exit
"""
    )


def interactive() -> int:
    actions = {
        "1": ("Device", device_info),
        "2": ("CPU", cpu_info),
        "3": ("Memory", memory_info),
        "4": ("Storage", storage_info),
        "5": ("Network tools", network_info),
    }
    while True:
        print_menu()
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            return 0
        if choice == "6":
            output = Path("device-report.txt")
            output.write_text(build_report(), encoding="utf-8")
            print(f"Report saved to: {output.resolve()}")
            continue
        if choice in actions:
            title, function = actions[choice]
            print("\n" + format_section(title, function()) + "\n")
        else:
            print("Invalid choice. Please select 0-6.\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only Android/Termux diagnostics.")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("device", help="show Android and device properties")
    subparsers.add_parser("cpu", help="show CPU information")
    subparsers.add_parser("memory", help="show memory information")
    storage_parser = subparsers.add_parser("storage", help="show storage usage")
    storage_parser.add_argument("--path", default=".", help="path to inspect (default: current directory)")
    subparsers.add_parser("network", help="check common network utilities")
    report_parser = subparsers.add_parser("report", help="save a diagnostic report")
    report_parser.add_argument("--output", default="device-report.txt", help="output filename")

    args = parser.parse_args()
    if not args.command:
        return interactive()

    commands = {
        "device": ("Device", device_info),
        "cpu": ("CPU", cpu_info),
        "memory": ("Memory", memory_info),
        "network": ("Network tools", network_info),
    }
    if args.command in commands:
        title, function = commands[args.command]
        print(format_section(title, function()))
    elif args.command == "storage":
        print(format_section("Storage", storage_info(args.path)))
    elif args.command == "report":
        output = Path(args.output).expanduser()
        output.write_text(build_report(), encoding="utf-8")
        print(f"Report saved to: {output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
