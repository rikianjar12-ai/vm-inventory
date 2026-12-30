# Dashboard live folder New Dashboard

Folder Grafana: `New Dashboard`  
UID folder: `ag8pra7g1g268d`  
URL: http://192.168.38.11:3001/dashboards/f/ag8pra7g1g268d/

File `infra-*.json` adalah dashboard yang sudah dirapikan.  
`sumber-live/` menyimpan ekspor asli sebelum dirapikan.  
`folder-new-dashboard.json` mencatat UID folder dan 8 dashboard.

Dashboard ini bukan provisioning folder `LRT Jabodebek`. Jangan menimpa `monitoring/grafana/dashboards/*.json`.

Query dashboard tidak mengubah label Prometheus. Nama aplikasi dan lokasi yang masih `unknown` baru tampil benar setelah label target scrape dilengkapi.

## Pasang ulang di Grafana

1. Buka Grafana di http://192.168.38.11:3001
2. Import setiap file `infra-*.json` ke folder **New Dashboard**
3. Centang overwrite dashboard dengan UID yang sama
4. Jangan buat folder baru

## Lengkapi label unknown di Prometheus

Label `application` dan `lokasi` masih `unknown` di target scrape.  
32 IP sudah dicocokkan ke inventory di `label-dari-inventory.json`.  
Pencarian di inventory produksi pada 30 Desember 2026 memastikan 2 IP tetap unknown karena tidak ada di daftar: `10.45.100.81` dan `172.16.24.52`.

Di server pantauan, folder `monitoring`:

```bash
python3 scripts/lengkapi-label-prometheus.py
python3 scripts/lengkapi-label-prometheus.py --apply
curl -X POST http://127.0.0.1:9091/-/reload
```

Jangan commit `prometheus/targets/nodes.yml` dan file target lokal lain. File itu diabaikan Git.
