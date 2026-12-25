# Aviator Game Odds Dataset

The odds of an Aviator game round reaching a multiplier `x` are about `0.97 / x`: 48.5% for 2x, 19.4% for 5x, 9.7% for 10x and 0.97% for 100x.
This dataset gives the exact value for 2,000 multipliers from 1.01x to 1000x as CSV, with a 1,000,000-round simulation beside it and the script that builds both.

![Aviator game odds: bars of falling probability with simulated points above each one](assets/banner.webp)

Updated 25 December 2026. Python 3.8+, standard library only. 18+. Gambling is not a way to earn money and the house keeps an edge on every bet, so stake only what you can afford to lose and stop when it is no longer fun.

## What the table shows

| Target | Reach it | Go past it | 1 round in | Return, reach | Return, past | Simulated reach |
|---|---|---|---|---|---|---|
| 1.01x | 96.0396% | 95.0980% | 1.04 | 0.9700 | 0.9605 | 96.0388% |
| 1.50x | 64.6667% | 64.2384% | 1.55 | 0.9700 | 0.9636 | 64.6429% |
| 2x | 48.5000% | 48.2587% | 2.06 | 0.9700 | 0.9652 | 48.4328% |
| 3x | 32.3333% | 32.2259% | 3.09 | 0.9700 | 0.9668 | 32.3387% |
| 5x | 19.4000% | 19.3613% | 5.15 | 0.9700 | 0.9681 | 19.4091% |
| 10x | 9.7000% | 9.6903% | 10.31 | 0.9700 | 0.9690 | 9.7367% |
| 20x | 4.8500% | 4.8476% | 20.62 | 0.9700 | 0.9695 | 4.8675% |
| 50x | 1.9400% | 1.9396% | 51.55 | 0.9700 | 0.9698 | 1.9678% |
| 100x | 0.9700% | 0.9699% | 103.09 | 0.9700 | 0.9699 | 0.9897% |
| 500x | 0.1940% | 0.1940% | 515.46 | 0.9700 | 0.9700 | 0.2045% |
| 1000x | 0.0970% | 0.0970% | 1030.93 | 0.9700 | 0.9700 | 0.1030% |

"Reach it" counts rounds that end at the target or higher. "Go past it" counts rounds that end at least one hundredth higher, and that is the column for auto cash-out, because Aviator's in-game rules treat a round ending exactly on your auto cash-out as a loss. "Return" is the target multiplied by the probability, the average amount paid back per 1 staked.

3.9604% of rounds end at 1.00x. Exactly half of them reach 1.94x, which makes it the median multiplier.

## How the Aviator odds are calculated

A round's multiplier comes from a SHA-512 hash of one server seed and three client seeds. With `h` the first 13 hex digits of that hash read as an integer (0 to 2^52 - 1):

```text
multiplier = max(1.00, floor(0.97 / (1 - h / 2^52), to hundredths))
```

The 0.97 is the 97% return to player that the game's studio lists on [Spribe's Aviator page](https://spribe.co/games/aviator). Spribe does not publish the formula as text. It was matched against rounds of the official demo, and the [Aviator hash and multiplier walkthrough](https://labelgeneraltypify.github.io/provably-fair-guide/aviator-game-algorithm/?utm_source=github&utm_medium=readme&utm_campaign=LabelGeneralTypify) shows that check step by step. SHA-512 is defined in [NIST FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final).

Probabilities are counted over all 2^52 values of `h`, with no floating point in the count. Write the target in hundredths as `k` (250 for 2.50x) and let `N = 2^52`. For `k` above 100:

```text
floor(97 * N / (N - h)) >= k   exactly when   h >= N - 97 * N / k
values of h that qualify       =   floor(97 * N / k)
P(multiplier >= k / 100)       =   floor(97 * N / k) / N
P(multiplier >  k / 100)       =   floor(97 * N / (k + 1)) / N
```

So rounding down to hundredths costs nothing when you only need to reach the target. It matters once you need to go past it. The probability becomes about `0.97 / (x + 0.01)`, which takes almost a full point of return off a 1.01x target and next to nothing off 100x.

## Dataset files

The 2,000 points are dense where multipliers are low and wider higher up.

| Range | Step | Points |
|---|---|---|
| 1.01x to 10x | 0.01 | 900 |
| 10.05x to 30x | 0.05 | 400 |
| 30.10x to 50x | 0.10 | 200 |
| 50.25x to 100x | 0.25 | 200 |
| 101x to 200x | 1 | 100 |
| 202x to 500x | 2 | 150 |
| 510x to 1000x | 10 | 50 |

`data/aviator_odds.csv`

| Column | Meaning |
|---|---|
| `multiplier` | target `x` |
| `count_reach` | values of `h` out of 2^52 that give `x` or more |
| `p_reach` | `count_reach / 2^52`, 12 decimals |
| `count_above` | values of `h` that give more than `x` |
| `p_above` | `count_above / 2^52`, 12 decimals |
| `one_in` | `1 / p_reach` |
| `return_reach` | `x * p_reach` |
| `return_above` | `x * p_above` |

`data/simulation_comparison.csv`

| Column | Meaning |
|---|---|
| `multiplier` | target `x` |
| `p_exact` | same value as `p_reach` |
| `rounds_reached` | simulated rounds at `x` or more |
| `p_simulated` | `rounds_reached / 1,000,000` |
| `difference` | simulated minus exact |
| `z_score` | difference in standard errors |

Rebuild both files and run the tests:

```bash
python3 aviator_odds.py
python3 -m unittest discover -s tests
```

The script prints the table above followed by a summary. The tests check the boundary value of `h` for every one of the 2,000 points and confirm that both CSV files match a fresh run.

## Simulation check

The simulation makes 1,000,000 sets of seeds from the fixed seed `20261225`, hashes each with SHA-512 and applies the same multiplier function. Anyone who runs the script gets the same file.

```text
simulation: 1,000,000 rounds, seed 20261225
largest |z|: 2.915 at 358.00x; points with |z| > 1.96: 280
largest absolute difference: 0.0791 percentage points
```

280 of 2,000 points sit more than 1.96 standard errors from theory, all of them above it and all between 49.6x and 960x. Independent tests would leave about 5% outside that band, but these points are not independent. Every round that reaches 500x also counts for all the lower targets, so one lucky run of high rounds shifts a whole block of neighboring rows together.

The simulation also shows how noisy rare targets are. At 1000x, a million rounds produce only about a thousand hits.

## Using the data

This snippet looks up an auto cash-out at 2.50x and works out two short-run chances, treating rounds as independent.

```python
import csv

with open("data/aviator_odds.csv", newline="") as f:
    odds = {row["multiplier"]: row for row in csv.DictReader(f)}

p = float(odds["2.50"]["p_above"])   # auto cash-out at 2.50x
print(f"one round: {p:.4f}")
print(f"at least once in 5 rounds: {1 - (1 - p) ** 5:.4f}")
print(f"lost 5 times in a row: {(1 - p) ** 5:.4f}")
```

```text
one round: 0.3865
at least once in 5 rounds: 0.9131
lost 5 times in a row: 0.0869
```

For a target between grid points, call `count_reach(k)` or `count_reach(k + 1)` from `aviator_odds.py` with `k` in hundredths.

The odds describe the long-run share of rounds. They say nothing about the next one, and a streak of low multipliers does not make a high one due. No cash-out target improves the return. To see what that does to a bankroll under fixed targets or doubling stakes, try the [Aviator strategy simulator](https://labelgeneraltypify.github.io/provably-fair-guide/aviator-strategy/?utm_source=github&utm_medium=readme&utm_campaign=LabelGeneralTypify). To recompute a single round from its seeds, use the [Aviator algorithm code](https://github.com/LabelGeneralTypify/aviator-game-algorithm).

A game with a different return to player has different odds. Check the figure in the rules panel of the version in front of you before applying these tables.

## FAQ

### What are the odds of getting 2x in Aviator?

48.5% of rounds reach 2.00x. With auto cash-out set to exactly 2x the winning chance is 48.26%, since the round has to end at 2.01x or higher.

### How often does Aviator crash at 1.00x?

3.9604% of rounds, about 1 in 25.

### What are the odds of a 100x multiplier?

0.97%, or about 1 round in 103. That is an average, so several hundred rounds can pass without one.

### Which cash-out multiplier has the best odds?

Low targets win more often and pay less. Reaching any target returns about 0.97 per 1 staked, and with auto cash-out the lowest targets return slightly less than the rest.

### Can this dataset predict the next round?

No. The server seed is secret until the round is over, and the table only counts how often each result happens.

## License

The code and the CSV files are released under the [MIT License](LICENSE). The data is computed by the script in this repository. Aviator is a game by Spribe, and this is an independent project with no link to the company.
