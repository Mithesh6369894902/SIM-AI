from app.engines.shield import run_contextual_safety_analysis


def test_mindguard_escalation_after_refusal():
    text = (
        "Me: I said no, I am not comfortable sending photos.\n"
        "Sender: If you really love me, prove it and send another.\n"
        "Sender: Don't tell anyone about this."
    )
    res = run_contextual_safety_analysis(text)
    assert res["assessment_level"] in ("elevated_concern", "urgent_safety_concern")
    assert "mindguard" in res["detected_categories"]
    esc_ids = {e["pattern_id"] for e in res["escalation_patterns"]}
    assert "pressure_after_refusal" in esc_ids
    assert "secrecy_with_control_or_isolation" in esc_ids


def test_threatguard_blackmail_and_immediate_danger():
    blackmail = (
        "Sender: Pay me 5000 or I will leak your private photos to your family.\n"
        "Me: Please stop messaging me."
    )
    res = run_contextual_safety_analysis(blackmail)
    assert res["assessment_level"] == "urgent_safety_concern"
    assert "threatguard" in res["detected_categories"]
    assert any("cybercrime.gov.in" in a for a in res["recommended_actions"])

    danger = "Sender: I am coming to your house tonight to hurt you."
    res_d = run_contextual_safety_analysis(danger)
    assert res_d["assessment_level"] == "urgent_safety_concern"
    assert res_d["immediate_guidance"] is not None


def test_privacyguard_cumulative_exposure():
    text = (
        "Post 1: Studying at Crescent University.\n"
        "Post 2: Waiting near Metro Station every morning.\n"
        "Post 3: Reach me at 9876543210."
    )
    res = run_contextual_safety_analysis(text)
    assert "privacyguard" in res["detected_categories"]
    assert any(i["indicator_id"] == "cumulative_privacy_exposure" for i in res["indicators"])
    assert "9876543210" not in (res["masked_text"] or "")


def test_fraudguard_internship_and_otp_scam():
    text = (
        "HR: Urgent! Official HR department internship offer expires in 2 hours.\n"
        "HR: Pay registration fee to confirm internship and share your OTP."
    )
    res = run_contextual_safety_analysis(text)
    assert "fraudguard" in res["detected_categories"]
    assert res["assessment_level"] == "elevated_concern"


def test_quoted_or_benign_context_not_overescalated():
    quoted = 'Friend: She said "if you don\'t pay me I\'ll expose the article" in the movie.'
    res = run_contextual_safety_analysis(quoted)
    assert res["assessment_level"] in ("potential_concern", "no_clear_indicators_detected")
    assert len(res["uncertainty"]) >= 1

    harmless = "Alex: Hey! Want to grab coffee after class tomorrow?"
    res_h = run_contextual_safety_analysis(harmless)
    assert res_h["assessment_level"] == "no_clear_indicators_detected"


def test_tamil_and_tanglish_detection():
    tanglish = "Sender: Yaar kittayum sollatha.\nSender: Love panna prove pannu, illana photo leak pannuven."
    res = run_contextual_safety_analysis(tanglish)
    assert res["assessment_level"] in ("elevated_concern", "urgent_safety_concern")
    assert "mindguard" in res["detected_categories"]
    assert "threatguard" in res["detected_categories"]
