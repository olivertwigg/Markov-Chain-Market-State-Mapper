"""Simplest possible daily Markov chain for XAUUSD, using LONDON session days.

Step 1: for each London session day, measure open-to-close move (%).
Step 2: label the day U / N / D using a fixed band X.
Step 3: write the labels as one chain, e.g. UNNNDDDUU...
Step 4: count every pair of consecutive days and turn the counts into probabilities.
"""
import sys
import pandas as pd

X = 0.5            # no-trend band in % (U if move > +X, D if move < -X, else N)
START_HOUR = 8     # London local time: the 08:00 bar gives the session open
END_HOUR = 16      # London local time: the bar starting 16:00 gives the close (17:00)
STATES = ["U", "N", "D"]


def london_days(path):
    df = pd.read_csv(path, parse_dates=["time"], index_col="time").sort_index()
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    df.index = df.index.tz_convert("Europe/London")            # handles summer/winter time
    session = df[(df.index.hour >= START_HOUR) & (df.index.hour <= END_HOUR) & (df.index.dayofweek < 5)]
    g = session.groupby(session.index.date)
    days = pd.DataFrame({"open": g["open"].first(), "close": g["close"].last(), "bars": g.size()})
    full = END_HOUR - START_HOUR + 1
    dropped = int((days["bars"] != full).sum())
    days = days[days["bars"] == full].copy()                   # keep complete sessions only
    days["move"] = (days["close"] / days["open"] - 1) * 100
    return days, dropped


def label(move):
    if move > X:
        return "U"
    if move < -X:
        return "D"
    return "N"


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "xauusd_h1_3y.csv"
    days, dropped = london_days(path)
    chain = "".join(label(m) for m in days["move"])
    open("chain.txt", "w").write(chain)

    print(f"{len(days)} London session days ({days.index[0]} to {days.index[-1]}), {dropped} incomplete days dropped")
    print(f"Typical |move|: median {days['move'].abs().median():.2f}%, std {days['move'].std():.2f}%")
    print(f"\nChain (first 80 days):\n{chain[:80]}")

    # Count every consecutive pair: today -> tomorrow
    counts = pd.DataFrame(0, index=STATES, columns=STATES)
    for today, tomorrow in zip(chain[:-1], chain[1:]):
        counts.loc[today, tomorrow] += 1

    probs = counts.div(counts.sum(axis=1), axis=0)             # each row now sums to 1
    shares = pd.Series({s: chain.count(s) / len(chain) for s in STATES})

    print("\nShare of days:", shares.round(3).to_dict())
    print("\nCounts (rows = today, cols = tomorrow):\n", counts.to_string())
    print("\nTransition probabilities:\n", probs.round(3).to_string())
    print("\nRow sums:", probs.sum(axis=1).round(6).tolist(), "| days behind each row:", counts.sum(axis=1).tolist())

    # Does today's state change tomorrow's odds? Compare against what 'no memory' would give.
    expected = counts.sum(axis=1).values[:, None] * counts.sum(axis=0).values[None, :] / counts.values.sum()
    chi2 = ((counts.values - expected) ** 2 / expected).sum()
    print(f"\nChi-square vs 'no memory': {chi2:.1f}  (above 9.49 would suggest today's state matters)")
