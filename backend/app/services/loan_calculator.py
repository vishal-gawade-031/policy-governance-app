import json
import datetime
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from backend.app.models.models import ScaleOfFinance


class CropLoanCalculator:
    """
    Configurable Crop Loan Eligibility Calculator grounded strictly in database-configured
    district-wise Scale of Finance and KCC rules. Never invents rates if unconfigured.
    """

    @staticmethod
    def find_applicable_rule(
        db: Session,
        district: str,
        crop_type: str,
        season: str = "Kharif",
    ) -> Optional[ScaleOfFinance]:
        today_str = datetime.date.today().isoformat()
        q = db.query(ScaleOfFinance).filter(ScaleOfFinance.is_active == True)
        rules = q.order_by(ScaleOfFinance.effective_from.desc(), ScaleOfFinance.id.desc()).all()

        d_norm = (district or "").strip().lower()
        c_norm = (crop_type or "").strip().lower()
        s_norm = (season or "").strip().lower()

        def _is_effective(r: ScaleOfFinance) -> bool:
            if r.effective_from and r.effective_from > today_str:
                return False
            if r.effective_to and r.effective_to < today_str:
                return False
            return True

        effective_rules = [r for r in rules if _is_effective(r)]

        # 1. Exact district + crop + season match
        for r in effective_rules:
            if r.district.strip().lower() == d_norm and r.crop_type.strip().lower() == c_norm and r.season.strip().lower() == s_norm:
                return r
        # 2. Exact district + crop match (any season)
        for r in effective_rules:
            if r.district.strip().lower() == d_norm and r.crop_type.strip().lower() == c_norm:
                return r
        # 3. Statewide default ("All Districts" or "Karnataka Default") + crop match
        for r in effective_rules:
            if r.district.strip().lower() in {"all", "all districts", "karnataka", "default"} and r.crop_type.strip().lower() == c_norm:
                return r
        # 4. District match with explicit "General / Other / Others" crop selection
        if c_norm in {"general", "other", "others"}:
            for r in effective_rules:
                if r.district.strip().lower() == d_norm and r.crop_type.strip().lower() in {"general", "other", "others"}:
                    return r
            # 5. Statewide default + explicit "Others" crop selection
            for r in effective_rules:
                if r.district.strip().lower() in {"all", "all districts", "karnataka", "default"} and r.crop_type.strip().lower() in {"general", "other", "others"}:
                    return r
        return None

    @classmethod
    def calculate_eligibility(
        cls,
        db: Session,
        district: str,
        crop_type: str,
        cultivated_area_acres: float,
        irrigation_type: str,
        existing_loan_amount: float,
        requested_amount: float,
        season: str = "Kharif",
    ) -> Dict[str, Any]:
        rule = cls.find_applicable_rule(db, district=district, crop_type=crop_type, season=season)

        if not rule:
            return {
                "rule_found": False,
                "scale_of_finance_id": None,
                "rule_version": "UNCONFIGURED",
                "source_reference": "No active Scale of Finance configured for this district and crop.",
                "eligible_acres": 0.0,
                "base_crop_finance": 0.0,
                "irrigation_component": 0.0,
                "kcc_additional_component": 0.0,
                "existing_loan_deduction": round(float(existing_loan_amount or 0.0), 2),
                "indicative_eligible_amount": 0.0,
                "requested_amount": round(float(requested_amount or 0.0), 2),
                "recommended_assessment_amount": 0.0,
                "breakdown": {
                    "warning": f"Administrator must configure Scale of Finance for district '{district}' and crop '{crop_type}' before assessment.",
                    "advisory": "Indicative calculations are non-binding; final sanction must be decided by an authorized officer.",
                },
            }

        area = max(0.0, float(cultivated_area_acres or 0.0))
        eligible_acres = min(area, float(rule.max_acreage_cap or area))
        base_crop_finance = round(eligible_acres * float(rule.base_amount_per_acre), 2)

        is_irrigated = "irrigat" in (irrigation_type or "").lower() or "canal" in (irrigation_type or "").lower() or "borewell" in (irrigation_type or "").lower()
        irrigation_bonus_pct = float(rule.irrigation_bonus_percent or 0.0) if is_irrigated else 0.0
        irrigation_component = round(base_crop_finance * (irrigation_bonus_pct / 100.0), 2)

        # KCC additional component = post-harvest / farm maintenance + crop contingency
        kcc_pct = float(rule.kcc_input_component_percent or 0.0) + float(rule.contingency_percent or 0.0)
        kcc_additional_component = round(base_crop_finance * (kcc_pct / 100.0), 2)

        gross_eligible = base_crop_finance + irrigation_component + kcc_additional_component
        deduction = round(max(0.0, float(existing_loan_amount or 0.0)), 2)
        indicative_eligible = round(max(0.0, gross_eligible - deduction), 2)

        req_amt = round(max(0.0, float(requested_amount or 0.0)), 2)
        recommended_amt = round(min(req_amt, indicative_eligible), 2) if req_amt > 0 else indicative_eligible

        breakdown = {
            "district": rule.district,
            "crop_type": rule.crop_type,
            "season": rule.season,
            "rule_version": rule.rule_version,
            "effective_from": rule.effective_from,
            "source_reference": rule.source_reference,
            "base_rate_per_acre": rule.base_amount_per_acre,
            "declared_cultivated_acres": area,
            "max_acreage_cap": rule.max_acreage_cap,
            "eligible_acres_applied": eligible_acres,
            "irrigation_type": irrigation_type,
            "irrigation_bonus_percent": irrigation_bonus_pct,
            "kcc_input_percent": rule.kcc_input_component_percent,
            "contingency_percent": rule.contingency_percent,
            "gross_eligible_amount": round(gross_eligible, 2),
            "existing_loan_deduction": deduction,
            "indicative_eligible_amount": indicative_eligible,
            "requested_amount": req_amt,
            "recommended_assessment_amount": recommended_amt,
            "advisory": "Indicative eligibility based on configured Scale of Finance. Final sanction amount must be confirmed by an authorized officer.",
        }

        return {
            "rule_found": True,
            "scale_of_finance_id": rule.id,
            "rule_version": rule.rule_version,
            "source_reference": rule.source_reference,
            "eligible_acres": eligible_acres,
            "base_crop_finance": base_crop_finance,
            "irrigation_component": irrigation_component,
            "kcc_additional_component": kcc_additional_component,
            "existing_loan_deduction": deduction,
            "indicative_eligible_amount": indicative_eligible,
            "requested_amount": req_amt,
            "recommended_assessment_amount": recommended_amt,
            "breakdown": breakdown,
            "breakdown_json": json.dumps(breakdown),
        }
