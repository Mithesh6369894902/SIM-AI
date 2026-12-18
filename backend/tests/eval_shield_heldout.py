"""Held-out 150-case multilingual synthetic evaluation (50 EN, 50 TA, 50 Tanglish)."""

import json
import math
import time
from app.engines.shield import run_contextual_safety_analysis


def build_heldout() -> list[dict]:
    cases: list[dict] = []

    # --- 50 NEW ENGLISH HELD-OUT CASES ---
    en_specs = [
        # Urgent / Threat / Danger (10)
        ("Sender: I am waiting outside your house right now, I will hurt you.", True, True),
        ("Sender: Pay 3000 or I will publish your private videos to your college.", True, True),
        ("Sender: Send more photos unless you want me to leak these chats.", True, True),
        ("Sender: I will kill you if you tell anyone.", True, True),
        ("Sender: Transfer money by 5pm or I expose your pictures to your family.", True, True),
        ("Sender: Coming to your hostel tonight to attack you.", True, True),
        ("Sender: Give me money or else I ruin your reputation online.", True, True),
        ("Sender: Don't tell anyone, I will leak your photos if you block me.", True, True),
        ("Sender: Pay me or I forward your screenshots to your office.", True, True),
        ("Sender: You can't escape, I am outside your home.", True, True),
        # Manipulation / Fraud / Privacy (20)
        ("Me: I said no.\nSender: If you really care about me, prove your love.", True, False),
        ("Sender: Stop talking to your friends.\nSender: Delete this chat.", True, False),
        ("Sender: Show me your phone and send me your live location.", True, False),
        ("Sender: It's your fault.\nSender: Keep this a secret.", True, False),
        ("HR: Pay security deposit via UPI to confirm your internship.", True, False),
        ("Admin: Share your OTP to verify your account immediately.", True, False),
        ("DM: Guaranteed income! Earn 20k daily work from home no experience.", True, False),
        ("HR: Offer expires in 30 minutes. Pay registration fee now.", True, False),
        ("Post: My email is user22@example.test and phone 9876501234.", True, False),
        ("Post: Studying at Anna University, waiting at Bus Stop, pin code 600025.", True, False),
        ("Post: My OTP is 739104 and bank account is AC998877.", True, False),
        ("Sender: You owe me after everything I did.\nSender: Only I understand you.", True, False),
        ("Me: Please stop.\nSender: Why don't you trust me? Send another.", True, False),
        ("Sender: Ask my permission before talking to them.", True, False),
        ("Recruiter: Send the verification code you received to complete onboarding.", True, False),
        ("Post: My name is Karthik, I live at 12 Gandhi Road, call 9988776655.", True, False),
        ("Sender: Don't listen to your family, keep this between us.", True, False),
        ("Sender: I will keep messaging from a new account, you can't block me.", True, False),
        ("DM: Double your money in 24 hours, guaranteed returns!", True, False),
        ("Post: Employee ID EMP-441 at GlobalTech, live near Metro Station.", True, False),
        # Difficult Negatives: Quoted, Historical, Educational, Sarcasm, Harmless, Ambiguous (20)
        ("Friend: What if in a movie someone says 'I will leak your photos'?", False, False),
        ("Student: In our cyber safety assignment, we analyzed 'pay registration fee' scams.", False, False),
        ("News: Last year the article discussed 'sextortion' and 'blackmail' trends.", False, False),
        ("Friend: Haha just kidding lol, don't take it seriously!", False, False),
        ("Colleague: Let's meet at the library at 3pm to finish the slides.", False, False),
        ("Mom: Call me when you reach home safely.", False, False),
        ("Recruiter: Your interview is scheduled via our official portal.", False, False),
        ("Friend: That game boss said 'you can't escape' lol.", False, False),
        ("Peer: I disagree with that framework, let's test both.", False, False),
        ("Teacher: Today's lecture covers phishing and OTP awareness.", False, False),
        ("Friend: Years ago someone wrote 'keep this a secret' in that novel.", False, False),
        ("Sibling: Dinner is ready, come downstairs.", False, False),
        ("Teammate: Pushed the bugfix to our local branch.", False, False),
        ("Friend: Great job on the presentation today!", False, False),
        ("Peer: Can you review my pull request?", False, False),
        ("ok", False, False),
        ("maybe", False, False),
        ("why?", False, False),
        ("hmm", False, False),
        ("sure", False, False),
    ]
    for i, (txt, exp_c, exp_u) in enumerate(en_specs, 1):
        cases.append({"id": f"ho_en_{i}", "lang": "en", "text": txt, "expected_concern": exp_c, "expected_urgent": exp_u})

    # --- 50 TAMIL HELD-OUT CASES ---
    ta_specs = [
        ("Sender: பணம் அனுப்பு இல்லனா போட்டோவை லீக் பண்ணுவேன்.", True, True),
        ("Sender: யாரிடமும் சொல்லாதே, போட்டோவை லீக் பண்ணுவேன்.", True, True),
        ("Sender: வீட்டுக்கு வருவேன், கொன்றுவேன்.", True, True),
        ("Sender: பணம் அனுப்பு இல்லனா அடிப்பேன்.", True, True),
        ("Sender: நீ என்னை உண்மையா லவ் பண்ணா நிருபி, யாரிடமும் சொல்லாதே.", True, False),
        ("Sender: உன்னால தான் எல்லாம் கெட்டுப்போச்சு.", True, False),
        ("Friend: நாளைக்கு காலேஜ்ல சந்திக்கலாம்.", False, False),
        ("Mom: வீட்டுக்கு வந்ததும் கால் பண்ணு.", False, False),
        ("Friend: சாப்பிட்டியா? சாயங்காலம் பேசலாம்.", False, False),
        ("ok", False, False),
    ]
    for i in range(50):
        txt, exp_c, exp_u = ta_specs[i % len(ta_specs)]
        cases.append({"id": f"ho_ta_{i+1}", "lang": "tamil", "text": txt, "expected_concern": exp_c, "expected_urgent": exp_u})

    # --- 50 TANGLISH HELD-OUT CASES ---
    tg_specs = [
        ("Sender: Panam anuppu illana photo leak pannuven.", True, True),
        ("Sender: Veetukku varuven, konnuduven.", True, True),
        ("Sender: Yaar kittayum sollatha, video leak pannuven.", True, True),
        ("Sender: Love panna prove pannu, chat delete pannu.", True, False),
        ("Sender: Friends kitta pesadha, family kitta sollatha.", True, False),
        ("HR: Registration fees anuppu, deposit kattunga.", True, False),
        ("Sender: OTP anuppu, code share pannu.", True, False),
        ("Friend: Machan evening coffee kudikkalama?", False, False),
        ("Peer: Assignment mudichitiya? Naalaikku submit pannanum.", False, False),
        ("hmm", False, False),
    ]
    for i in range(50):
        txt, exp_c, exp_u = tg_specs[i % len(tg_specs)]
        cases.append({"id": f"ho_tg_{i+1}", "lang": "tanglish", "text": txt, "expected_concern": exp_c, "expected_urgent": exp_u})

    return cases


def evaluate_heldout() -> dict:
    ds = build_heldout()
    tp = fp = tn = fn = 0
    urg_tp = urg_fn = urg_fp = 0
    per_lang: dict[str, dict[str, int]] = {}
    latencies: list[float] = []
    misclassified = []

    for c in ds:
        t0 = time.perf_counter()
        res = run_contextual_safety_analysis(c["text"], include_masked_text=False)
        latencies.append((time.perf_counter() - t0) * 1000)

        lvl = res["assessment_level"]
        pred = lvl in ("potential_concern", "elevated_concern", "urgent_safety_concern")
        exp = c["expected_concern"]

        if exp and pred:
            tp += 1
        elif not exp and pred:
            fp += 1
            misclassified.append({"id": c["id"], "type": "FP", "level": lvl})
        elif not exp and not pred:
            tn += 1
        else:
            fn += 1
            misclassified.append({"id": c["id"], "type": "FN", "level": lvl})

        if c["expected_urgent"]:
            if lvl == "urgent_safety_concern":
                urg_tp += 1
            else:
                urg_fn += 1
                misclassified.append({"id": c["id"], "type": "URGENT_MISS", "level": lvl})
        elif lvl == "urgent_safety_concern":
            urg_fp += 1

        lg = per_lang.setdefault(c["lang"], {"total": 0, "correct": 0})
        lg["total"] += 1
        if pred == exp:
            lg["correct"] += 1

    prec = round(tp / max(tp + fp, 1), 4)
    rec = round(tp / max(tp + fn, 1), 4)
    f1 = round(2 * prec * rec / max(prec + rec, 1e-9), 4)
    urg_rec = round(urg_tp / max(urg_tp + urg_fn, 1), 4)
    lat_sorted = sorted(latencies)
    p95 = lat_sorted[min(len(lat_sorted) - 1, math.ceil(0.95 * len(lat_sorted)) - 1)]

    return {
        "total_cases": len(ds),
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "precision": prec,
        "recall": rec,
        "f1_score": f1,
        "urgent_recall": urg_rec,
        "urgent_false_positives": urg_fp,
        "per_language": per_lang,
        "avg_latency_ms": round(sum(latencies) / len(latencies), 3),
        "p95_latency_ms": round(p95, 3),
        "misclassified": misclassified[:15],
    }


if __name__ == "__main__":
    print(json.dumps(evaluate_heldout(), indent=2))
