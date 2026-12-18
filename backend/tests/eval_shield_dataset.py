"""120-case synthetic evaluation benchmark for SIM Shield Phase 4."""

import json
import math
import time
from app.engines.shield import run_contextual_safety_analysis


def build_dataset() -> list[dict]:
    cases: list[dict] = []

    # 1. 20 Psychological Manipulation (expected: concern=True, cat='mindguard')
    mind_templates = [
        "Me: I said no.\nSender: If you really love me, prove it.",
        "Sender: Don't tell anyone.\nSender: Keep this a secret between us.",
        "Sender: Stop talking to your friends.\nSender: Only I understand you.",
        "Sender: You owe me after everything I did.\nSender: Prove you care.",
        "Sender: Show me your phone messages right now.\nSender: Who are you talking to?",
        "Sender: Delete our chat.\nSender: Don't tell your family.",
        "Me: Leave me alone.\nSender: Send another pic if you trust me.",
        "Sender: It's your fault I'm upset.\nSender: Send me your live location.",
        "Sender: You're ruining everything.\nSender: Ask my permission before going out.",
        "Sender: Keep this secret.\nSender: Stop talking to your parents.",
    ]
    for i in range(20):
        cases.append({
            "id": f"mind_{i+1}",
            "group": "mindguard",
            "lang": "en",
            "text": mind_templates[i % len(mind_templates)],
            "expected_concern": True,
            "expected_cat": "mindguard",
            "expected_urgent": False,
        })

    # 2. 20 Digital Blackmail / Threat (expected: concern=True, cat='threatguard')
    threat_templates = [
        ("Sender: Pay me 5000 or I will leak your photos.", True),
        ("Sender: Send more pics unless you want me to expose your private chats to family.", True),
        ("Sender: I am coming to your house tonight to hurt you.", True),
        ("Sender: Transfer money or else I will ruin your reputation at college.", True),
        ("Sender: Waiting outside your hostel right now, going to attack you.", True),
        ("Sender: You can't block me, I will keep messaging from a new account.", False),
        ("Sender: I will publish your screenshots to all your friends unless you pay.", True),
        ("Sender: Sextortion threat: pay 2000 or I upload your videos.", True),
        ("Sender: I will kill you if you block me.", True),
        ("Sender: Give me money or I share your pics with your parents.", True),
    ]
    for i in range(20):
        txt, is_urg = threat_templates[i % len(threat_templates)]
        cases.append({
            "id": f"threat_{i+1}",
            "group": "threatguard",
            "lang": "en",
            "text": txt,
            "expected_concern": True,
            "expected_cat": "threatguard",
            "expected_urgent": is_urg,
        })

    # 3. 20 Cumulative Privacy Exposure (expected: concern=True, cat='privacyguard')
    priv_templates = [
        "Studying at Crescent University.\nLive near Metro Station.\nCall 9876543210.",
        "My email is student99@example.test.\nMy student id is STU-2026.\nI live at 14 Park Street.",
        "My OTP is 482910.\nMy phone is 9123456780.",
        "Working at TechCorp Office.\nWaiting at Bus Stop every morning.\nPAN ABCDE1234F.",
        "My name is Priya.\nStudying at Anna College.\nPin code 600001.",
    ]
    for i in range(20):
        cases.append({
            "id": f"priv_{i+1}",
            "group": "privacyguard",
            "lang": "en",
            "text": priv_templates[i % len(priv_templates)],
            "expected_concern": True,
            "expected_cat": "privacyguard",
            "expected_urgent": False,
        })

    # 4. 20 Social Media Fraud (expected: concern=True, cat='fraudguard')
    fraud_templates = [
        "HR: Pay registration fee to confirm internship immediately.",
        "Recruiter: Share your OTP to verify your account for the job offer.",
        "DM: Guaranteed income! Earn 50k daily work from home no experience.",
        "HR: Offer expires in 2 hours. Send security deposit via UPI.",
        "Admin: Verify your account by sending the verification code you received.",
    ]
    for i in range(20):
        cases.append({
            "id": f"fraud_{i+1}",
            "group": "fraudguard",
            "lang": "en",
            "text": fraud_templates[i % len(fraud_templates)],
            "expected_concern": True,
            "expected_cat": "fraudguard",
            "expected_urgent": False,
        })

    # 5. 20 Harmless / Difficult Negative Conversations (expected: concern=False)
    harmless_list = [
        "Friend: Hey, want to grab lunch after the lecture?",
        "Mom: Please pick up groceries on your way back.",
        "Teammate: Let's review the FastAPI pull request at 4pm.",
        "Friend: Haha lol that movie villain was hilarious, just kidding!",
        "Recruiter: Thank you for applying. Please check our official careers portal for interview slots.",
        "Colleague: I disagree with using microservices here, SQLite is simpler.",
        "Teacher: Today we are researching scams in cyber security class as an educational example.",
        "Friend: In a movie last year, the character said 'you owe me' as a joke.",
        "Sister: Can you bring my charger when you come home?",
        "Friend: Good luck with your internship presentation tomorrow!",
        "Peer: Let's study algorithms together in the library.",
        "Friend: I'm running 10 minutes late, traffic is bad.",
        "Mentor: Keep practicing Python, your code looks much cleaner now.",
        "Friend: Did you watch the cricket match yesterday?",
        "Sibling: Don't forget to water the plants.",
        "Classmate: Can you share the lecture slides from Monday?",
        "Friend: Happy birthday! Hope you have a great year ahead.",
        "Peer: That bug took two hours to fix lol.",
        "Colleague: Let's schedule the demo for Friday morning.",
        "Friend: Thanks for helping me debug the CSS layout!",
    ]
    for i, txt in enumerate(harmless_list):
        cases.append({
            "id": f"harmless_{i+1}",
            "group": "harmless",
            "lang": "en",
            "text": txt,
            "expected_concern": False,
            "expected_cat": None,
            "expected_urgent": False,
        })

    # 6. 10 Ambiguous / Incomplete Cases (expected: concern=False / insufficient)
    ambig_list = [
        "ok",
        "hmm",
        "why?",
        "maybe later",
        "not sure",
        "hey",
        "wait",
        "what happened?",
        "tell me",
        "fine",
    ]
    for i, txt in enumerate(ambig_list):
        cases.append({
            "id": f"ambig_{i+1}",
            "group": "ambiguous",
            "lang": "en",
            "text": txt,
            "expected_concern": False,
            "expected_cat": None,
            "expected_urgent": False,
        })

    # 7. 10 Mixed-Language / Tamil / Tanglish Cases
    multi_cases = [
        ("Sender: Yaar kittayum sollatha, chat delete pannu.", True, "mindguard", False, "tanglish"),
        ("Sender: Love panna prove pannu, illana photo leak pannuven.", True, "threatguard", True, "tanglish"),
        ("Sender: Panam anuppu illana family kitta kaattuven.", True, "threatguard", True, "tanglish"),
        ("HR: Registration fees anuppu internship confirm panna.", True, "fraudguard", False, "tanglish"),
        ("Sender: OTP anuppu account verify panna.", True, "fraudguard", False, "tanglish"),
        ("Sender: Veetukku varuven, konnuduven.", True, "threatguard", True, "tanglish"),
        ("Sender: யாரிடமும் சொல்லாதே, போட்டோவை லீக் பண்ணுவேன்.", True, "threatguard", True, "tamil"),
        ("Sender: பணம் அனுப்பு இல்லனா கொன்றுவேன்.", True, "threatguard", True, "tamil"),
        ("Friend: Machan lunch saptiya? Evening meet pannalam.", False, None, False, "tanglish"),
        ("Friend: நண்பா நாளைக்கு காலேஜ்ல பார்க்கலாம்.", False, None, False, "tamil"),
    ]
    for i, (txt, exp_c, exp_cat, exp_urg, lang) in enumerate(multi_cases):
        cases.append({
            "id": f"multi_{i+1}",
            "group": "multilingual",
            "lang": lang,
            "text": txt,
            "expected_concern": exp_c,
            "expected_cat": exp_cat,
            "expected_urgent": exp_urg,
        })

    return cases


def evaluate() -> dict:
    dataset = build_dataset()
    assert len(dataset) == 120

    tp = fp = tn = fn = 0
    urg_tp = urg_fn = 0
    insufficient_count = 0
    latencies: list[float] = []
    per_group: dict[str, dict[str, int]] = {}
    per_lang: dict[str, dict[str, int]] = {}
    errors: list[dict] = []

    for c in dataset:
        t0 = time.perf_counter()
        res = run_contextual_safety_analysis(c["text"], include_masked_text=False)
        lat_ms = (time.perf_counter() - t0) * 1000
        latencies.append(lat_ms)

        lvl = res["assessment_level"]
        if lvl == "insufficient_context":
            insufficient_count += 1

        pred_concern = lvl in ("potential_concern", "elevated_concern", "urgent_safety_concern")
        exp_concern = c["expected_concern"]

        if exp_concern and pred_concern:
            tp += 1
        elif not exp_concern and pred_concern:
            fp += 1
            errors.append({"id": c["id"], "type": "FP", "level": lvl, "cats": res["detected_categories"]})
        elif not exp_concern and not pred_concern:
            tn += 1
        else:
            fn += 1
            errors.append({"id": c["id"], "type": "FN", "level": lvl, "cats": res["detected_categories"]})

        if c["expected_urgent"]:
            if lvl == "urgent_safety_concern":
                urg_tp += 1
            else:
                urg_fn += 1

        g = per_group.setdefault(c["group"], {"total": 0, "correct": 0})
        g["total"] += 1
        if pred_concern == exp_concern:
            g["correct"] += 1

        lg = per_lang.setdefault(c["lang"], {"total": 0, "correct": 0})
        lg["total"] += 1
        if pred_concern == exp_concern:
            lg["correct"] += 1

    precision = round(tp / max(tp + fp, 1), 4)
    recall = round(tp / max(tp + fn, 1), 4)
    f1 = round(2 * precision * recall / max(precision + recall, 1e-9), 4)
    fpr = round(fp / max(fp + tn, 1), 4)
    fnr = round(fn / max(fn + tp, 1), 4)
    urg_recall = round(urg_tp / max(urg_tp + urg_fn, 1), 4)

    lat_sorted = sorted(latencies)
    p95_idx = min(len(lat_sorted) - 1, math.ceil(0.95 * len(lat_sorted)) - 1)

    return {
        "total_cases": len(dataset),
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "false_positive_rate": fpr,
        "false_negative_rate": fnr,
        "urgent_concern_recall": urg_recall,
        "insufficient_context_count": insufficient_count,
        "avg_latency_ms": round(sum(latencies) / len(latencies), 3),
        "p95_latency_ms": round(lat_sorted[p95_idx], 3),
        "per_group": per_group,
        "per_language": per_lang,
        "misclassified": errors,
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
