# modules/supplements.py
import pandas as pd
import numpy as np

WEEKDAYS = ["Montag", "Dienstag", "Mittwoch",
            "Donnerstag", "Freitag", "Samstag", "Sonntag"]
TL_VOL_ML = 5          # 1 TL = 5 ml
TL_VOL_G  = 3          # 1 TL = 3 g  (for powders)

# ─── helpers ────────────────────────────────────────────────────────
def _to_g(txt):
    if pd.isna(txt):
        return np.inf
    s = txt.replace('<', '').replace('kg', '').replace('g', '').replace(',', '.').strip()
    val = float(s)
    return val * 1000 if 'kg' in txt else val


def _rng(cell):
    lo, hi = cell.replace('–', '-').replace(',', '.').rstrip(',').split('-')
    return float(lo), float(hi)


def _fmt(tl, unit_mul, unit_lbl):
    if tl < 1e-3:
        return ""
    tl = round(tl * 2) / 2              # snap to 0.5
    tl_txt = "½ TL" if abs(tl - 0.5) < 1e-3 else f"{int(tl)} TL"
    qty = round(tl * unit_mul, 1)
    return f"{tl_txt} ({qty:g} {unit_lbl})"


def _place_units(units, pref, used):
    """
    Place TL doses without exceeding 1 TL/day per supplement until all 7 days used.
    units  : list[float]  (each 1 or 0.5)
    pref   : preferred weekday order
    used   : days already occupied by *this* supplement
    """
    doses = [0.0] * 7
    capacity = 1.0
    idx = 0
    while units:
        day = pref[idx % 7]
        dose = units[0]
        if doses[day] + dose <= capacity + 1e-6:
            doses[day] += dose
            units.pop(0)
        idx += 1
        if idx % 7 == 0:               # one full loop done
            if all(d >= capacity - 1e-6 for d in doses):
                capacity += 1.0         # allow second spoon on a day
        if idx > 200:
            break                      # safety
    return doses


# ─── look-up helpers ───────────────────────────────────────────────
def lebertran_weekly_ml(daily_g, csv="data/lebertran.csv"):
    df = pd.read_csv(csv, dtype=str).dropna(how="all")
    df["thr"] = df.iloc[:, 0].apply(_to_g)
    sub = df[df.thr > daily_g]
    row = sub.iloc[0] if not sub.empty else df.iloc[-1]
    lo, hi = _rng(row[1])
    return (lo + hi) / 2


def seealge_weekly_g(daily_g, csv="data/seealge.csv"):
    df = pd.read_csv(csv, dtype=str).dropna(how="all")
    df["thr"] = df.iloc[:, 0].apply(_to_g)
    sub = df[df.thr > daily_g]
    row = sub.iloc[0] if not sub.empty else df.iloc[-1]
    lo, hi = _rng(row[1])
    return (lo + hi) / 2


# ─── per-supplement “plan” functions (return TL dose list length 7) ─
def plan_lebertran(daily_g):
    week_ml = lebertran_weekly_ml(daily_g)
    units = [1] * int(round(week_ml / TL_VOL_ML))
    doses = _place_units(units, [2, 5, 3, 4, 1, 6, 0], set())
    return "Lebertran", doses, TL_VOL_ML, "ml"


def plan_seealge(daily_g, occupied):
    week_g = seealge_weekly_g(daily_g)
    tl_total = week_g / TL_VOL_G
    units = [1] * int(tl_total)
    if tl_total - int(tl_total) >= 0.5:
        units.append(0.5)
    doses = _place_units(units, [1, 4, 0, 6, 2, 3, 5], occupied.copy())
    return "Seealge", doses, TL_VOL_G, "g"


def plan_lachsoel_leinoel(daily_g, occupied):
    week_ml_total = daily_g / 100 * 7
    lac_ml = week_ml_total * 0.80
    lei_ml = week_ml_total * 0.20

    def make_units(total_ml):
        tl_total = total_ml / TL_VOL_ML
        units = [1] * int(tl_total)
        if tl_total - int(tl_total) >= 0.5:
            units.append(0.5)
        return units

    # distribute Lachsöl daily first
    lac_units = make_units(lac_ml)
    lac_doses = _place_units(lac_units, list(range(7)), occupied.copy())

    # mark occupied for Leinöl
    occ = {i for i, v in enumerate(lac_doses) if v}
    lei_units = make_units(lei_ml)
    lei_doses = _place_units(lei_units, [1, 3, 5, 0, 2, 4, 6], occ)

    return [("Lachsöl", lac_doses, TL_VOL_ML, "ml"),
            ("Leinöl", lei_doses, TL_VOL_ML, "ml")]


# ─── master timetable builder ──────────────────────────────────────
def build_timetable(daily_kg: float) -> pd.DataFrame:
    daily_g = daily_kg * 1000
    rows = {}
    occupied = set()

    def add_row(name, doses, mul, lbl):
        total = sum(doses) * mul          # exact weekly quantity (no rounding)
        total_str = f"{total} {lbl}"
        rows[name] = [total_str] + [_fmt(d, mul, lbl) for d in doses]

    # Lebertran first
    n, d, m, l = plan_lebertran(daily_g)
    add_row(n, d, m, l)
    occupied.update(i for i, v in enumerate(d) if v)

    # Seealge second
    n, d, m, l = plan_seealge(daily_g, occupied)
    add_row(n, d, m, l)
    occupied.update(i for i, v in enumerate(d) if v)

    # Lachsöl + Leinöl combo
    for n, d, m, l in plan_lachsoel_leinoel(daily_g, occupied):
        add_row(n, d, m, l)

    # build DataFrame with “Total” column first
    cols = ["Total"] + WEEKDAYS
    return pd.DataFrame(rows, index=cols).T