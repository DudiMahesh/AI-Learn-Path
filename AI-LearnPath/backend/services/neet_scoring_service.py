"""
NEET (UG) Rank & Percentile Estimation Service

Provides approximate rank and percentile estimates based on historical
NEET cutoff data (2022–2024). These are ESTIMATES ONLY — not official NTA ranks.

NEET UG 2024 approximate distribution (NTA published data basis):
 - Max score: 720 | Total candidates: ~24 lakh (2.4M)
 - Score bands and approximate AIR ranges are derived from published
   percentile cut-offs. Exact ranks depend on the final merit list.

DISCLAIMER: This tool is for self-assessment and planning only.
Official ranks are determined solely by the NTA merit list.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Score → (percentile, AIR, tier) look-up table (approximate, 2024-basis)
# Each entry: (min_score_inclusive, percentile, estimated_air, tier_label)
# Sorted descending by min_score so the first matching row is used.
# ---------------------------------------------------------------------------
_NEET_RANK_TABLE: list[tuple[int, float, int, str]] = [
    (700, 99.99, 50,       "Top 50 — Government Medical College (Premium)"),
    (680, 99.97, 500,      "Top 500 — Government Medical College (General)"),
    (660, 99.90, 2_000,    "Top 2 000 — Government Medical College"),
    (640, 99.70, 5_000,    "Top 5 000 — Government Medical College"),
    (620, 99.40, 9_000,    "Top 9 000 — Government Medical College"),
    (600, 98.80, 17_000,   "Top 17 000 — Government Medical College (State)"),
    (580, 98.00, 28_000,   "Government / Private Medical College"),
    (560, 96.80, 45_000,   "Private Medical College (High Rank)"),
    (540, 95.00, 70_000,   "Private Medical College"),
    (520, 92.50, 1_00_000, "Private Medical College / Deemed University"),
    (500, 89.00, 1_50_000, "Deemed University / BDS / AYUSH (possible)"),
    (480, 84.00, 2_20_000, "BDS / AYUSH / Veterinary Science"),
    (460, 78.00, 3_00_000, "AYUSH / Allied Health Sciences"),
    (440, 70.00, 4_00_000, "Allied Health Sciences"),
    (420, 60.00, 5_50_000, "Below typical MBBS cut-off"),
    (400, 50.00, 7_00_000, "Below typical MBBS cut-off"),
    (350, 35.00, 9_50_000, "Below typical MBBS cut-off"),
    (300, 20.00, 12_00_000,"Below typical MBBS cut-off"),
    (200, 10.00, 15_00_000,"Below typical MBBS cut-off"),
    (100,  4.00, 18_00_000,"Below typical MBBS cut-off"),
    (0,    1.00, 20_00_000,"Below qualifying threshold"),
]

# Official qualifying percentile cut-offs (approximate, 2024)
_QUALIFYING_CUTOFF: dict[str, int] = {
    "General":    137,   # ~50th percentile for UR
    "OBC":        107,   # ~40th percentile
    "SC/ST":      107,   # ~40th percentile
    "PwD":        121,
}


def predict_neet_rank(marks: int, category: str = "General") -> dict:
    """
    Predict approximate NEET UG rank, percentile, and college tier
    for a given score.

    Args:
        marks    : Raw NEET score (0–720).
        category : 'General', 'OBC', 'SC/ST', or 'PwD'
                   (affects qualifying status note, not rank table).

    Returns a dict with keys:
        marks          : int   — the input score (clamped to 0–720)
        percentile     : float — approximate percentile (0–100)
        estimated_air  : int   — approximate All-India Rank
        tier           : str   — descriptive tier label
        qualifying     : bool  — True if above the category's qualifying cutoff
        qualifying_cutoff : int — cutoff for the given category
        disclaimer     : str   — mandatory disclaimer text
    """
    marks = max(0, min(720, int(marks)))

    percentile = 1.0
    estimated_air = 20_00_000
    tier = "Below qualifying threshold"

    for min_score, pct, air, tier_label in _NEET_RANK_TABLE:
        if marks >= min_score:
            # Linear interpolation within the band to refine the estimate
            next_entry = None
            for entry in _NEET_RANK_TABLE:
                if entry[0] > min_score:
                    next_entry = entry
            if next_entry:
                band_range = next_entry[0] - min_score          # score width
                band_pct_range = next_entry[1] - pct            # percentile width
                band_air_range = air - next_entry[2]            # AIR width
                if band_range > 0:
                    frac = (marks - min_score) / band_range
                    percentile = round(pct + frac * band_pct_range, 2)
                    estimated_air = int(air - frac * band_air_range)
                else:
                    percentile = pct
                    estimated_air = air
            else:
                percentile = pct
                estimated_air = air
            tier = tier_label
            break

    cutoff = _QUALIFYING_CUTOFF.get(category, _QUALIFYING_CUTOFF["General"])
    qualifying = marks >= cutoff

    return {
        "marks":             marks,
        "percentile":        percentile,
        "estimated_air":     estimated_air,
        "tier":              tier,
        "qualifying":        qualifying,
        "qualifying_cutoff": cutoff,
        "disclaimer": (
            "These are APPROXIMATE estimates based on historical NEET UG "
            "2022–2024 data. Official All-India Ranks are determined solely "
            "by the NTA merit list published after each exam. "
            "AI LearnPath does not guarantee rank accuracy."
        ),
    }


def get_college_prospects(marks: int, category: str = "General") -> dict:
    """
    Returns the rank prediction plus a human-readable college prospects summary.
    Wraps predict_neet_rank with an added 'summary' field.
    """
    data = predict_neet_rank(marks, category)
    if data["qualifying"]:
        summary = (
            f"With {marks}/720 (≈{data['percentile']}th percentile, "
            f"AIR ≈{data['estimated_air']:,}), you are likely to qualify. "
            f"Tier: {data['tier']}."
        )
    else:
        summary = (
            f"With {marks}/720 your score is below the approximate qualifying "
            f"cut-off ({data['qualifying_cutoff']}) for the {category} category. "
            "Focused preparation can bridge the gap."
        )
    data["summary"] = summary
    return data
