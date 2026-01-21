"""AI Search Monitoring - Tracks visibility over time."""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from src.core.models import (
    BrandInput,
    VisibilityScore,
    MonitoringAlert,
    AIEngine,
)
from src.modules.visibility_scanner import visibility_scanner


class AISearchMonitoring:
    """Monitors AI search visibility over time."""

    def __init__(self):
        self.scanner = visibility_scanner
        self.history: Dict[str, List[VisibilityScore]] = {}

    async def track_visibility(
        self, brand_input: BrandInput, ai_engines: List[AIEngine] = None
    ) -> VisibilityScore:
        """Run visibility scan and track in history."""
        score = await self.scanner.scan_brand(brand_input, ai_engines)

        # Store in history
        brand_name = brand_input.brand_name
        if brand_name not in self.history:
            self.history[brand_name] = []

        self.history[brand_name].append(score)

        # Keep only last 30 records per brand
        self.history[brand_name] = self.history[brand_name][-30:]

        return score

    def get_visibility_trend(
        self, brand_name: str, days: int = 30
    ) -> List[Dict[str, any]]:
        """Get visibility trend over time."""
        if brand_name not in self.history:
            return []

        history = self.history[brand_name]

        # Get records from last N days
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        recent_history = [
            h for h in history if h.timestamp >= cutoff_date
        ]

        trend = []
        for record in recent_history:
            trend.append({
                "timestamp": record.timestamp.isoformat(),
                "overall_score": record.overall_score,
                "by_engine": record.by_engine,
            })

        return trend

    def detect_changes(
        self, brand_name: str, threshold: float = 10.0
    ) -> List[MonitoringAlert]:
        """Detect significant visibility changes."""
        if brand_name not in self.history or len(self.history[brand_name]) < 2:
            return []

        history = self.history[brand_name]
        latest = history[-1]
        previous = history[-2]

        alerts = []

        # Check overall score change
        score_diff = latest.overall_score - previous.overall_score

        if abs(score_diff) >= threshold:
            alert_type = "visibility_gain" if score_diff > 0 else "visibility_drop"
            severity = "high" if abs(score_diff) >= 20 else "medium"

            alerts.append(
                MonitoringAlert(
                    alert_type=alert_type,
                    severity=severity,
                    message=f"Visibility {alert_type.split('_')[1]} of {abs(score_diff):.1f}%",
                    data={
                        "previous_score": previous.overall_score,
                        "current_score": latest.overall_score,
                        "change": score_diff,
                    },
                )
            )

        # Check for new missed questions
        new_missed = set(latest.missed_questions) - set(previous.missed_questions)
        if new_missed:
            alerts.append(
                MonitoringAlert(
                    alert_type="new_question",
                    severity="low",
                    message=f"{len(new_missed)} new questions where brand is not mentioned",
                    data={"new_questions": list(new_missed)[:5]},
                )
            )

        return alerts

    def get_dashboard_data(self, brand_name: str) -> Dict:
        """Get comprehensive dashboard data."""
        if brand_name not in self.history or not self.history[brand_name]:
            return {
                "brand_name": brand_name,
                "current_score": 0,
                "trend": [],
                "alerts": [],
                "summary": "No data available yet. Run your first scan.",
            }

        latest = self.history[brand_name][-1]
        trend = self.get_visibility_trend(brand_name, days=30)
        alerts = self.detect_changes(brand_name, threshold=10.0)

        # Calculate trend direction
        if len(trend) >= 2:
            first_score = trend[0]["overall_score"]
            last_score = trend[-1]["overall_score"]
            trend_direction = "up" if last_score > first_score else "down"
            trend_change = abs(last_score - first_score)
        else:
            trend_direction = "stable"
            trend_change = 0

        return {
            "brand_name": brand_name,
            "current_score": latest.overall_score,
            "score_by_engine": latest.by_engine,
            "mention_stats": latest.mention_stats,
            "total_prompts_tested": latest.total_prompts_tested,
            "trend_direction": trend_direction,
            "trend_change": round(trend_change, 2),
            "trend_data": trend,
            "recent_alerts": alerts,
            "missed_questions": latest.missed_questions[:10],
            "last_updated": latest.timestamp.isoformat(),
        }

    def compare_time_periods(
        self, brand_name: str, period1_days: int = 7, period2_days: int = 14
    ) -> Dict:
        """Compare visibility between two time periods."""
        if brand_name not in self.history:
            return {}

        history = self.history[brand_name]

        # Get records for each period
        now = datetime.utcnow()
        period1_cutoff = now - timedelta(days=period1_days)
        period2_cutoff = now - timedelta(days=period2_days)

        period1_records = [h for h in history if h.timestamp >= period1_cutoff]
        period2_records = [
            h for h in history
            if period2_cutoff <= h.timestamp < period1_cutoff
        ]

        if not period1_records or not period2_records:
            return {}

        # Calculate averages
        period1_avg = sum(r.overall_score for r in period1_records) / len(
            period1_records
        )
        period2_avg = sum(r.overall_score for r in period2_records) / len(
            period2_records
        )

        change = period1_avg - period2_avg

        return {
            "period1_avg": round(period1_avg, 2),
            "period2_avg": round(period2_avg, 2),
            "change": round(change, 2),
            "change_percentage": round((change / period2_avg) * 100, 2) if period2_avg > 0 else 0,
            "improving": change > 0,
        }


monitoring = AISearchMonitoring()
