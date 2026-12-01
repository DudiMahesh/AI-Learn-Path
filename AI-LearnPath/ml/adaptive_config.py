"""
Single source of truth for Adaptive Engine thresholds and feature flags.
"""
import os

ADAPTIVE_THRESHOLDS = {
    "reinforce_below": float(os.getenv("ADAPTIVE_REINFORCE_BELOW", "50.0")),
    "advance_above": float(os.getenv("ADAPTIVE_ADVANCE_ABOVE", "75.0")),
}

USE_THOMPSON_SAMPLING = os.getenv("USE_THOMPSON_SAMPLING", "False").strip().lower() in ("1", "true", "yes", "on")
