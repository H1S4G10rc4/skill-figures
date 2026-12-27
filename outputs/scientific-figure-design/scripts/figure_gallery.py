"""Render six synthetic examples. Requires NumPy and Matplotlib, no network or data files."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK, BLUE, RED = "#182738", "#186593", "#B8472D"
GREY, PALE = "#8292A2", "#DCE4EB"
COLOURS = (BLUE, RED)
LABELS = ("No cue", "Cue")
QUANTILES = np.array([10, 25, 50, 75, 90])


def example_data():
    # Twelve people. Conditions share a person, not a trial identity.
    rng = np.random.default_rng(317)
    base = np.array([351, 458, 369, 528, 441, 495, 475, 412, 398, 469, 377, 561])
    change = np.array([-35, -39, -45, -34, 17, -48, -26, -56, -20, -37, 30, -52])
    rt = np.empty((12, 2, 80))
    for i in range(12):
        for c in (0, 1):
            noise = rng.lognormal(4.55, .47, 80) - 95
            if c:
                noise[rng.choice(80, 12, replace=False)] += 140
            rt[i, c] = np.round(base[i] + c * change[i] + noise)
    # D: independent spike trains from one simulated unit.
    spikes = []
    for trial in range(1, 41):
        times = np.r_[rng.uniform(-200, 500, rng.poisson(4)),
                      rng.normal(105, 29, rng.poisson(3))]
        spikes.append(times[(times >= -200) & (times <= 500)])
    # E: latency order is fixed by the simulation, not estimated on the plotted data.
    time = np.linspace(-200, 500, 141)
    peaks = np.linspace(35, 335, 30)
    signal = np.exp(-.5 * ((time[None, :] - peaks[:, None]) / 52) ** 2)
    activity = np.clip(signal + rng.normal(0, .10, signal.shape), 0, 1)
    # F: each direction has the same exposure time.
    deg = np.arange(0, 360, 30)
    counts = rng.poisson(10 * (4 + 17 * np.exp(2.2 * (np.cos(np.deg2rad(deg - 60)) - 1))))
    return rt, spikes, time, activity, deg, counts


def paired(ax, rt):
    med = np.median(rt, axis=2)
    for a, b in med:
        ax.plot([0, 1], [a, b], lw=1, color=GREY, zorder=1)
    for c, marker in enumerate(("o", "s")):
        ax.scatter(np.full(len(med), c), med[:, c], marker=marker, s=19,
                   c=COLOURS[c], edgecolor="white", lw=.5, zorder=2)
    ax.set(xticks=[0, 1], xticklabels=LABELS, xlim=(-.2, 1.2),
           ylabel="Median response time (ms)", ylim=(280, 580), yticks=[300, 375, 450, 525])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", length=0, pad=5)


def cumulative(ax, rt):
    for c, style in enumerate(("-", "--")):
        xs = np.sort(rt[:, c, :].ravel())
        ys = np.arange(1, len(xs) + 1) / len(xs)
        ax.step(np.r_[200, xs, 1000], np.r_[0, ys, 1], where="post", label=LABELS[c],
                color=COLOURS[c], lw=1.55, linestyle=style)
    ax.set(xlabel="Response time (ms)", ylabel="Cumulative fraction", xlim=(200, 1000),
           ylim=(-.02, 1.04), xticks=[200, 400, 600, 800, 1000], yticks=[0, .25, .5, .75, 1])
    ax.legend(loc="lower right", frameon=False, handlelength=2.5)


def quantile_shift(ax, rt):
    q = np.percentile(rt, QUANTILES, axis=2)
    shifts = q[:, :, 1] - q[:, :, 0]
    ax.axhline(0, ls="--", lw=.8, color=GREY)
    ax.plot(QUANTILES, shifts, color="#BDCAD5", lw=.7)
    ax.plot(QUANTILES, np.median(shifts, axis=1), color=INK, lw=1.65,
            marker="o", ms=4.1, markerfacecolor="white", markeredgewidth=1.2)
    ax.set(xlim=(5, 95), xticks=QUANTILES, ylabel="Cue − no cue (ms)",
           xlabel="Within-person percentile")


def raster(ax, spikes):
    ax.axvline(0, lw=.9, color=RED, ls="--")
    ax.eventplot(spikes, lineoffsets=np.arange(1, len(spikes) + 1), linelengths=.88,
                 colors=INK, linewidths=.65)
    ax.set(xlim=(-200, 500), ylim=(40.8, .2), xticks=[-200, 0, 200, 400],
           yticks=[1, 10, 20, 30, 40], xlabel="Time from onset (ms)", ylabel="Trial")


def matrix(fig, ax, time, activity):
    dt = np.diff(time)[0] / 2
    im = ax.imshow(activity, aspect="auto", origin="upper", interpolation="nearest",
                   vmin=0, vmax=1, cmap="viridis",
                   extent=(time[0] - dt, time[-1] + dt, len(activity) + .5, .5))
    ax.axvline(0, color="white", ls="--", lw=.8)
    ax.set(xticks=[-200, 0, 200, 400], yticks=[1, 10, 20, 30],
           xlabel="Time from onset (ms)", ylabel="Unit")
    bar = fig.colorbar(im, ax=ax, fraction=.06, pad=.055, ticks=[0, .5, 1])
    bar.set_label("Activity (a.u.)")
    bar.outline.set_visible(False)


def tuning(ax, deg, counts):
    theta = np.deg2rad(np.r_[deg, 360])
    rate = np.r_[counts, counts[0]] / 10
    ax.set_theta_zero_location("E")
    ax.set_thetagrids([0, 90, 180, 270])
    ax.set_rgrids([10, 20], angle=215, ha="center", va="center")
    ax.set_ylim(0, 25)
    ax.grid(color=PALE, linewidth=.7)
    ax.spines["polar"].set_color(GREY)
    ax.plot(theta, rate, "o-", color=BLUE, ms=3.4, lw=1.2)
    ax.set_xlabel("Firing rate (spikes/s)", labelpad=4)


def draw(fig, ax, index, data):
    rt, spikes, time, activity, deg, counts = data
    if index == 0:
        paired(ax, rt)
    elif index == 1:
        cumulative(ax, rt)
    elif index == 2:
        quantile_shift(ax, rt)
    elif index == 3:
        raster(ax, spikes)
    elif index == 4:
        matrix(fig, ax, time, activity)
    else:
        tuning(ax, deg, counts)


def main(dest):
    dest.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 8,
        "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .65,
        "axes.edgecolor": INK, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": INK, "ytick.color": INK, "pdf.fonttype": 42, "svg.fonttype": "none"})
    data = example_data()
    titles = ["Paired responses", "Trial distribution", "Percentile shifts",
              "Spike timing", "Population activity", "Directional tuning"]
    fig = plt.figure(figsize=(183/25.4, 193/25.4))
    grid = fig.add_gridspec(3, 2, left=.105, right=.956, top=.919, bottom=.093,
                            hspace=.75, wspace=.43)
    for i, title in enumerate(titles):
        ax = fig.add_subplot(grid[i // 2, i % 2], projection="polar" if i == 5 else None)
        pos = grid[i // 2, i % 2].get_position(fig)
        fig.text(pos.x0 - .08, pos.y1 + .045, "abcdef"[i], fontsize=11, weight="bold")
        fig.text(pos.x0, pos.y1 + .045, title, fontsize=10, weight="bold")
        draw(fig, ax, i, data)
    fig.text(.025, .013, "Simulated data", color="#526778", fontsize=7)
    fig.savefig(dest / "gallery.png", dpi=215)
    fig.savefig(dest / "gallery.pdf")
    plt.close(fig)
    # Projected examples get larger labels than the six-panel paper figure.
    plt.rcParams.update({"font.size": 11.5, "xtick.labelsize": 9.5,
                         "ytick.labelsize": 9.5, "legend.fontsize": 10})
    for i, stem in enumerate(["paired", "ecdf", "shift"]):
        fig, ax = plt.subplots(figsize=(4.4, 2.85), layout="constrained")
        draw(fig, ax, i, data)
        fig.savefig(dest / (stem + ".svg"), metadata={"Date": None})
        plt.close(fig)
    rt = data[0]
    np.savetxt(dest / "response-times.csv",
               np.column_stack([np.repeat(np.arange(1, 13), 160),
                                np.tile(np.repeat([0, 1], 80), 12),
                                np.tile(np.arange(1, 81), 24), rt.ravel()]),
               fmt="%d", delimiter=",", header="participant,cue,trial_within_condition,rt_ms",
               comments="")
    q = np.percentile(rt, QUANTILES, axis=2)
    delta = q[:, :, 1] - q[:, :, 0]
    print("Negative shifts by percentile:", (delta < 0).sum(axis=1))
    print("Median shifts (ms):", np.median(delta, axis=1))
    print("Range (ms):", rt.min(), rt.max())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Destination for plots and synthetic data")
    main(parser.parse_args().directory)
