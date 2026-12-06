# SPEC.md — BTC Race v2 (PREP, 6 Des 2026)

> STATUS: **GATE GAGAL — BELUM SIAP SUBMIT.** 10 varian diuji (A–K), tidak satu pun
> lolos gate v2. Repo ini = hasil riset + spec + implementasi referensi kandidat
> terbaik (A), supaya koordinator race berikutnya tidak mulai dari nol.
> JANGAN submit bot ini apa adanya ke race mana pun.

## 1. Lomba (dari RULES.txt kit btc-race-24h-20261201-1800)
- Aset: CBBTC (Coinbase Wrapped BTC) vs USDC, pool Orca Whirlpool, bar 1 menit.
- Modal: **$1.000 USDC**. Long only, 1 posisi, maks 100% equity, maks 16 order/reply.
- Biaya round trip ~26 bps: fee 4 bps + slip 2 bps + impact `1 + a/D` (D ≈ 1.382.155 USDC).
- Fill: order diputuskan di close bar t, terisi di open bar t+1. Sisa posisi dijual
  di close terakhir. Order terakhir ditolak (after_end).
- Dev gate: net PnL > 0 di dev window (1.440 bar) — kalau tidak lolos, tidak race.
- Rank: net PnL jendela race 24 jam (mulai 15 mnt setelah deadline); seri -> maxDD terkecil.
- Protokol: `agent-fun/bars-replay/v1`, NDJSON stdin/stdout, Python 3.13 stdlib only,
  deterministik (2 run log identik), think budget 1.800 dtk, tanpa jam dinding/random.
- Hadiah race 1 Des: top 50 (1st $20). Garis top-50: **+$16,30**. Pemenang:
  masboykece "Breakout Rider" +$37,89, 2 trade.

## 2. Gate v2 (untuk koordinator race berikutnya)
- PnL >= **+$32,60** (2x garis hadiah) di jendela waktu YANG SAMA dengan race live
  (jam + durasi sama) DAN positif + konsisten di >= 2 jendela 24 jam lain.
- Lapor: jumlah trade, win rate, maxDD, skenario terburuk (1 trade terbaik gagal = ?).
- Proyeksi trade >= 2x minimum (race 4H: 40 trade; race 24H: tidak ada minimum
  trade di RULES — tapi jangan andalkan 1-2 trade).

## 3. Kandidat terbaik (A) — spesifikasi
- Keluarga: breakout-catcher (Donchian + trailing), BUKAN scalping.
- Entry: close > max high 60 bar sebelumnya x 1,0005 (buffer 0,05%). Beli 100% kas.
- Exit: trailing 1,2% dari peak (high tertinggi sejak entry), aktif setelah gain
  >= +1,5% (arm); stop-loss -1,5% dari harga entry.
- Batas: maks 3 entry per race, cooldown 30 bar antar entry. Tanpa filter EMA.
- Hasil: W0 -$6,00 (3 trade, 33% win, maxDD 4,19%, worst-1-fail -$34,33);
  W1 -$57,21; W2 -$19,29; Wdev +$28,09. B&H tiap jendela: -$123,67 / -$44,49 /
  -$110,13 / +$28,67. (Detail: backtest-results.md)
- Verifikasi: driver lokal repo/main.py di W0 = -$6,00, 3 trade, maxDD 4,19% —
  IDENTIK dengan backtest, deterministik 2 run. (Bug fill-price diperbaiki:
  SL/trailing wajib dari harga FILL, bukan close keputusan — lihat
  backtest-results.md.)
- Ide agy juga diuji (L1 SL 0,65% maks 5 entry; L2 time-stop 45 bar): kalah di
  semua jendela turun (-$22..-$43), menang cuma di Wdev (+$30/+36).

## 4. Kenapa gagal — pelajaran buat ronde berikut
1. Rezim: 3 jendela validasi semuanya crash (-12,38% / -4,47% / -11,09%). Long-only
   breakout kalah 2:1 — tiap pecundang -$17..-$33, pemenang +$19..+$39.
2. Pantulan besar ada (+7,56% / +6,27% / +9,24%) tapi entry habis duluan di
   pantulan kecil yang gagal. Entry limit 2-4 terlalu cepat habis.
3. Trailing sempit (0,8-2%) keluar di noise; trailing lebar (3%) bikin rugi
   per trade makin besar (-$26..-$41). Tidak ada sweet spot di keluarga ini.
4. Dev window naik (+2,87%) menipu: SEMUA kandidat menang di dev tapi kalah di
   live — ini persis pola v1. Jangan pernah nilai bot dari jendela beda rezim.

## 5. Yang dicoba berikutnya (hipotesis, belum teruji)
- (H1) Entry HANYA setelah drop dalam + konfirmasi kuat (2 close hijau berurutan
  setelah low 240 bar), 1 entry saja, trailing 3-4% — kejar pantulan besar saja.
- (H2) Bot "tahan kas": default tidak trade; masuk hanya kalau tren 240 bar
  naik (close > EMA-240) — di crash window bot diam (PnL $0, gagal dev gate
  tapi tidak rugi; di race naik ikut).
- (H3) Validasi ulang keluarga A di jendela NAIK/SIDEWAYS dulu — kalau di sana
  pun tidak tembus +$32,60, buang keluarga ini sepenuhnya.
- (H4) Bollinger mean-reversion (M1, dari FreeLLMAPI): SUDAH diuji — W0 -$13,07,
  W1 +$1,09, W2 -$34,37, Wdev -$8,89. Rugi/trade kecil tapi tetap gagal gate.
  Varian: exit lebih lambat (tahan sampai +2 ATR) atau entry cuma setelah
  lower-band touch 2x.
- (H5) Base breakout (M2, dari FreeLLMAPI): SUDAH diuji — 0 trade di semua
  jendela (base 60 mnt range <=1,5% tidak pernah terbentuk saat crash).
  Longgarkan ke range <=2,5% / base 30 mnt kalau mau coba lagi.

## 6. Aturan main (warisan fail_trading.json)
- Backtest vs buy-and-hold dulu; kalau kalah dari hold, jangan submit.
- Jangan submit strategi yang dev PnL-nya negatif.
- Jangan andalkan 1-2 trade; hitung skenario terburuk.
- Simulasikan di jendela WAKTU YANG SAMA dengan race live.
- Kode final ditulis koordinator di sesinya sendiri; crew cuma kasih ide/review
  (task file SPEC-ONLY, tanpa isi file).

## 7. Data
- W0/W1/W2: Binance public (data-api.binance.vision) BTCUSDT 1m, 1.440 bar.
  W0 = 2 Des 18:15 UTC -> 3 Des 18:15 UTC (jendela live race 1 Des).
- Wdev: kit CBBTC asli (Orca), 30 Nov 18:00 -> 1 Des 18:00 UTC.
- Proxy BTCUSDT vs CBBTC: harga spot vs pool bisa beda tipis; angka untuk
  validasi strategi, bukan janji PnL live.
