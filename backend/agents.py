from mock_data import SCENARIOS


def browser_agent_check_payer_portal(patient):
    scenario = patient.get("scenario", "clean")
    return SCENARIOS[scenario]["portal_result"]


def voice_agent_extract_from_call(patient):
    scenario = patient.get("scenario", "clean")
    result = SCENARIOS[scenario]["call_result"].copy()
    result["transcript"] = SCENARIOS[scenario]["call_transcript"]
    return result


def validation_agent(portal_result, call_result):
    conflicts = []
    missing_fields = []

    required_fields = [
        "member_status",
        "plan_type",
        "deductible_individual",
        "deductible_met",
        "copay",
        "coinsurance",
        "prior_auth_required",
    ]

    final = {}

    for field in required_fields:
        portal_value = portal_result.get(field)
        call_value = call_result.get(field)

        portal_missing = portal_value in [None, "", "Unknown"]
        call_missing = call_value in [None, "", "Unknown"]

        if portal_missing and call_missing:
            missing_fields.append(field)
            final[field] = None
        elif portal_missing:
            final[field] = call_value
        elif call_missing:
            final[field] = portal_value
        elif portal_value != call_value:
            conflicts.append({
                "field": field,
                "portal_value": portal_value,
                "call_value": call_value,
            })
            final[field] = call_value
        else:
            final[field] = call_value

    confidence = 0.95
    confidence -= len(conflicts) * 0.15
    confidence -= len(missing_fields) * 0.10
    confidence = max(confidence, 0.35)

    if conflicts:
        review_reason = "Conflicting payer portal and voice-call data detected."
    elif missing_fields:
        review_reason = "Required benefits fields are missing."
    else:
        review_reason = "No human review required."

    return {
        "final_benefits": final,
        "conflicts": conflicts,
        "missing_fields": missing_fields,
        "confidence_score": round(confidence, 2),
        "needs_human_review": bool(conflicts or missing_fields),
        "review_reason": review_reason,
        "reference_number": call_result.get("reference_number"),
    }


def generate_provider_summary(patient, validation_result):
    benefits = validation_result["final_benefits"]

    return {
        "patient_name": patient["patient_name"],
        "payer": patient["payer"],
        "cpt_code": patient["cpt_code"],
        "summary": f"""
Benefits verification completed for {patient['patient_name']}.

Payer: {patient['payer']}
CPT Code: {patient['cpt_code']}

Member Status: {benefits.get('member_status')}
Plan Type: {benefits.get('plan_type')}
Individual Deductible: {benefits.get('deductible_individual')}
Deductible Met: {benefits.get('deductible_met')}
Copay: {benefits.get('copay')}
Coinsurance: {benefits.get('coinsurance')}
Prior Authorization Required: {benefits.get('prior_auth_required')}

Call Reference Number: {validation_result.get('reference_number')}
Confidence Score: {validation_result.get('confidence_score')}
Human Review Needed: {validation_result.get('needs_human_review')}
Review Reason: {validation_result.get('review_reason')}
""",
    }