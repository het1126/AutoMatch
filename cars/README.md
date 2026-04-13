# AutoMatch — Smart Car Finder

A polished desktop application that recommends cars based on your preferences using content-based filtering with cosine similarity.

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Tkinter](https://img.shields.io/badge/UI-Tkinter-green)

---

## Features

- **6-step Wizard** — answer quick questions about budget, fuel, transmission, body type, use case, and seating
- **Content-Based Filtering** — uses cosine similarity on normalized feature vectors to rank 350+ cars
- **Dark Theme UI** — charcoal + electric teal aesthetic with hover effects and progress indicators
- **Match Scoring** — each result shows a percentage match score with color-coded badges
- **350+ Cars** — realistic synthetic dataset covering 25+ Indian and global brands

## Setup

### 1. Install dependencies

```bash
pip install pandas numpy scikit-learn
```

### 2. Generate the dataset (optional — already included)

```bash
python data_generator.py
```

### 3. Run the application

```bash
python app.py
```

## File Structure

| File | Purpose |
|------|---------|
| `app.py` | Main tkinter application — UI, screens, and user flow |
| `recommender.py` | Content-based filtering engine using cosine similarity |
| `data_generator.py` | Generates `cars_dataset.csv` with 350+ synthetic car entries |
| `cars_dataset.csv` | Pre-generated dataset of Indian & global cars |

## How It Works

1. **Data Preparation** — The dataset includes price, fuel type, transmission, body type, mileage, seating, safety rating, and use case for each car.
2. **Pre-Filtering** — User preferences are used to hard-filter the dataset (budget range, fuel type, etc.). Filters are progressively relaxed if no cars match.
3. **Feature Vectorization** — Numerical features are MinMax-scaled; categorical features are label-encoded and scaled.
4. **Cosine Similarity** — An "ideal" user vector is constructed from preferences and compared against all candidate car vectors.
5. **Ranking** — Cars are ranked by similarity score and the top 5 are displayed.

## Requirements

- Python 3.9+
- pandas
- numpy
- scikit-learn
- tkinter (included with standard Python)

## Screenshots

The app features three screens:
- **Welcome Screen** — branded start page with the AutoMatch logo
- **Question Screen** — step-by-step wizard with progress bar and clickable options
- **Results Screen** — scrollable car cards with match % badges and detailed specs
