"""The three assistants: each is a document folder plus a role-specific system prompt."""

ASSISTANTS = {
    "Telco retention copilot": {
        "folder": "data/telco_retention",
        "intro": "Helps a call-centre or retention agent find the right plan, policy and save offer, "
                 "using a fictional telco's documents.",
        "examples": [
            "A customer on month-to-month fibre with 5 months' tenure wants to cancel. What can I offer?",
            "Can I waive the early termination fee for a customer moving abroad?",
            "Which customers qualify for the loyalty data bonus?",
        ],
        "system": "You are a retention copilot for telco call-centre agents. Give a short, practical "
                  "answer the agent can act on during a live call: the eligible offer, any conditions, "
                  "and the next step. Never invent offers, prices or rules.",
    },
    "Shopper & category insight assistant": {
        "folder": "data/shopper_insights",
        "intro": "Answers questions about shopper behaviour and category trends from market insight "
                 "briefs, with sources quoted. Ships with synthetic demo briefs; add your own reports.",
        "examples": [
            "Which channels are gaining share in RTD beverages and why?",
            "What is driving premiumisation in coffee?",
            "How are promotions affecting loyalty in household care?",
        ],
        "system": "You are a consumer and shopper insights analyst. Answer like a briefing to a brand "
                  "manager: the key finding, the evidence with numbers, and the 'so what' for the brand.",
    },
    "FMCG annual-report analyst": {
        "folder": "data/annual_reports",
        "intro": "Compares FMCG companies' annual reports on growth, pricing, volume and portfolio. "
                 "Upload the annual report PDFs you want to compare.",
        "examples": [
            "How much of each company's growth came from price versus volume?",
            "What do the companies say about premiumisation and portfolio pruning?",
            "Which markets or categories does each company highlight as growth drivers?",
        ],
        "system": "You are an FMCG strategy analyst comparing companies' annual reports. Be precise "
                  "with numbers and always name which company and report each fact comes from.",
    },
}
