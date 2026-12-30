"""Rapikan dashboard live folder New Dashboard.

Sumber: monitoring/grafana/dashboards/infra-baru/sumber-live/*.json
Hasil:  monitoring/grafana/dashboards/infra-baru/*.json
"""
from __future__ import print_function

import copy
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "grafana", "dashboards", "infra-baru"))
SRC = os.path.join(ROOT, "sumber-live")
MAP_PATH = os.path.join(ROOT, "label-dari-inventory.json")

FILE_BY_UID = {
    "lrt-infra-overview": "infra-01-overview.json",
    "lrt-infra-detail-server": "infra-02-detail-server.json",
    "lrt-infra-detail-server2": "infra-02-detail-server2.json",
    "lrt-infra-jaringan": "infra-03-jaringan.json",
    "lrt-infra-insiden-alert": "infra-04-insiden-alert.json",
    "lrt-infra-log-server": "infra-05-log-server.json",
    "lrt-infra-capacity-planning": "infra-06-capacity-planning.json",
    "lrt-infra-self-monitoring": "infra-09-self-monitoring.json",
}

TITLE_MAP = {
    "Server UP": "Server Online",
    "Server DOWN": "Server Offline",
    "Probe HTTP UP": "Probe HTTP Online",
    "Probe HTTP Gagal": "Probe HTTP Gagal",
    "Probe TCP/SSH UP": "Probe TCP/SSH Online",
    "Daftar Server DOWN & Probe Gagal": "Daftar Server Offline & Probe Gagal",
    "Target Scrape UP": "Target Scrape Online",
    "Target Scrape DOWN / Gagal": "Target Scrape Gagal",
    "Status Reload Config Prometheus": "Pembaruan Konfigurasi",
    "Status Uptime Kuma (Opsional — Aktif Setelah Auth /metrics Dikonfigurasi)": "Status Uptime Kuma",
    "Diagnostik Lanjutan TSDB, Discovery & Query Engine": "Kesehatan Internal Prometheus",
}

DESC_MAP = {
    "Status reload terakhir file konfigurasi Prometheus (1=OK, 0=GAGAL).": "Status pembaruan konfigurasi Prometheus terakhir.",
    "Panel opsional dari job uptime-kuma. Akan terisi otomatis setelah autentikasi endpoint /metrics Uptime Kuma dikonfigurasi di Prometheus.": "Status monitor Uptime Kuma. Kosong berarti belum ada data monitor.",
    "Jumlah target hasil service discovery per konfigurasi scrape (sumbu kiri) serta kegagalan compaction TSDB (sumbu kanan).": "Jumlah target yang ditemukan Prometheus dan kegagalan penyimpanan data.",
    "Durasi query engine PromQL p90/p99 per fase (sumbu kiri, detik) dan utilisasi CPU proses Prometheus (sumbu kanan, %).": "Lama pemrosesan dan pemakaian CPU Prometheus.",
    "Riwayat heartbeat ketersediaan probe HTTP & TCP per 5 menit (hijau = UP, merah = DOWN).": "Riwayat ketersediaan probe HTTP dan TCP per 5 menit. Hijau = online, merah = offline.",
    "Server yang pernah UP dalam 2 hari terakhir namun saat ini DOWN.": "Server yang sempat online dalam 2 hari terakhir, tetapi sekarang offline.",
    "Server yang pernah UP dalam 2 hari terakhir namun saat ini DOWN (anti false-DOWN).": "Server yang sempat online dalam 2 hari terakhir, tetapi sekarang offline.",
    "Server DOWN (hanya yang pernah UP dalam 2 hari terakhir) dan probe HTTP/TCP yang sedang gagal.": "Server offline yang sempat online dalam 2 hari terakhir, serta probe HTTP/TCP yang gagal.",
    "Menampilkan hanya server DOWN, service Linux mati, atau host dengan CPU/RAM/Disk > 85%. Kosong berarti semua sehat.": "Menampilkan hanya server offline, service Linux mati, atau host dengan CPU/RAM/Disk di atas 85%. Kosong berarti semua sehat.",
    "Hanya menampilkan server UP dengan P95 CPU < 20% DAN P95 RAM < 35% selama $lookback (diurutkan dari Total RAM terbesar untuk prioritas penghematan).": "Hanya menampilkan server online dengan P95 CPU di bawah 20% dan P95 RAM di bawah 35% selama $lookback.",
    "Jumlah server UP dengan P95 CPU < 20% dan P95 RAM < 35% selama $lookback (berpotensi realokasi resource).": "Jumlah server online dengan P95 CPU di bawah 20% dan P95 RAM di bawah 35% selama $lookback.",
}

COLUMN_RENAMES = {
    ("lrt-infra-overview", 7): {"Value": "Nilai", "masalah": "Masalah", "name": "Unit Service", "server_id": "Server"},
    ("lrt-infra-overview", 8): {
        "Value #A": "Status",
        "Value #B": "CPU %",
        "Value #C": "RAM %",
        "Value #D": "Disk %",
        "Value #E": "Uptime",
        "server_id": "Server",
    },
    ("lrt-infra-detail-server", 14): {
        "Value #A": "Kapasitas",
        "Value #B": "Terpakai",
        "Value #C": "Tersedia",
        "Value #D": "Disk %",
        "Value #E": "Inode %",
    },
    ("lrt-infra-detail-server", 17): {"Value": "Status", "name": "Service"},
    ("lrt-infra-detail-server", 18): {
        "Value #A": "CPU %",
        "Value #B": "RAM",
        "Value #C": "Proses",
        "Value #D": "Zombie",
        "groupname": "Grup Proses",
    },
    ("lrt-infra-detail-server2", 14): {
        "Value #A": "Kapasitas",
        "Value #B": "Terpakai",
        "Value #C": "Tersedia",
        "Value #D": "Disk %",
        "Value #E": "Inode %",
    },
    ("lrt-infra-detail-server2", 17): {"Value": "Status", "name": "Service"},
    ("lrt-infra-detail-server2", 18): {
        "Value #A": "CPU %",
        "Value #B": "RAM",
        "Value #C": "Proses",
        "Value #D": "Zombie",
        "Value #E": "Lainnya",
        "groupname": "Grup Proses",
    },
    ("lrt-infra-jaringan", 7): {
        "Value #A": "Status",
        "Value #B": "Latency",
        "Value #C": "HTTP Code",
        "Value #D": "TLS (hari)",
        "instance": "Target",
        "server_id": "Server",
    },
    ("lrt-infra-jaringan", 14): {
        "Value #A": "Status",
        "Value #B": "Latency",
        "Value #C": "Sisa TLS (hari)",
        "monitor_name": "Monitor",
        "monitor_type": "Jenis",
        "monitor_url": "URL",
    },
    ("lrt-infra-insiden-alert", 7): {"alertname": "Alert", "server_id": "Server", "severity": "Severity", "name": "Unit"},
    ("lrt-infra-insiden-alert", 8): {"name": "Service", "server_id": "Server"},
    ("lrt-infra-insiden-alert", 9): {"jenis": "Jenis", "server_id": "Server"},
    ("lrt-infra-insiden-alert", 12): {"Value": "Jumlah", "alertname": "Alert"},
    ("lrt-infra-capacity-planning", 7): {
        "Value #A": "Kapasitas",
        "Value #B": "Terpakai %",
        "Value #C": "Pertumbuhan GB/hari",
        "Value #D": "Sisa Hari",
        "server_id": "Server",
        "mountpoint": "Mountpoint",
    },
    ("lrt-infra-capacity-planning", 9): {
        "Value #A": "vCPU",
        "Value #B": "RAM",
        "Value #C": "CPU Rata-rata %",
        "Value #D": "CPU P95 %",
        "Value #E": "RAM P95 %",
        "Value #F": "Disk Maks %",
        "server_id": "Server",
    },
    ("lrt-infra-capacity-planning", 10): {
        "Value #A": "vCPU",
        "Value #B": "RAM",
        "Value #C": "CPU Rata-rata %",
        "Value #D": "CPU P95 %",
        "Value #E": "RAM Rata-rata %",
        "Value #F": "RAM P95 %",
        "server_id": "Server",
    },
    ("lrt-infra-capacity-planning", 15): {
        "Value #A": "Jumlah Server",
        "Value #B": "vCPU",
        "Value #C": "RAM",
        "Value #D": "CPU Rata-rata %",
        "Value #E": "RAM Rata-rata %",
        "Value #F": "Storage",
        "Value #G": "Storage Terpakai",
        "lokasi": "Lokasi",
    },
    ("lrt-infra-capacity-planning", 16): {
        "Value #A": "Jumlah Server",
        "Value #B": "vCPU",
        "Value #C": "RAM",
        "Value #D": "CPU Rata-rata %",
        "Value #E": "RAM Rata-rata %",
        "Value #F": "Storage",
        "Value #G": "Storage Terpakai",
        "application": "Aplikasi",
    },
    ("lrt-infra-self-monitoring", 7): {
        "Value #A": "Total",
        "Value #B": "Online",
        "Value #C": "Gagal",
        "Value #D": "Durasi Rata-rata",
        "Value #E": "Sampel",
        "job": "Job",
    },
    ("lrt-infra-self-monitoring", 8): {
        "Value #B": "Durasi Scrape",
        "instance": "Instance",
        "job": "Job",
        "server_id": "Server",
    },
}


def load_mapping():
    # Jangan membungkus query dashboard dengan label_replace.
    # Query panjang membuat panel Prometheus gagal dan metrik hilang.
    # Label application/lokasi dilengkapi di target Prometheus lewat skrip server.
    return []


def prom_escape(value):
    return value.replace("\\", "\\\\").replace('"', '\\"')


def enrich_expr(expr, mapping):
    if not expr or not mapping:
        return expr
    out = expr
    for item in mapping:
        ip = re.escape(item["ip"])
        app = prom_escape(item["application"])
        lok = prom_escape(item["lokasi"])
        out = 'label_replace((%s), "application", "%s", "host", "^%s$")' % (out, app, ip)
        out = 'label_replace((%s), "lokasi", "%s", "host", "^%s$")' % (out, lok, ip)
    return out


def walk_panels(panels):
    for panel in panels or []:
        yield panel
        for child in walk_panels(panel.get("panels")):
            yield child


def replace_display_status(obj):
    if isinstance(obj, dict):
        if obj.get("id") == "displayName" and obj.get("value") == "UP":
            obj["value"] = "Online"
        elif obj.get("id") == "displayName" and obj.get("value") == "DOWN":
            obj["value"] = "Offline"
        for value in obj.values():
            replace_display_status(value)
    elif isinstance(obj, list):
        for item in obj:
            replace_display_status(item)


def replace_status_text(obj):
    if isinstance(obj, dict):
        if obj.get("text") == "UP":
            obj["text"] = "Online"
        elif obj.get("text") == "DOWN":
            obj["text"] = "Offline"
        for value in obj.values():
            replace_status_text(value)
    elif isinstance(obj, list):
        for item in obj:
            replace_status_text(item)


def tidy_title(text):
    if not text:
        return text
    if text in TITLE_MAP:
        return TITLE_MAP[text]
    text = text.replace(" UP", " Online").replace(" DOWN", " Offline")
    return text


def tidy_description(text):
    if not text:
        return text
    if text in DESC_MAP:
        return DESC_MAP[text]
    lowered = text.lower()
    if "/etc/" in text or "file konfigurasi" in lowered or "/metrics" in text:
        return "Informasi kesehatan untuk operator."
    return text


def ensure_override_width(panel, field_name, width):
    fc = panel.setdefault("fieldConfig", {"defaults": {}, "overrides": []})
    overrides = fc.setdefault("overrides", [])
    for item in overrides:
        matcher = item.get("matcher") or {}
        if matcher.get("id") == "byName" and matcher.get("options") == field_name:
            props = item.setdefault("properties", [])
            for prop in props:
                if prop.get("id") == "custom.width":
                    prop["value"] = width
                    return
            props.append({"id": "custom.width", "value": width})
            return
    overrides.append({
        "matcher": {"id": "byName", "options": field_name},
        "properties": [{"id": "custom.width", "value": width}],
    })


def rename_columns(panel, uid):
    key = (uid, panel.get("id"))
    renames = COLUMN_RENAMES.get(key)
    if not renames:
        return
    for transform in panel.get("transformations") or []:
        if transform.get("id") != "organize":
            continue
        options = transform.setdefault("options", {})
        rename = options.setdefault("renameByName", {})
        rename.update(renames)
        for override in (panel.get("fieldConfig") or {}).get("overrides") or []:
            matcher = override.get("matcher") or {}
            if matcher.get("id") == "byName" and matcher.get("options") in renames:
                matcher["options"] = renames[matcher["options"]]
        index = options.get("indexByName") or {}
        new_index = {}
        for name, pos in index.items():
            new_index[renames.get(name, name)] = pos
        if new_index:
            options["indexByName"] = new_index


def tidy_panel(panel, uid, mapping):
    if panel.get("title"):
        panel["title"] = tidy_title(panel["title"])
    if panel.get("description"):
        panel["description"] = tidy_description(panel["description"])

    options = panel.setdefault("options", {})
    if panel.get("type") == "stat":
        legend = ""
        targets = panel.get("targets") or []
        if targets:
            legend = targets[0].get("legendFormat") or ""
        defaults = panel.setdefault("fieldConfig", {}).setdefault("defaults", {})
        if legend and "{{" not in legend and legend not in ("UP", "DOWN"):
            defaults["displayName"] = legend
        if options.get("textMode") == "value_and_name":
            options["textMode"] = "value"
        # textMode name menampilkan nama series. displayName judul akan menutup IP atau kernel.
        if options.get("textMode") != "name":
            display = defaults.get("displayName") or ""
            if (not display) or ("{{" in display):
                defaults["displayName"] = panel.get("title") or display
        elif defaults.get("displayName") == panel.get("title"):
            defaults.pop("displayName", None)

    if panel.get("type") in ("table", "bargauge"):
        ensure_override_width(panel, "Server", 320)
        ensure_override_width(panel, "server_id", 320)
        ensure_override_width(panel, "Aplikasi", 180)
        ensure_override_width(panel, "application", 180)

    if panel.get("type") == "bargauge":
        options["minVizWidth"] = 72
        options["namePlacement"] = "left"

    rename_columns(panel, uid)

    for target in panel.get("targets") or []:
        expr = target.get("expr")
        if not expr:
            continue
        datasource = (target.get("datasource") or {}).get("type")
        if datasource == "prometheus" or (expr and not expr.startswith("{") and "count_over_time" not in expr and "bytes_over_time" not in expr):
            if "label_values" not in expr:
                target["expr"] = enrich_expr(expr, mapping)
        legend = target.get("legendFormat")
        if legend in ("UP", "DOWN"):
            target["legendFormat"] = "Online" if legend == "UP" else "Offline"
        if legend and "{{host}}" in legend:
            target["legendFormat"] = "{{instance}}"
    if panel.get("id") == 24 and panel.get("title") == "IP Address":
        for target in panel.get("targets") or []:
            target["expr"] = 'max by (instance) (up{job=~"node|windows", server_id="$server"})'
            target["legendFormat"] = "{{instance}}"
        panel.setdefault("fieldConfig", {}).setdefault("defaults", {}).pop("displayName", None)
        panel.setdefault("options", {})["textMode"] = "name"
    replace_display_status(panel)


def tidy_infra03(dash):
    for panel in walk_panels(dash.get("panels")):
        if panel.get("id") == 8:
            panel["type"] = "text"
            panel["title"] = "Heartbeat Ketersediaan Probe (HTTP & TCP)"
            panel["description"] = "Ditampilkan saat belum ada target probe HTTP atau TCP."
            panel["targets"] = []
            panel["options"] = {
                "mode": "markdown",
                "content": "Belum ada target probe HTTP/TCP yang terdaftar.\n\nTidak ada data heartbeat karena target probe belum ada.",
            }
            panel.pop("fieldConfig", None)
        if panel.get("id") == 7:
            panel.setdefault("fieldConfig", {}).setdefault("defaults", {})["noValue"] = "Belum ada target probe terdaftar"
        if panel.get("id") == 12:
            panel.setdefault("fieldConfig", {}).setdefault("defaults", {})["noValue"] = "Belum ada data latency probe"
            for target in panel.get("targets") or []:
                target["range"] = True
                target["instant"] = False
        if panel.get("id") == 14:
            panel.setdefault("fieldConfig", {}).setdefault("defaults", {})["noValue"] = "Belum ada data monitor Uptime Kuma"
        if panel.get("type") == "row" and panel.get("title"):
            panel["title"] = tidy_title(panel["title"])


def tidy_infra04(dash):
    panels = dash.get("panels") or []
    for panel in walk_panels(panels):
        if panel.get("type") != "state-timeline":
            continue
        panel["gridPos"] = {"h": 16, "w": 24, "x": 0, "y": panel.get("gridPos", {}).get("y", 27)}
        options = panel.setdefault("options", {})
        options["rowHeight"] = 0.9
        options["showValue"] = "never"
        options["alignValue"] = "left"
        panel["maxDataPoints"] = 80
        for target in panel.get("targets") or []:
            target["legendFormat"] = "{{alertname}} · {{server_id}}"
    # Timeline memakai lebar penuh. Panel di bawahnya digeser agar tidak bertumpuk.
    for panel in panels:
        pos = panel.setdefault("gridPos", {})
        if panel.get("id") == 12:
            pos.update({"h": 8, "w": 24, "x": 0, "y": 43})
        elif panel.get("id") == 104:
            pos.update({"h": 1, "w": 24, "x": 0, "y": 51})
        elif panel.get("id") == 13:
            pos.update({"h": 10, "w": 24, "x": 0, "y": 52})


def tidy_infra05(dash):
    for var in (dash.get("templating") or {}).get("list") or []:
        if var.get("name") == "search":
            var["current"] = {"selected": True, "text": ".*", "value": ".*"}
            var["query"] = ".*"
            var["options"] = [{"selected": True, "text": ".*", "value": ".*"}]
            var["label"] = "Cari Teks"
        if var.get("name") == "server":
            var["query"] = 'label_values({job=~".+"}, server_id)'
            var["definition"] = 'label_values({job=~".+"}, server_id)'
    for panel in walk_panels(dash.get("panels")):
        if panel.get("type") == "stat":
            panel.setdefault("options", {})["textMode"] = "value"


def tidy_infra09(dash):
    dash["description"] = "Kesehatan stack pemantauan: target gagal, scrape, alert, dan volume log."
    kept = []
    for panel in dash.get("panels") or []:
        title = panel.get("title") or ""
        if panel.get("type") == "row" and "Diagnostik" in title:
            continue
        if panel.get("id") in (15, 16):
            continue
        if panel.get("panels"):
            panel["panels"] = [child for child in panel["panels"] if child.get("id") not in (15, 16)]
        kept.append(panel)
    dash["panels"] = kept
    for panel in walk_panels(dash.get("panels")):
        if panel.get("id") == 1:
            panel["title"] = "Pembaruan Konfigurasi"
            panel["description"] = "Status pembaruan konfigurasi Prometheus terakhir."
        if panel.get("id") == 8:
            panel["title"] = "Daftar Target Scrape Gagal"
            panel["description"] = "Target yang saat ini gagal dipantau."


def tidy_dashboard(dash, mapping):
    uid = dash.get("uid")
    dash["description"] = dash.get("description") or ""
    if uid == "lrt-infra-self-monitoring":
        tidy_infra09(dash)
    for panel in walk_panels(dash.get("panels")):
        tidy_panel(panel, uid, mapping)
        replace_status_text(panel.get("fieldConfig"))
    if uid == "lrt-infra-jaringan":
        tidy_infra03(dash)
    if uid == "lrt-infra-insiden-alert":
        tidy_infra04(dash)
    if uid == "lrt-infra-log-server":
        tidy_infra05(dash)
    for link in dash.get("links") or []:
        if link.get("title"):
            link["title"] = tidy_title(link["title"])
    return dash


def main():
    mapping = load_mapping()
    for name in sorted(os.listdir(SRC)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(SRC, name), encoding="utf-8") as fh:
            dash = json.load(fh)
        tidy_dashboard(dash, mapping)
        out_name = FILE_BY_UID.get(dash.get("uid"))
        if not out_name:
            raise SystemExit("UID tidak dikenal: %s" % dash.get("uid"))
        out_path = os.path.join(ROOT, out_name)
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(dash, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        print("wrote", out_name, "uid", dash.get("uid"))


if __name__ == "__main__":
    main()
