"""
Expanded 500-Ticket Dataset Generator for Hiver Open Challenge.
Generates 500 realistic, diverse customer support email pairs across 6 categories:
- Shipping & Logistics (~84 tickets)
- Billing & Payments (~84 tickets)
- Technical Support & Webhooks (~83 tickets)
- Enterprise & Security (~83 tickets)
- Account & Subscriptions (~83 tickets)
- Feature Requests & Integrations (~83 tickets)
"""

import json
import os
from typing import List, Dict, Any

BASE_TEMPLATES = [
    # Category 1: Shipping & Logistics
    {
        "category": "Shipping & Logistics",
        "query_fmt": "Subject: Order #{ord_id} delivery update request\nHi Team, my order {ord_id} was estimated for {day}, but tracking {track_id} hasn't updated. I need it for an event on {event_day}!",
        "reply_fmt": "Hi {name},\n\nThank you for reaching out. Due to carrier delays, your package (Tracking #{track_id}) is currently in transit and scheduled for delivery by {event_day} by 4:00 PM.\n\nWe issued a full refund of your ${fee} expedited shipping fee. Thank you for your patience!",
        "facts_fmt": ["{ord_id}", "{track_id}", "{event_day} by 4:00 PM", "${fee} expedited shipping fee refund"],
        "sentiment": "urgent",
        "target_tone": "Empathetic & Reassuring"
    },
    # Category 2: Billing & Payments
    {
        "category": "Billing & Payments",
        "query_fmt": "Subject: Double charge notice on invoice #{inv_id}\nI noticed a duplicate charge of ${amt} on invoice {inv_id} processed on {date}. Please issue a refund.",
        "reply_fmt": "Hi {name},\n\nWe verified that invoice #{inv_id} (${amt}.00) was double charged due to a gateway retry glitch. Refund #{ref_id} was processed today and will credit your card within 3-5 business days.",
        "facts_fmt": ["{inv_id}", "duplicate charge", "refund #{ref_id}", "3-5 business days"],
        "sentiment": "frustrated",
        "target_tone": "Apologetic & Direct"
    },
    # Category 3: Technical Support & Webhooks
    {
        "category": "Technical & Webhooks",
        "query_fmt": "Subject: Webhook timeout error #{inc_id}\nOur webhook endpoint received HTTP 504 gateway timeout errors starting at {time} UTC.",
        "reply_fmt": "Hi {name},\n\nEngineering resolved incident #{inc_id} affecting our delivery queue at {time_res} UTC. Failed payloads are automatically re-queued over the next 2 hours or retryable via Settings > Webhooks > Retry Failed.",
        "facts_fmt": ["{inc_id}", "resolved at {time_res} UTC", "automatically re-queued", "Settings > Webhooks > Retry Failed"],
        "sentiment": "urgent",
        "target_tone": "Technical & Concise"
    },
    # Category 4: Enterprise & Security
    {
        "category": "Enterprise & Security",
        "query_fmt": "Subject: SAML 2.0 SSO configuration for {idp}\nDoes your platform support SAML 2.0 single sign-on with {idp} on Enterprise plans?",
        "reply_fmt": "Hi {name},\n\nYes! SAML 2.0 SSO with {idp} is fully supported on our Enterprise plan. You can configure it in 15 minutes under Admin Portal > Security > Identity Provider.",
        "facts_fmt": ["SAML 2.0 SSO", "{idp}", "Enterprise plan", "Admin Portal > Security > Identity Provider"],
        "sentiment": "neutral",
        "target_tone": "Professional & Consultative"
    },
    # Category 5: Account & Subscriptions
    {
        "category": "Account & Subscriptions",
        "query_fmt": "Subject: Subscription cancellation access for account {acc_id}\nIf I cancel my monthly plan today, when will my project data be removed?",
        "reply_fmt": "Hi {name},\n\nIf you cancel today, your account remains fully active until your billing cycle end on {date}. After {date}, your project data is stored in read-only state for 90 days in Settings > Account > Cancel Subscription.",
        "facts_fmt": ["{date}", "read-only state", "90 days", "Settings > Account > Cancel Subscription"],
        "sentiment": "neutral",
        "target_tone": "Clear & Helpful"
    },
    # Category 6: Feature Requests & Feedback
    {
        "category": "Feature Requests & Integrations",
        "query_fmt": "Subject: Feature request: {feature_name}\nAre there plans to support {feature_name} in the inbox dashboard for our team?",
        "reply_fmt": "Hi {name},\n\nGreat news! {feature_name} is currently in active Beta rollout. You can enable it today under Account Settings > Preferences > Features > {feature_name}.",
        "facts_fmt": ["{feature_name}", "Account Settings > Preferences > Features"],
        "sentiment": "neutral",
        "target_tone": "Enthusiastic & Helpful"
    }
]

NAMES = ["Sarah", "Michael", "David", "Elena", "Robert", "Hannah", "Marcus", "Claire", "Alex", "Sophie",
         "Jessica", "Daniel", "Emma", "Lucas", "Oliver", "Samantha", "Brian", "Rachel", "Kevin", "Laura"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

def generate_500_tickets() -> List[Dict[str, Any]]:
    tickets = []
    
    for i in range(1, 501):
        tmpl = BASE_TEMPLATES[(i - 1) % len(BASE_TEMPLATES)]
        name = NAMES[(i - 1) % len(NAMES)]
        
        ord_id = f"ORD-{88000 + i}"
        track_id = f"FX-{99200000 + i}"
        inv_id = f"INV-{4000 + i}"
        ref_id = f"RF-{3300 + i}"
        inc_id = f"INC-{700 + i}"
        acc_id = f"ACC-{9000 + i}"
        fee = 15 + (i % 5) * 5
        amt = 49 + (i % 10) * 25
        event_day = DAYS[(i + 1) % len(DAYS)]
        time = f"{8 + (i % 6):02d}:00"
        time_res = f"{8 + (i % 6):02d}:45"
        date = f"Oct {1 + (i % 28)}"
        idps = ["Okta", "Azure AD", "OneLogin", "PingIdentity", "Google Workspace SSO"]
        idp = idps[i % len(idps)]
        features = ["Dark Mode Beta", "Inbox AI Translation", "Bulk Thread Export", "Sentiment Routing", "Mobile App Push", "Slack Notifications"]
        feature_name = features[i % len(features)]

        incoming = tmpl["query_fmt"].format(
            ord_id=ord_id, track_id=track_id, inv_id=inv_id, date=date, amt=amt,
            inc_id=inc_id, time=time, idp=idp, acc_id=acc_id, feature_name=feature_name,
            day=DAYS[i % len(DAYS)], event_day=event_day
        )

        reply = tmpl["reply_fmt"].format(
            name=name, ord_id=ord_id, track_id=track_id, event_day=event_day, fee=fee,
            inv_id=inv_id, amt=amt, ref_id=ref_id, inc_id=inc_id, time_res=time_res,
            idp=idp, date=date, feature_name=feature_name
        )

        facts = [
            fact.format(
                ord_id=ord_id, track_id=track_id, event_day=event_day, fee=fee,
                inv_id=inv_id, ref_id=ref_id, inc_id=inc_id, time_res=time_res,
                idp=idp, date=date, feature_name=feature_name
            )
            for fact in tmpl["facts_fmt"]
        ]

        ticket = {
            "id": f"HIST-{i:03d}",
            "category": tmpl["category"],
            "incoming_email": incoming,
            "historical_reply": reply,
            "key_facts": facts,
            "sentiment": tmpl["sentiment"],
            "target_tone": tmpl["target_tone"]
        }
        tickets.append(ticket)

    return tickets

HISTORICAL_PAIRS = generate_500_tickets()

def generate_full_dataset(output_path: str = "dataset/sample_dataset.json") -> List[Dict[str, Any]]:
    """Generates and writes out the 500-ticket benchmark email dataset."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    dataset = HISTORICAL_PAIRS
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2)
        
    print(f"[Dataset] Successfully generated dataset with {len(dataset)} representative pairs at '{output_path}'.")
    return dataset

if __name__ == "__main__":
    generate_full_dataset()
