# 03 · kW, kVA and the power factor

## What I had forgotten

I learned the power triangle at university, but I had forgotten why it matters in
practice.

## The question that brought it back

"Why does a UPS have two ratings, 40 kVA and 36 kW?"

## What I understand now

kW is the real work. kVA is what the cables and the UPS must carry. At a power factor of
0.9, 34 kW is 37.8 kVA: fine. At 0.8 it is 42.5 kVA: too much for a 40 kVA UPS, even though
34 kW is below 36 kW. Same load, different answer.

## Where it lives in the code

`power.ups_path_check()` works out both loadings and says which rating runs out first.

## How I checked it

`dcops power --load 34 --pf 0.8` fails, `--pf 0.9` passes. The test
`test_low_power_factor_makes_kva_the_limit` keeps it that way.

> 💬 **Rubaiya's note:** kW is the beer, kvar is the foam, kVA is the glass. I will never forget it now.
