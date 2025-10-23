import numpy as np
import matplotlib.pyplot as plt

def _logistic_params(adult_wt: float):
    """
    Returns (k, t0, t99) for a realistic canine growth curve based on adult weight.
    • t0: age at 50 % adult weight (months)
    • k : growth rate parameter
    • t99: age at 99 % adult weight (months)
    """
    if adult_wt <= 10:           # small breeds
        t0, t99 = 3.5, 10
    elif adult_wt <= 25:         # medium breeds
        t0, t99 = 4.5, 12
    else:                        # large / giant breeds
        t0, t99 = 5.5, 15

    k = 4.6 / (t99 - t0)         # solves 99 % = 1 / (1+e^{-k(t99-t0)})
    return k, t0, t99


def growth_plot(df, zielgewicht):
    """
    df : DataFrame with columns 'Woche' and 'Gewicht'
    zielgewicht : target adult weight (kg)
    """
    k, t0, t99 = _logistic_params(zielgewicht)

    # build months axis up to a bit past t99
    m = np.linspace(0, t99 + 3, 180)  # monthly resolution ~0.1 m
    y = zielgewicht / (1 + np.exp(-k * (m - t0)))

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(m, y, lw=2, color="black",
            label=f"Logistische Kurve (Ziel {zielgewicht:.1f} kg)")
    ax.plot(m, y * 1.05, "--", color="gray", lw=1)
    ax.plot(m, y * 0.95, "--", color="gray", lw=1)

    if not df.empty:
        ax.scatter(df.Woche / 4.345, df.Gewicht,
                   color="red", label="Messungen")

    ax.set(
        xlabel="Alter (Monate)",
        ylabel="Gewicht (kg)",
        title="Wachstumskurve (literaturbasierte Parameter)",
        xlim=(0, t99 + 3),
        ylim=(0, zielgewicht * 1.1),
    )
    ax.grid(True)
    ax.legend()
    return fig