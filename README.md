# Markov Chain Market State Mapper

Labels each trading day as **U** (up), **N** (no trend) or **D** (down) from its open-to-close move against a band of ±x%, then counts day-to-day transitions to build a 3-state Markov chain and draws it.

Written for XAUUSD hourly data, but it accepts any price CSV.

## Use it
Open `index.html` in a browser and drop in a CSV (needs a time column and a close column). Choose a session (London, New York, Tokyo, full UTC day or custom hours) and the no-trend band. Everything runs locally in the browser; no data is uploaded.

## The maths
- Transition probabilities: P(i→j) = n_ij / Σ_j n_ij (maximum likelihood from counted pairs)
- Margin of error on each probability: 1.96·√(p(1−p)/n)
- Expected run length of a state: 1 / (1 − p_ii)
- Chi-square test of independence (df 4, 5% critical value 9.49): does today's state change tomorrow's odds?

## Script
`london_markov.py` does the same for a London-session chain from an hourly CSV (pandas needed).

## Known limits
A fixed % band mixes direction with volatility and drifts across eras, so pooled chi-square values can be inflated. A volatility-scaled band is the planned next step.
