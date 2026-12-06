#!/usr/bin/env python3
"""BTC Race v2 — kandidat A: breakout-catcher (Donchian-60 + trailing stop).

STATUS: PREP — GATE GAGAL (backtest W0 live 1 Des: -$6,00, gate +$32,60).
JANGAN submit bot ini apa adanya. Lihat SPEC.md.

Strategi (ditulis fresh dari SPEC.md, bukan dari bot v1):
- Entry: close menembus high 60 bar sebelumnya + buffer 0,05% -> beli 100% kas.
- Exit: trailing 1,2% dari peak (high tertinggi sejak entry), aktif setelah
  gain >= +1,5% dari harga entry; stop-loss -1,5% dari harga entry.
- Batas: maks 3 entry per race, cooldown 30 bar antar entry.

Protokol agent-fun/bars-replay/v1 via shim kit (vendor/makefun_bars.py).
Python 3.13 stdlib only, deterministik: tanpa jam dinding, tanpa random,
tanpa baca environment. Semua harga dalam raw int (price_scale dari hello).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"

# Parameter kandidat A (basis poin; 10_000 bps = 100%).
LOOKBACK = 60          # Donchian: high N bar sebelumnya
BUFFER_BPS = 5         # +0,05% di atas high
TRAIL_BPS = 120        # trailing 1,2% dari peak
ARM_BPS = 150          # trailing aktif setelah gain +1,5%
STOP_BPS = 150         # stop-loss -1,5% dari entry
MAX_ENTRIES = 3
COOLDOWN_BARS = 30
MAX_SLIPPAGE_BPS = 50  # batas slip per order (RULES: 0..10_000)

BPS = 10_000


class Bot:
    def __init__(self):
        self.closes = []       # close raw int per bar (riwayat)
        self.highs = []        # high raw int per bar
        self.entries = 0
        self.cooldown_until = -1
        self.entry_px = 0      # harga FILL buy (dari batch fills), bukan close keputusan
        self.peak = 0          # high tertinggi sejak entry
        self.pending_buy = False   # buy diputuskan, tunggu konfirmasi fill
        self.pending_sell = False  # sell diputuskan, tunggu konfirmasi fill

    def on_batch(self, state, batch):
        if state.warming_up:
            return []
        # 1) Proses fills dari batch ini (order batch sebelumnya).
        for fill in batch.get("fills", []):
            if fill.get("status") != "filled":
                if fill.get("side") == "buy" and self.pending_buy:
                    self.pending_buy = False
                    self.entry_px = 0
                    self.peak = 0
                    self.entries -= 1
                    self.cooldown_until = -1
                elif fill.get("side") == "sell":
                    self.pending_sell = False
                continue
            if fill.get("side") == "buy" and self.pending_buy:
                self.pending_buy = False
                self.entry_px = int(fill["price"])
                self.peak = self.entry_px
            elif fill.get("side") == "sell" and self.pending_sell:
                self.pending_sell = False
                self.entry_px = 0
                self.peak = 0
        if self.pending_buy or self.pending_sell:
            return []
        bar = state.latest.get(SYMBOL)
        if bar is None:
            return []
        close = int(bar["c"])
        high = int(bar["h"])
        holding = state.positions.get(SYMBOL)
        self.closes.append(close)
        self.highs.append(high)

        if holding is not None and holding.qty > 0:
            if self.entry_px == 0:
                # Posisi ada tapi harga fill belum tercatat (seharusnya tidak
                # terjadi karena fills diproses dulu): pakai close sebagai
                # fallback konservatif.
                self.entry_px = close
                self.peak = high
            self.peak = max(self.peak, high)
            gain_bps = (close - self.entry_px) * BPS // self.entry_px
            trail_px = self.peak * (BPS - TRAIL_BPS) // BPS
            stop_px = self.entry_px * (BPS - STOP_BPS) // BPS
            if (gain_bps >= ARM_BPS and close <= trail_px) or close <= stop_px:
                self.pending_sell = True
                return [{"side": "sell", "symbol": SYMBOL,
                         "qty": str(holding.qty),
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
            return []

        # Flat: cek sinyal entry (butuh 60 bar riwayat SEBELUM bar ini).
        if len(self.closes) - 1 >= LOOKBACK and self.entries < MAX_ENTRIES \
                and state.seq >= self.cooldown_until:
            don_high = max(self.highs[-LOOKBACK - 1:-1])
            if close * BPS > don_high * (BPS + BUFFER_BPS):
                self.entries += 1
                self.cooldown_until = state.seq + COOLDOWN_BARS
                self.pending_buy = True
                notional = state.cash  # 100% kas
                if notional <= 0:
                    self.pending_buy = False
                    self.entries -= 1
                    return []
                return [{"side": "buy", "symbol": SYMBOL,
                         "notional_quote_units": str(notional),
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []


def main():
    bot = Bot()
    makefun_bars.run(bot.on_batch)


if __name__ == "__main__":
    main()
