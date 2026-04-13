"""
AutoMatch — Content-Based Car Recommendation Engine
Uses cosine similarity on normalized feature vectors to rank cars.
"""

import os
import warnings
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
from sklearn.metrics.pairwise import cosine_similarity

warnings.filterwarnings("ignore", category=FutureWarning)


DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cars_dataset.csv")


def load_data():
    """Load the car dataset from CSV."""
    return pd.read_csv(DATA_PATH)


# ── Budget mapping ────────────────────────────────────────────────────────────

BUDGET_MAP = {
    "Under 5L":  (0, 5),
    "5–10L":     (5, 10),
    "10–20L":    (10, 20),
    "20–50L":    (20, 50),
    "50L+":      (50, 9999),
}

SEAT_MAP = {
    "2":  [2],
    "5":  [4, 5],
    "7":  [7],
    "8+": [8, 9, 10],
}


def build_user_profile(answers: dict) -> dict:
    """
    Convert wizard answers into a structured user profile.
    answers keys: budget, fuel_type, transmission, body_type, use_case, seating
    """
    return {
        "budget_range": BUDGET_MAP.get(answers["budget"], (0, 9999)),
        "fuel_type": answers["fuel_type"],
        "transmission": answers["transmission"],
        "body_type": answers["body_type"],
        "use_case": answers["use_case"],
        "seating": answers["seating"],
    }


def pre_filter(df: pd.DataFrame, profile: dict) -> pd.DataFrame:
    """
    Apply hard filters to narrow the candidate pool before scoring.
    Keeps all cars within budget range, and optionally filters by
    categorical preferences (unless 'No preference').
    """
    lo, hi = profile["budget_range"]
    mask = (df["price_inr"] >= lo) & (df["price_inr"] <= hi)

    if profile["fuel_type"] != "No preference":
        mask &= df["fuel_type"] == profile["fuel_type"]

    if profile["transmission"] != "No preference":
        mask &= df["transmission"] == profile["transmission"]

    if profile["body_type"] != "No preference":
        mask &= df["body_type"] == profile["body_type"]

    seat_vals = SEAT_MAP.get(profile["seating"], [5])
    mask &= df["seating_capacity"].isin(seat_vals)

    filtered = df[mask].copy()
    return filtered


def compute_similarity(df: pd.DataFrame, profile: dict) -> pd.DataFrame:
    """
    Build feature vectors for each car and an 'ideal' user vector,
    then rank by cosine similarity.

    Feature vector composition:
      - price_norm        (MinMax scaled within filtered set)
      - mileage_norm      (MinMax scaled)
      - safety_norm       (MinMax scaled)
      - seating_norm      (MinMax scaled)
      - fuel_encoded      (label encoded, scaled)
      - transmission_enc  (label encoded, scaled)
      - body_type_enc     (label encoded, scaled)
      - use_case_enc      (label encoded, scaled)
    """
    if df.empty:
        return df

    work = df.copy()

    # ── Numerical features ────────────────────────────────────────────────
    num_cols = ["price_inr", "mileage_kmpl", "safety_rating", "seating_capacity"]
    scaler = MinMaxScaler()
    work[["price_n", "mileage_n", "safety_n", "seating_n"]] = scaler.fit_transform(
        work[num_cols]
    )

    # ── Categorical features ──────────────────────────────────────────────
    cat_cols = ["fuel_type", "transmission", "body_type", "use_case"]
    encoders = {}
    for col in cat_cols:
        le = LabelEncoder()
        work[f"{col}_enc"] = le.fit_transform(work[col])
        encoders[col] = le

    cat_enc_cols = [f"{c}_enc" for c in cat_cols]
    cat_scaler = MinMaxScaler()
    work[cat_enc_cols] = cat_scaler.fit_transform(work[cat_enc_cols])

    # ── Build feature matrix ──────────────────────────────────────────────
    feature_cols = ["price_n", "mileage_n", "safety_n", "seating_n"] + cat_enc_cols
    feature_matrix = work[feature_cols].values

    # ── Build ideal user vector ───────────────────────────────────────────
    # For price: user wants mid-range of their budget
    lo, hi = profile["budget_range"]
    ideal_price = (lo + hi) / 2
    if hi > 1000:
        ideal_price = lo + 30  # for 50L+ bracket

    # For mileage: prefer higher
    ideal_mileage = work["mileage_kmpl"].max()

    # For safety: prefer highest
    ideal_safety = 5

    # For seating: user's choice
    seat_vals = SEAT_MAP.get(profile["seating"], [5])
    ideal_seating = max(seat_vals)

    # Scale the ideal numericals using the same scaler
    ideal_num = scaler.transform([[ideal_price, ideal_mileage, ideal_safety, ideal_seating]])

    # For categoricals: find the matching encoded value
    ideal_cats = []
    for col in cat_cols:
        le = encoders[col]
        pref = profile.get(col.replace("_enc", ""), profile.get(col, "No preference"))
        if pref == "No preference" or pref not in le.classes_:
            # Use the most common value in filtered set
            ideal_cats.append(work[f"{col}_enc"].median())
        else:
            val = le.transform([pref])[0]
            # Scale it
            ideal_cats.append(val)

    ideal_cats = np.array(ideal_cats).reshape(1, -1)
    ideal_cats_scaled = cat_scaler.transform(ideal_cats)

    ideal_vector = np.hstack([ideal_num, ideal_cats_scaled])

    # ── Cosine similarity ─────────────────────────────────────────────────
    similarities = cosine_similarity(ideal_vector, feature_matrix)[0]
    work["match_score"] = (similarities * 100).round(1)

    # Sort by match score descending
    work = work.sort_values("match_score", ascending=False).reset_index(drop=True)

    return work


def recommend(answers: dict, top_n: int = 5) -> list[dict]:
    """
    Main recommendation pipeline.
    Returns a list of dicts with car info + match_score.
    """
    df = load_data()
    profile = build_user_profile(answers)

    # Phase 1: hard filter
    candidates = pre_filter(df, profile)

    if candidates.empty:
        # Relax filters: drop body_type constraint
        profile_relaxed = profile.copy()
        profile_relaxed["body_type"] = "No preference"
        candidates = pre_filter(df, profile_relaxed)

    if candidates.empty:
        # Relax further: drop fuel and transmission
        candidates = df[
            (df["price_inr"] >= profile["budget_range"][0]) &
            (df["price_inr"] <= profile["budget_range"][1])
        ].copy()

    if candidates.empty:
        return []

    # Phase 2: score and rank
    scored = compute_similarity(candidates, profile)

    # Return top N
    result_cols = [
        "brand", "model", "year", "price_inr", "fuel_type",
        "transmission", "body_type", "seating_capacity",
        "mileage_kmpl", "engine_cc", "safety_rating", "use_case", "match_score"
    ]
    top = scored.head(top_n)
    return top[result_cols].to_dict("records")
