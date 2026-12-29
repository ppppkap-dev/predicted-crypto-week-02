# Calm Tide Week

Conservative spot crypto trend bot for make.fun `predicted-crypto-week-02`,
trading paper funds on predicted.gg. Hourly EMA12/EMA26 trend filter on
BTC/ETH/SOL; long 8% of equity per coin only in an uptrend, otherwise flat;
rebalances only outside a 1% band. Orders tagged `mf1.<commit8>.<n>`.

Run: `CT_API_KEY=... RACE_COMMIT8=<8hex> python3 bot.py` (hourly).
`main.py` is the offline sandbox entrypoint copying `PREDICTED.json` to `/output/`.
