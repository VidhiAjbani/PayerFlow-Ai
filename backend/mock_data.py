SCENARIOS = {
    "clean": {
        "portal_result": {
            "payer": "Aetna",
            "member_status": "Active",
            "plan_type": "PPO",
            "deductible_individual": "$1,500",
            "deductible_met": "$420",
            "copay": "$35",
            "coinsurance": "20%",
            "prior_auth_required": "Unknown",
            "source": "payer_portal"
        },
        "call_transcript": """
AI Agent: I am calling to verify benefits for Sarah Johnson, DOB 04/12/1988, member ID AET123456.
Payer Rep: The member is active under a PPO plan.
AI Agent: Can you confirm deductible, copay, coinsurance, and prior authorization requirement for CPT 97110?
Payer Rep: The individual deductible is $1,500 and $420 has been met. Specialist copay is $35.
Payer Rep: Coinsurance is 20 percent after deductible.
Payer Rep: Prior authorization is not required for CPT 97110.
AI Agent: Can I get a reference number?
Payer Rep: The call reference number is REF-884921.
""",
        "call_result": {
            "member_status": "Active",
            "plan_type": "PPO",
            "deductible_individual": "$1,500",
            "deductible_met": "$420",
            "copay": "$35",
            "coinsurance": "20%",
            "prior_auth_required": "No",
            "reference_number": "REF-884921",
            "source": "voice_call"
        }
    },

    "conflict": {
        "portal_result": {
            "payer": "Aetna",
            "member_status": "Active",
            "plan_type": "PPO",
            "deductible_individual": "$1,500",
            "deductible_met": "$420",
            "copay": "$35",
            "coinsurance": "20%",
            "prior_auth_required": "Yes",
            "source": "payer_portal"
        },
        "call_transcript": """
AI Agent: I am calling to verify prior authorization for Sarah Johnson, DOB 04/12/1988, member ID AET123456.
Payer Rep: The member is active.
AI Agent: Can you confirm whether prior authorization is required for CPT 97110?
Payer Rep: I am showing that prior authorization is not required for CPT 97110.
AI Agent: Can I get a reference number?
Payer Rep: The call reference number is REF-771230.
""",
        "call_result": {
            "member_status": "Active",
            "plan_type": "PPO",
            "deductible_individual": "$1,500",
            "deductible_met": "$420",
            "copay": "$35",
            "coinsurance": "20%",
            "prior_auth_required": "No",
            "reference_number": "REF-771230",
            "source": "voice_call"
        }
    },

    "missing": {
        "portal_result": {
            "payer": "Aetna",
            "member_status": "Active",
            "plan_type": "PPO",
            "deductible_individual": None,
            "deductible_met": None,
            "copay": "$35",
            "coinsurance": "Unknown",
            "prior_auth_required": "Unknown",
            "source": "payer_portal"
        },
        "call_transcript": """
AI Agent: I am calling to verify benefits for Sarah Johnson.
Payer Rep: Member is active. I can confirm the copay is $35.
Payer Rep: Deductible and coinsurance details are unavailable from this department.
AI Agent: Can you confirm prior authorization requirement?
Payer Rep: I cannot confirm prior authorization from this department.
""",
        "call_result": {
            "member_status": "Active",
            "plan_type": "PPO",
            "deductible_individual": None,
            "deductible_met": None,
            "copay": "$35",
            "coinsurance": None,
            "prior_auth_required": None,
            "reference_number": None,
            "source": "voice_call"
        }
    }
}