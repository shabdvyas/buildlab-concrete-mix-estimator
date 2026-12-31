"""Concrete mix estimator for common grades. Stdlib only."""
import math
from dataclasses import dataclass

MIXES = {"M10": (1, 3, 6, 0.60), "M15": (1, 2, 4, 0.55),
         "M20": (1, 1.5, 3, 0.50), "M25": (1, 1, 2, 0.45)}
DRY_FACTOR = 1.54
CEMENT_BAG_KG = 50.0
CEMENT_DENSITY = 1440.0  # kg/m3
SAND_DENSITY = 1600.0
AGG_DENSITY = 1550.0

@dataclass
class Estimate:
    grade: str
    wet_volume: float
    cement_bags: int
    cement_kg: float
    sand_m3: float
    aggregate_m3: float
    water_litres: float
    cost: float

def estimate(grade, length, width, thickness, wastage=0.05,
             prices=(380, 1800, 2200)):
    """prices = (per cement bag, per m3 sand, per m3 aggregate) in INR."""
    if grade not in MIXES:
        raise ValueError(f"grade must be one of {sorted(MIXES)}")
    if min(length, width, thickness) <= 0:
        raise ValueError("dimensions must be positive")
    if not 0 <= wastage < 0.5:
        raise ValueError("wastage must be between 0 and 0.5")
    c, s, a, wc = MIXES[grade]
    wet = length * width * thickness
    dry = wet * DRY_FACTOR * (1 + wastage)
    total_parts = c + s + a
    cement_vol = dry * c / total_parts
    sand_vol = dry * s / total_parts
    agg_vol = dry * a / total_parts
    cement_kg = cement_vol * CEMENT_DENSITY
    bags = math.ceil(cement_kg / CEMENT_BAG_KG)
    water = cement_kg * wc  # 1 kg water ~= 1 litre
    cost = bags * prices[0] + sand_vol * prices[1] + agg_vol * prices[2]
    return Estimate(grade, wet, bags, cement_kg, sand_vol, agg_vol, water, cost)

def slab_thickness_hint(span_m):
    """Rule-of-thumb minimum slab thickness (span/28 for simply supported)."""
    if span_m <= 0:
        raise ValueError("span must be positive")
    return max(0.10, span_m / 28.0)

def report(label, est):
    print(f"\n{label} [{est.grade}]  wet volume {est.wet_volume:.2f} m3")
    print(f"  Cement    : {est.cement_bags} bags ({est.cement_kg:.0f} kg)")
    print(f"  Sand      : {est.sand_m3:.2f} m3 ({est.sand_m3*SAND_DENSITY/1000:.2f} t)")
    print(f"  Aggregate : {est.aggregate_m3:.2f} m3 ({est.aggregate_m3*AGG_DENSITY/1000:.2f} t)")
    print(f"  Water     : {est.water_litres:.0f} litres")
    print(f"  Material cost (indicative): Rs {est.cost:,.0f}")

def main():
    print("=== BuildLab Concrete Mix Estimator ===")
    jobs = [("Ground slab 5x4 m", "M20", 5, 4, 0.15),
            ("Footing 1.5x1.5 m", "M25", 1.5, 1.5, 0.45),
            ("Lean concrete 6x3 m", "M10", 6, 3, 0.10),
            ("Roof slab 8x6 m", "M20", 8, 6, 0.125)]
    total_bags = 0
    for label, grade, l, w, t in jobs:
        est = estimate(grade, l, w, t)
        total_bags += est.cement_bags
        report(label, est)
    print(f"\nTotal cement bags for all jobs: {total_bags}")
    for span in (3.0, 4.5, 6.0):
        print(f"Span {span} m -> suggested slab thickness "
              f"{slab_thickness_hint(span)*1000:.0f} mm")
    print("\nNote: nominal mixes are indicative; use design mix for structural work.")

if __name__ == "__main__":
    main()
