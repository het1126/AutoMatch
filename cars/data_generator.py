"""
AutoMatch — Synthetic Car Dataset Generator
Generates a realistic dataset of 350+ cars with Indian and global brands.
"""

import csv
import random
import os

random.seed(42)

# ── Brand-Model Catalog ──────────────────────────────────────────────────────

BRAND_MODELS = {
    "Maruti Suzuki": {
        "Hatchback": [
            ("Alto K10", 3.5, 6.0, 796, 22, 33, 5, "Daily Commute"),
            ("S-Presso", 4.0, 6.5, 998, 25, 32, 5, "Daily Commute"),
            ("Celerio", 5.0, 7.0, 998, 25, 26, 5, "Daily Commute"),
            ("WagonR", 5.5, 7.5, 1197, 24, 25, 5, "Family"),
            ("Swift", 6.0, 9.0, 1197, 22, 25, 5, "Daily Commute"),
            ("Baleno", 6.5, 10.0, 1197, 22, 23, 5, "Daily Commute"),
            ("Ignis", 5.5, 8.0, 1197, 20, 26, 5, "Daily Commute"),
        ],
        "Sedan": [
            ("Dzire", 6.5, 10.0, 1197, 23, 24, 5, "Family"),
            ("Ciaz", 9.0, 12.5, 1462, 21, 20, 5, "Family"),
        ],
        "SUV": [
            ("Vitara Brezza", 8.0, 14.0, 1462, 18, 20, 5, "Daily Commute"),
            ("Grand Vitara", 10.5, 20.0, 1462, 21, 28, 5, "Family"),
            ("Jimny", 12.5, 16.0, 1462, 17, 16, 5, "Off-road"),
            ("Fronx", 7.5, 13.5, 1197, 22, 25, 5, "Daily Commute"),
            ("Invicto", 25.0, 29.0, 1987, 23, 21, 7, "Family"),
        ],
        "MUV": [
            ("Ertiga", 8.5, 13.0, 1462, 20, 20, 7, "Family"),
            ("XL6", 11.0, 15.0, 1462, 20, 20, 7, "Family"),
        ],
    },
    "Hyundai": {
        "Hatchback": [
            ("Grand i10 Nios", 5.5, 9.0, 1197, 20, 26, 5, "Daily Commute"),
            ("i20", 7.0, 12.0, 1197, 20, 25, 5, "Daily Commute"),
            ("i20 N Line", 10.0, 13.5, 1482, 20, 25, 5, "Sports"),
        ],
        "Sedan": [
            ("Aura", 6.5, 10.0, 1197, 21, 25, 5, "Daily Commute"),
            ("Verna", 11.0, 18.0, 1482, 18, 21, 5, "Family"),
        ],
        "SUV": [
            ("Venue", 7.5, 13.5, 1197, 18, 24, 5, "Daily Commute"),
            ("Venue N Line", 12.0, 14.5, 1482, 18, 24, 5, "Sports"),
            ("Creta", 11.0, 20.5, 1497, 17, 21, 5, "Family"),
            ("Alcazar", 16.5, 22.0, 1493, 18, 20, 7, "Family"),
            ("Tucson", 28.0, 35.0, 1999, 18, 18, 5, "Luxury"),
            ("Ioniq 5", 45.0, 46.0, 0, 631, 0, 5, "Luxury"),
        ],
    },
    "Tata": {
        "Hatchback": [
            ("Tiago", 5.5, 8.5, 1199, 20, 26, 5, "Daily Commute"),
            ("Altroz", 6.5, 11.0, 1199, 22, 25, 5, "Daily Commute"),
            ("Tiago EV", 8.5, 12.0, 0, 315, 0, 5, "Daily Commute"),
        ],
        "Sedan": [
            ("Tigor", 6.0, 10.0, 1199, 20, 26, 5, "Daily Commute"),
            ("Tigor EV", 12.0, 14.0, 0, 315, 0, 5, "Daily Commute"),
        ],
        "SUV": [
            ("Punch", 6.0, 10.5, 1199, 18, 26, 5, "Daily Commute"),
            ("Punch EV", 10.0, 15.0, 0, 421, 0, 5, "Daily Commute"),
            ("Nexon", 8.0, 15.0, 1199, 17, 24, 5, "Family"),
            ("Nexon EV", 14.5, 20.0, 0, 465, 0, 5, "Family"),
            ("Harrier", 15.0, 27.0, 1956, 14, 17, 5, "Family"),
            ("Safari", 16.0, 28.0, 1956, 14, 16, 7, "Family"),
            ("Curvv", 10.0, 19.0, 1497, 18, 19, 5, "Daily Commute"),
            ("Curvv EV", 17.5, 22.0, 0, 585, 0, 5, "Daily Commute"),
        ],
    },
    "Mahindra": {
        "SUV": [
            ("XUV300", 8.5, 14.0, 1497, 17, 20, 5, "Daily Commute"),
            ("XUV400 EV", 16.0, 19.0, 0, 456, 0, 5, "Daily Commute"),
            ("XUV700", 14.0, 27.0, 1997, 16, 18, 7, "Family"),
            ("Scorpio N", 13.5, 24.0, 1997, 15, 16, 7, "Off-road"),
            ("Scorpio Classic", 13.5, 18.0, 2179, 12, 15, 7, "Off-road"),
            ("Thar", 11.0, 17.5, 1497, 15, 15, 4, "Off-road"),
            ("Thar ROXX", 13.0, 23.0, 1997, 15, 16, 5, "Off-road"),
            ("Bolero", 9.5, 11.5, 1493, 13, 16, 7, "Off-road"),
            ("Bolero Neo", 9.5, 12.5, 1493, 14, 17, 7, "Off-road"),
        ],
        "MUV": [
            ("Marazzo", 13.5, 17.0, 1497, 17, 17, 8, "Family"),
        ],
    },
    "Honda": {
        "Sedan": [
            ("City", 11.5, 16.5, 1498, 18, 24, 5, "Family"),
            ("City Hybrid", 19.0, 20.5, 1498, 27, 26, 5, "Family"),
        ],
        "SUV": [
            ("Elevate", 11.0, 16.5, 1498, 15, 23, 5, "Family"),
        ],
        "Hatchback": [
            ("Amaze", 8.0, 11.0, 1199, 18, 27, 5, "Daily Commute"),
        ],
    },
    "Toyota": {
        "Hatchback": [
            ("Glanza", 6.5, 10.5, 1197, 22, 25, 5, "Daily Commute"),
        ],
        "Sedan": [
            ("Camry", 48.0, 50.0, 2487, 19, 25, 5, "Luxury"),
        ],
        "SUV": [
            ("Urban Cruiser Taisor", 7.5, 13.5, 1197, 22, 25, 5, "Daily Commute"),
            ("Urban Cruiser Hyryder", 11.0, 20.0, 1462, 21, 28, 5, "Family"),
            ("Fortuner", 33.5, 52.0, 2755, 10, 14, 7, "Off-road"),
            ("Fortuner Legender", 38.0, 42.0, 2755, 10, 14, 7, "Luxury"),
            ("Land Cruiser", 210.0, 215.0, 3346, 7, 10, 7, "Luxury"),
        ],
        "MUV": [
            ("Innova Crysta", 19.0, 26.5, 2393, 11, 15, 8, "Family"),
            ("Innova Hycross", 19.0, 31.0, 1987, 23, 21, 7, "Family"),
            ("Rumion", 10.5, 14.0, 1462, 20, 20, 7, "Family"),
        ],
    },
    "Kia": {
        "Hatchback": [
            ("Sonet", 7.5, 16.0, 1197, 18, 24, 5, "Daily Commute"),
        ],
        "SUV": [
            ("Seltos", 11.0, 20.0, 1497, 17, 21, 5, "Family"),
            ("Carens", 10.5, 20.0, 1497, 16, 20, 7, "Family"),
            ("EV6", 60.0, 65.0, 0, 528, 0, 5, "Luxury"),
            ("EV9", 75.0, 80.0, 0, 501, 0, 7, "Luxury"),
        ],
    },
    "MG": {
        "SUV": [
            ("Astor", 10.0, 18.5, 1498, 15, 22, 5, "Daily Commute"),
            ("Hector", 14.0, 22.0, 1451, 14, 18, 5, "Family"),
            ("Hector Plus", 15.5, 23.0, 1451, 14, 18, 7, "Family"),
            ("Gloster", 38.0, 44.0, 1996, 12, 15, 7, "Luxury"),
            ("ZS EV", 22.0, 26.0, 0, 461, 0, 5, "Daily Commute"),
            ("Comet EV", 7.0, 10.0, 0, 230, 0, 4, "Daily Commute"),
        ],
    },
    "Volkswagen": {
        "Sedan": [
            ("Virtus", 11.5, 19.0, 1498, 18, 20, 5, "Daily Commute"),
        ],
        "SUV": [
            ("Taigun", 11.5, 19.5, 1498, 18, 19, 5, "Daily Commute"),
            ("Tiguan", 35.5, 36.5, 1984, 12, 17, 5, "Luxury"),
        ],
    },
    "Skoda": {
        "Sedan": [
            ("Slavia", 11.5, 19.0, 1498, 18, 20, 5, "Daily Commute"),
            ("Superb", 35.0, 37.0, 1984, 14, 19, 5, "Luxury"),
        ],
        "SUV": [
            ("Kushaq", 11.5, 20.0, 1498, 18, 19, 5, "Daily Commute"),
            ("Kodiaq", 39.0, 42.0, 1984, 12, 17, 7, "Luxury"),
        ],
    },
    "Renault": {
        "Hatchback": [
            ("Kwid", 4.5, 6.5, 999, 22, 25, 5, "Daily Commute"),
        ],
        "SUV": [
            ("Kiger", 6.0, 11.5, 999, 20, 24, 5, "Daily Commute"),
            ("Triber", 6.0, 9.0, 999, 20, 20, 7, "Family"),
        ],
    },
    "Nissan": {
        "SUV": [
            ("Magnite", 6.0, 11.5, 999, 19, 24, 5, "Daily Commute"),
            ("X-Trail", 50.0, 50.0, 1497, 19, 25, 5, "Luxury"),
        ],
    },
    "Citroën": {
        "Hatchback": [
            ("C3", 6.0, 8.5, 1199, 19, 27, 5, "Daily Commute"),
        ],
        "SUV": [
            ("C3 Aircross", 10.0, 14.0, 1199, 18, 20, 5, "Family"),
            ("C5 Aircross", 36.0, 37.0, 1997, 14, 18, 5, "Luxury"),
            ("eC3", 11.5, 12.5, 0, 320, 0, 5, "Daily Commute"),
        ],
    },
    "BMW": {
        "Sedan": [
            ("2 Series Gran Coupe", 38.0, 42.0, 1998, 15, 20, 5, "Luxury"),
            ("3 Series", 47.0, 63.0, 1998, 16, 22, 5, "Luxury"),
            ("3 Series Gran Limousine", 52.0, 62.0, 1998, 16, 22, 5, "Luxury"),
            ("5 Series", 72.0, 76.0, 2998, 13, 17, 5, "Luxury"),
            ("7 Series", 140.0, 175.0, 2998, 10, 15, 5, "Luxury"),
            ("i4", 70.0, 75.0, 0, 590, 0, 5, "Luxury"),
            ("i7", 195.0, 200.0, 0, 625, 0, 5, "Luxury"),
        ],
        "SUV": [
            ("X1", 46.0, 52.0, 1998, 15, 19, 5, "Luxury"),
            ("X3", 57.0, 68.0, 1998, 13, 16, 5, "Luxury"),
            ("X5", 87.0, 97.0, 2998, 11, 14, 5, "Luxury"),
            ("X7", 120.0, 130.0, 2998, 10, 13, 7, "Luxury"),
            ("iX", 115.0, 120.0, 0, 630, 0, 5, "Luxury"),
            ("XM", 160.0, 165.0, 2993, 12, 14, 5, "Luxury"),
        ],
        "Coupe": [
            ("M2", 98.0, 100.0, 2993, 9, 13, 4, "Sports"),
            ("M4", 150.0, 155.0, 2993, 9, 10, 4, "Sports"),
            ("4 Series Gran Coupe", 75.0, 78.0, 1998, 14, 17, 5, "Sports"),
            ("8 Series Gran Coupe", 160.0, 170.0, 2993, 9, 10, 4, "Luxury"),
            ("Z4", 75.0, 80.0, 1998, 13, 14, 2, "Sports"),
        ],
    },
    "Mercedes-Benz": {
        "Sedan": [
            ("A-Class Limousine", 45.0, 50.0, 1332, 17, 19, 5, "Luxury"),
            ("C-Class", 57.0, 67.0, 1496, 15, 22, 5, "Luxury"),
            ("E-Class", 78.0, 95.0, 1991, 13, 17, 5, "Luxury"),
            ("S-Class", 160.0, 180.0, 2999, 10, 14, 5, "Luxury"),
            ("Maybach S-Class", 215.0, 340.0, 3982, 8, 11, 5, "Luxury"),
            ("EQS", 125.0, 130.0, 0, 857, 0, 5, "Luxury"),
            ("AMG GT 63", 250.0, 260.0, 3982, 8, 9, 4, "Sports"),
        ],
        "SUV": [
            ("GLA", 48.0, 55.0, 1332, 16, 19, 5, "Luxury"),
            ("GLB", 47.0, 52.0, 1332, 15, 18, 7, "Luxury"),
            ("GLC", 62.0, 70.0, 1991, 14, 17, 5, "Luxury"),
            ("GLE", 97.0, 105.0, 1991, 12, 16, 5, "Luxury"),
            ("GLS", 130.0, 145.0, 2925, 10, 14, 7, "Luxury"),
            ("EQB", 70.0, 80.0, 0, 423, 0, 7, "Luxury"),
            ("EQS SUV", 135.0, 140.0, 0, 857, 0, 7, "Luxury"),
        ],
        "Coupe": [
            ("AMG GT", 220.0, 240.0, 3982, 8, 9, 2, "Sports"),
            ("CLE Coupe", 78.0, 85.0, 1991, 13, 16, 4, "Sports"),
        ],
    },
    "Audi": {
        "Sedan": [
            ("A4", 45.0, 55.0, 1984, 15, 21, 5, "Luxury"),
            ("A6", 60.0, 72.0, 1984, 14, 20, 5, "Luxury"),
            ("A8 L", 115.0, 130.0, 2995, 10, 14, 5, "Luxury"),
            ("e-tron GT", 105.0, 110.0, 0, 590, 0, 5, "Luxury"),
            ("RS e-tron GT", 240.0, 250.0, 0, 646, 0, 4, "Sports"),
        ],
        "SUV": [
            ("Q3", 44.0, 50.0, 1984, 14, 17, 5, "Luxury"),
            ("Q5", 60.0, 68.0, 1984, 13, 16, 5, "Luxury"),
            ("Q7", 80.0, 92.0, 2967, 11, 13, 7, "Luxury"),
            ("Q8", 110.0, 115.0, 2995, 10, 12, 5, "Luxury"),
            ("Q8 e-tron", 105.0, 110.0, 0, 600, 0, 5, "Luxury"),
            ("RS Q8", 230.0, 240.0, 3996, 8, 11, 5, "Sports"),
        ],
    },
    "Jaguar": {
        "Sedan": [
            ("XF", 72.0, 76.0, 1997, 14, 19, 5, "Luxury"),
        ],
        "SUV": [
            ("F-Pace", 70.0, 82.0, 1997, 13, 15, 5, "Luxury"),
            ("I-Pace", 110.0, 115.0, 0, 470, 0, 5, "Luxury"),
        ],
        "Coupe": [
            ("F-Type", 100.0, 105.0, 1997, 12, 13, 2, "Sports"),
        ],
    },
    "Land Rover": {
        "SUV": [
            ("Defender", 85.0, 155.0, 1997, 10, 14, 7, "Off-road"),
            ("Discovery Sport", 68.0, 75.0, 1997, 12, 15, 7, "Luxury"),
            ("Range Rover Evoque", 67.0, 72.0, 1997, 13, 15, 5, "Luxury"),
            ("Range Rover Velar", 82.0, 90.0, 1997, 12, 14, 5, "Luxury"),
            ("Range Rover Sport", 95.0, 170.0, 2996, 10, 12, 5, "Luxury"),
            ("Range Rover", 230.0, 320.0, 2996, 8, 11, 5, "Luxury"),
        ],
    },
    "Volvo": {
        "Sedan": [
            ("S60", 48.0, 50.0, 1969, 14, 17, 5, "Luxury"),
            ("S90", 62.0, 70.0, 1969, 13, 17, 5, "Luxury"),
        ],
        "SUV": [
            ("XC40", 45.0, 50.0, 1969, 14, 17, 5, "Luxury"),
            ("XC40 Recharge", 55.0, 58.0, 0, 418, 0, 5, "Luxury"),
            ("XC60", 65.0, 72.0, 1969, 13, 16, 5, "Luxury"),
            ("XC90", 85.0, 95.0, 1969, 12, 14, 7, "Luxury"),
        ],
    },
    "Porsche": {
        "SUV": [
            ("Macan", 83.0, 110.0, 1984, 11, 14, 5, "Sports"),
            ("Cayenne", 135.0, 200.0, 2894, 9, 12, 5, "Luxury"),
            ("Cayenne Coupe", 145.0, 210.0, 2894, 9, 12, 5, "Sports"),
        ],
        "Sedan": [
            ("Taycan", 115.0, 225.0, 0, 490, 0, 5, "Sports"),
            ("Panamera", 155.0, 225.0, 2894, 9, 12, 5, "Luxury"),
        ],
        "Coupe": [
            ("911", 175.0, 350.0, 2981, 8, 10, 2, "Sports"),
            ("718 Cayman", 105.0, 145.0, 1988, 10, 13, 2, "Sports"),
        ],
    },
    "Tesla": {
        "Sedan": [
            ("Model 3", 40.0, 55.0, 0, 550, 0, 5, "Luxury"),
            ("Model S", 100.0, 150.0, 0, 652, 0, 5, "Luxury"),
        ],
        "SUV": [
            ("Model Y", 45.0, 60.0, 0, 533, 0, 5, "Family"),
            ("Model X", 110.0, 160.0, 0, 560, 0, 7, "Luxury"),
        ],
    },
    "BYD": {
        "SUV": [
            ("Atto 3", 34.0, 34.0, 0, 521, 0, 5, "Daily Commute"),
        ],
        "Sedan": [
            ("Seal", 41.0, 53.0, 0, 650, 0, 5, "Luxury"),
            ("e6", 29.0, 30.0, 0, 415, 0, 5, "Daily Commute"),
        ],
    },
    "Lexus": {
        "Sedan": [
            ("ES", 60.0, 65.0, 2487, 22, 24, 5, "Luxury"),
            ("LS", 180.0, 190.0, 3456, 10, 14, 5, "Luxury"),
        ],
        "SUV": [
            ("NX", 65.0, 72.0, 2487, 22, 22, 5, "Luxury"),
            ("RX", 96.0, 102.0, 2487, 19, 18, 5, "Luxury"),
            ("LX", 260.0, 270.0, 3346, 7, 9, 7, "Luxury"),
        ],
    },
    "Jeep": {
        "SUV": [
            ("Compass", 19.0, 30.0, 1956, 14, 17, 5, "Off-road"),
            ("Meridian", 30.0, 37.0, 1956, 13, 15, 7, "Off-road"),
            ("Grand Cherokee", 78.0, 85.0, 1995, 11, 14, 5, "Off-road"),
            ("Wrangler", 55.0, 60.0, 1995, 10, 12, 5, "Off-road"),
        ],
    },
    "Mini": {
        "Hatchback": [
            ("Cooper", 40.0, 48.0, 1499, 16, 19, 4, "Sports"),
            ("Cooper S", 45.0, 52.0, 1998, 14, 16, 4, "Sports"),
            ("Cooper SE", 48.0, 50.0, 0, 270, 0, 4, "Daily Commute"),
        ],
        "SUV": [
            ("Countryman", 42.0, 52.0, 1499, 14, 17, 5, "Daily Commute"),
        ],
    },
    "Force Motors": {
        "SUV": [
            ("Gurkha", 16.5, 18.5, 2596, 10, 12, 7, "Off-road"),
        ],
    },
    "Isuzu": {
        "SUV": [
            ("MU-X", 35.0, 38.0, 1898, 12, 14, 7, "Off-road"),
            ("V-Cross", 20.0, 26.0, 1898, 12, 14, 5, "Off-road"),
        ],
    },
}

# Fuel type inference
def get_fuel_type(model_name, engine_cc):
    name = model_name.lower()
    if "ev" in name or "electric" in name or "recharge" in name or engine_cc == 0:
        return "Electric"
    if "cng" in name:
        return "CNG"
    return random.choice(["Petrol", "Diesel"]) if engine_cc > 1400 else "Petrol"

# Transmission inference
def get_transmission(price, body_type):
    if price > 30:
        return "Automatic"
    if price > 15:
        return random.choice(["Automatic", "Automatic", "Manual"])
    if body_type in ("Hatchback",) and price < 8:
        return random.choice(["Manual", "Manual", "Automatic"])
    return random.choice(["Manual", "Automatic"])

# Safety rating based on price
def get_safety_rating(price):
    if price > 80:
        return 5
    if price > 40:
        return random.choice([4, 5])
    if price > 15:
        return random.choice([3, 4, 5])
    if price > 8:
        return random.choice([3, 4])
    return random.choice([2, 3])


def generate_variant(car_id, brand, model_name, base_price_low, base_price_high,
                     engine_cc, mileage, base_mileage2, seating, body_type, use_case):
    """Generate a single car entry with slight variance."""
    price = round(random.uniform(base_price_low, base_price_high), 1)
    fuel = get_fuel_type(model_name, engine_cc)
    transmission = get_transmission(price, body_type)

    # Slight mileage variance
    if fuel == "Electric":
        mileage_val = mileage  # range in km for EVs
    else:
        mileage_val = round(random.uniform(mileage * 0.9, mileage * 1.1), 1)

    year = random.choice([2022, 2023, 2024, 2025])
    safety = get_safety_rating(price)

    return {
        "car_id": car_id,
        "brand": brand,
        "model": model_name,
        "year": year,
        "price_inr": price,
        "fuel_type": fuel,
        "transmission": transmission,
        "body_type": body_type,
        "seating_capacity": seating,
        "mileage_kmpl": mileage_val,
        "engine_cc": engine_cc,
        "safety_rating": safety,
        "use_case": use_case,
    }

def generate_dataset():
    rows = []
    car_id = 1

    for brand, body_types in BRAND_MODELS.items():
        for body_type, models in body_types.items():
            for model_info in models:
                (model_name, price_low, price_high, engine_cc,
                 mileage, mileage2, seating, use_case) = model_info

                # Generate 1-3 variants per model
                n_variants = random.choices([1, 2, 3], weights=[0.4, 0.4, 0.2])[0]
                for _ in range(n_variants):
                    row = generate_variant(
                        car_id, brand, model_name,
                        price_low, price_high, engine_cc,
                        mileage, mileage2, seating, body_type, use_case
                    )
                    rows.append(row)
                    car_id += 1

    random.shuffle(rows)
    # Re-assign sequential IDs
    for i, row in enumerate(rows):
        row["car_id"] = i + 1

    return rows

def save_csv(rows, filepath="cars_dataset.csv"):
    fieldnames = [
        "car_id", "brand", "model", "year", "price_inr", "fuel_type",
        "transmission", "body_type", "seating_capacity", "mileage_kmpl",
        "engine_cc", "safety_rating", "use_case"
    ]
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"✓ Dataset saved: {filepath} ({len(rows)} cars)")

if __name__ == "__main__":
    data = generate_dataset()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    save_csv(data, os.path.join(script_dir, "cars_dataset.csv"))
