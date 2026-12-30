"""Lengkapi label application dan lokasi pada target Prometheus lokal.

Jalankan di server pantauan. Default hanya menampilkan rencana perubahan.
Pakai --apply untuk menulis file. File target lokal tidak masuk Git.

Contoh:
  python3 lengkapi-label-prometheus.py
  python3 lengkapi-label-prometheus.py --apply
  curl -X POST http://127.0.0.1:9091/-/reload
"""
from __future__ import print_function

import argparse
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MAP_PATH = os.path.join(ROOT, "grafana", "dashboards", "infra-baru", "label-dari-inventory.json")
TARGET_DIR = os.path.join(ROOT, "prometheus", "targets")
FILES = ("nodes.yml", "windows.yml", "process.yml", "http.yml", "tcp.yml")


def load_mapping():
    with open(MAP_PATH, encoding="utf-8") as fh:
        data = json.load(fh)
    by_ip = {}
    for item in data.get("cocok") or []:
        by_ip[item["ip"]] = item
    return by_ip


def target_ip(line):
    match = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})", line)
    return match.group(1) if match else None


def yaml_quote(value):
    if re.match(r"^[A-Za-z0-9_.:/@+-]+$", value or ""):
        return value
    return json.dumps(value)


def process_file(path, mapping, apply_changes):
    with open(path, encoding="utf-8") as fh:
        lines = fh.readlines()
    changed = 0
    current_ip = None
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("- targets:") or stripped.startswith("-"):
            ip = target_ip(stripped)
            if ip:
                current_ip = ip
        if current_ip in mapping and stripped.startswith("application:"):
            new = "    application: %s\n" % yaml_quote(mapping[current_ip]["application"])
            if line != new and "unknown" in line:
                print("%s %s application -> %s" % (os.path.basename(path), current_ip, mapping[current_ip]["application"]))
                changed += 1
                line = new if apply_changes else line
        elif current_ip in mapping and stripped.startswith("lokasi:"):
            new = "    lokasi: %s\n" % yaml_quote(mapping[current_ip]["lokasi"])
            if line != new and "unknown" in line:
                print("%s %s lokasi -> %s" % (os.path.basename(path), current_ip, mapping[current_ip]["lokasi"]))
                changed += 1
                line = new if apply_changes else line
        out.append(line)
        i += 1
    if apply_changes and changed:
        with open(path, "w", encoding="utf-8") as fh:
            fh.writelines(out)
    return changed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--targets", default=TARGET_DIR)
    args = parser.parse_args()
    mapping = load_mapping()
    total = 0
    for name in FILES:
        path = os.path.join(args.targets, name)
        if not os.path.isfile(path):
            print("lewati, file tidak ada:", path)
            continue
        total += process_file(path, mapping, args.apply)
    if total == 0:
        print("Tidak ada label unknown yang cocok untuk diubah.")
    elif not args.apply:
        print("Dry-run selesai. Jalankan ulang dengan --apply untuk menulis file, lalu reload Prometheus.")
    else:
        print("Label ditulis. Reload Prometheus agar dashboard membaca label baru.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
