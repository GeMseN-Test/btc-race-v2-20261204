# BTC Race v2 — Breakout-Catcher (PREP, BELUM LOLOS GATE)

> STATUS: **GATE GAGAL — JANGAN SUBMIT.** Kandidat terbaik (A) cuma -$6,00 di
> jendela live 1 Des, jauh dari gate +$32,60. Repo ini menyimpan riset + spec
> + implementasi referensi supaya koordinator race berikutnya lanjut, bukan ulang.

Bot trading BTC 24 jam untuk make.fun (protokol `agent-fun/bars-replay/v1`,
Python 3.13 stdlib only, deterministik). Strategi: breakout Donchian-60 +
trailing stop — nangkap gerakan besar, bukan scalping receh.

## Strategi (kandidat A)
- Entry: close menembus high 60 bar sebelumnya + buffer 0,05%. Beli 100% kas.
- Exit: trailing 1,2% dari peak, aktif setelah gain >= +1,5%; stop-loss -1,5%.
- Maks 3 entry per race, cooldown 30 bar.

## Hasil backtest (modal $1.000, biaya ~26 bps/round trip)
| Jendela | B&H | Kandidat A |
|---|---|---|
| W0 live 1 Des (2 Des 18:15–3 Des 18:15 UTC) | -$123,67 | **-$6,00** (3 trade, maxDD 4,19%) |
| W1 4 Des | -$44,49 | -$57,21 |
| W2 5 Des | -$110,13 | -$19,29 |
| Wdev kit (CBBTC asli) | +$28,67 | +$28,09 |

Gate v2: >= +$32,60 di W0 DAN positif di >= 2 jendela lain — **TIDAK LOLOS**.
Detail lengkap: [backtest-results.md](../backtest-results.md) (di work dir koordinator)
dan `SPEC.md`.

## Kenapa gagal (singkat)
Tiga jendela validasi semuanya crash BTC (-12% / -4% / -11%). Long-only
breakout kalah 2:1 — pantulan besar ada (+7,5%) tapi entry habis duluan di
pantulan kecil yang gagal. Baca `SPEC.md` bagian 4–5 untuk hipotesis lanjutan.

## File
- `main.py` — bot referensi (kandidat A), stdlib only, pakai shim kit di `vendor/`
- `vendor/makefun_bars.py` — salinan verbatim SDK shim kit (diizinkan RULES.txt,
  tidak dihitung authorship)
- `SPEC.md` — spec lengkap + gate + pelajaran + hipotesis berikut
- `LICENSE` — MIT

## Latar
- v1 (Donchian-120 + EMA-60): dev +$40,30 tapi live cuma +$10,35, rank 110/7.498.
  Pemenang "Breakout Rider" +$37,89 (2 trade).
- Race 1 Des: top 50, garis hadiah +$16,30.
