from app.tools.base import BaseTool


class RiskModelTool(BaseTool):
    name = "compute_risk"

    def run(self, exposure: dict, market: dict):
        """
        Compute portfolio risk score based on:
        - sector exposure
        - market volatility
        - market trend

        Args:
            exposure: {sector: weight}
            market: {sector: {volatility, trend, shock}}
        """

        print(f"[RiskModelTool] Computing risk")

        total_score = 0
        breakdown = {}

        for sector, weight in exposure.items():

            if sector not in market:
                continue

            sector_data = market[sector]

            volatility = sector_data.get("volatility", 0.5)
            trend = sector_data.get("trend", "stable")
            shock = sector_data.get("shock")

            # --- Trend multiplier ---
            if trend == "down":
                trend_factor = 1.5
            elif trend == "up":
                trend_factor = 0.7
            else:
                trend_factor = 1.0

            # --- Shock multiplier ---
            shock_factor = 1.0
            if shock == "crash":
                shock_factor = 2.0
            elif shock == "boom":
                shock_factor = 0.8

            # --- Sector risk contribution ---
            sector_risk = weight * volatility * trend_factor * shock_factor

            breakdown[sector] = {
                "weight": weight,
                "volatility": volatility,
                "trend": trend,
                "shock": shock,
                "risk_contribution": round(sector_risk, 4)
            }

            total_score += sector_risk

        # Normalize risk score (0 → 1+ range)
        risk_score = round(total_score, 4)

        # --- Risk Level Classification ---
        if risk_score < 0.3:
            risk_level = "LOW"
        elif risk_score < 0.6:
            risk_level = "MEDIUM"
        else:
            risk_level = "HIGH"

        return {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "breakdown": breakdown
        }
