"""
NetSage AI - Responsible AI Review Manager
Provides human-in-the-loop (HITL) auditing, logging, and metrics computation.
"""

import os
import csv
import datetime
from typing import List, Dict, Any, Optional
import pandas as pd


class ReviewManager:
    """
    Manages the Human-in-the-Loop review log and calculates safety/agreement metrics.
    """

    def __init__(self, log_path: Optional[str] = None):
        if log_path:
            self.log_path = log_path
        else:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.log_path = os.path.join(base_dir, "logs", "responsible_ai.csv")
        
        self._ensure_log_file()

    def _ensure_log_file(self):
        """Ensures that the CSV log file exists with the correct headers."""
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        if not os.path.exists(self.log_path):
            fieldnames = [
                "review_id",
                "timestamp",
                "case_id",
                "symptom",
                "ai_root_cause",
                "ai_confidence",
                "ai_osi_layer",
                "human_decision",
                "corrected_diagnosis",
                "reviewer_comment",
                "reviewer_name",
                "review_status"
            ]
            with open(self.log_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()

    def log_review(
        self,
        case_id: str,
        symptom: str,
        ai_root_cause: str,
        ai_confidence: float,
        ai_osi_layer: str,
        human_decision: str,
        corrected_diagnosis: str,
        reviewer_comment: str,
        reviewer_name: str = "Network Engineer",
        review_status: str = "Live Human Review"
    ) -> Dict[str, Any]:
        """
        Appends a new human review decision to the responsible AI log.
        human_decision must be one of: 'Accepted', 'Edited', 'Rejected'.
        """
        review_id = f"REV-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
        timestamp = datetime.datetime.now().isoformat(timespec="seconds")

        entry = {
            "review_id": review_id,
            "timestamp": timestamp,
            "case_id": case_id or "CUSTOM-CASE",
            "symptom": symptom[:200],
            "ai_root_cause": ai_root_cause,
            "ai_confidence": ai_confidence,
            "ai_osi_layer": ai_osi_layer,
            "human_decision": human_decision,
            "corrected_diagnosis": corrected_diagnosis,
            "reviewer_comment": reviewer_comment,
            "reviewer_name": reviewer_name,
            "review_status": review_status
        }

        with open(self.log_path, "a", newline="", encoding="utf-8") as f:
            fieldnames = list(entry.keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writerow(entry)

        return entry

    def load_reviews(self) -> pd.DataFrame:
        """Loads all review logs into a pandas DataFrame."""
        if not os.path.exists(self.log_path) or os.path.getsize(self.log_path) == 0:
            return pd.DataFrame()
        try:
            return pd.read_csv(self.log_path)
        except Exception:
            return pd.DataFrame()

    def get_metrics(self) -> Dict[str, Any]:
        """Calculates high-level metrics on human reviews."""
        df = self.load_reviews()
        if df.empty:
            return {
                "total_reviews": 0,
                "accepted_count": 0,
                "edited_count": 0,
                "rejected_count": 0,
                "corrections_count": 0,
                "agreement_rate": 0.0,
                "avg_confidence": 0.0
            }

        total = len(df)
        decision_counts = df["human_decision"].value_counts().to_dict()
        accepted = decision_counts.get("Accepted", 0)
        edited = decision_counts.get("Edited", 0)
        rejected = decision_counts.get("Rejected", 0)
        corrections = edited + rejected

        agreement_rate = (accepted / total) * 100.0 if total > 0 else 0.0
        avg_conf = df["ai_confidence"].astype(float).mean() * 100.0 if "ai_confidence" in df else 0.0

        return {
            "total_reviews": total,
            "accepted_count": accepted,
            "edited_count": edited,
            "rejected_count": rejected,
            "corrections_count": corrections,
            "agreement_rate": round(agreement_rate, 1),
            "avg_confidence": round(avg_conf, 1)
        }
