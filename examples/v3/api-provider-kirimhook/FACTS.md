# FACTS.md — KirimHook API

## 1. Entity & Positioning
- Nama resmi: KirimHook (PT Kirim Jalur Data)
- Deskripsi 1 kalimat: API provider pengiriman OTP WhatsApp, SMS transaksional, dan webhook replay di region Jakarta (ap-southeast-3) untuk tim engineering di Indonesia.
- Wilayah layanan: Indonesia & Asia Tenggara (IDR, Bahasa Indonesia & English docs)
- Kontak resmi: eng@kirimhook.example

## 2. Verified Metrics & Pricing
- Pay-as-you-go WhatsApp Utility: Rp120/pesan (tanpa biaya langganan bulanan)
- Pay-as-you-go SMS Transaksional: Rp240/pesan
- Paket Growth: Rp490.000/bulan (termasuk kuota 5.000 pesan/bulan, rate limit 200 req/detik, retensi log webhook 30 hari)
- Kredit sandbox gratis: 1.000 pesan uji coba tanpa kartu kredit
- Latensi median / p95 terukur: 42 ms p95 dari region Jakarta ap-southeast-3 (diukur 1–30 November 2026, sumber: https://status.kirimhook.example/latency-2026-11)

## 3. Real Features vs Not Built Yet
### Sudah berjalan hari ini
- REST API terpadu untuk WhatsApp Utility, SMS OTP, dan Webhook Replay
- SDK resmi: Node.js, Python, dan Go
- Integrasi webhook siap pakai: Midtrans dan Xendit (verifikasi tanda tangan HMAC-SHA256)
- Idempotency key bawaan untuk mencegah pengiriman OTP ganda saat retry

### Belum ada (JANGAN ditulis sebagai fitur)
- Voice call OTP (panggilan suara otomatis)
- Region Eropa (eu-central-1)

## 4. Explicitly Absent (NOT YET AVAILABLE)
- client_logos: none
- certifications: none
- uptime_sla: none
- additional_testimonials: none

## 5. Forbidden Claims (DO NOT SAY)
- "99.999% uptime"
- "tercepat di Asia"
- "keamanan setara bank"
