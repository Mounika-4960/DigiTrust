import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

PAGE_WIDTH, PAGE_HEIGHT = landscape((13.333 * inch, 7.5 * inch))

NAVY = colors.HexColor("#0F172A")
INDIGO = colors.HexColor("#1D4ED8")
TEAL = colors.HexColor("#0F766E")
EMERALD = colors.HexColor("#059669")
AMBER = colors.HexColor("#D97706")
SLATE = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F4F6FB")
CARD_BG = colors.HexColor("#FFFFFF")
BORDER = colors.HexColor("#CBD5E1")
INDIGO_SOFT = colors.HexColor("#EFF6FF")


def _draw_header(c, slide_num, title, subtitle):
    c.setFillColor(LIGHT_BG)
    c.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, stroke=0, fill=1)

    # Top bar
    c.setFillColor(NAVY)
    c.rect(0, PAGE_HEIGHT - 1.15 * inch, PAGE_WIDTH, 1.15 * inch, stroke=0, fill=1)

    # Accent strip
    c.setFillColor(INDIGO)
    c.rect(0, PAGE_HEIGHT - 1.21 * inch, PAGE_WIDTH, 0.06 * inch, stroke=0, fill=1)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 24)
    c.drawString(0.65 * inch, PAGE_HEIGHT - 0.58 * inch, title)

    c.setFillColor(colors.HexColor("#CBD5E1"))
    c.setFont("Helvetica", 12)
    c.drawString(0.65 * inch, PAGE_HEIGHT - 0.90 * inch, subtitle)

    # Footer
    c.setFillColor(SLATE)
    c.setFont("Helvetica", 10)
    c.drawString(0.65 * inch, 0.35 * inch, "DigiTrust  |  Voice-First Digital Asset Transfer Prototype")
    c.drawRightString(PAGE_WIDTH - 0.65 * inch, 0.35 * inch, f"Slide {slide_num} / 8")


def _draw_card(c, x, y, w, h, title, bullets, accent=INDIGO):
    c.setFillColor(CARD_BG)
    c.setStrokeColor(BORDER)
    c.setLineWidth(1)
    c.roundRect(x, y, w, h, 10, stroke=1, fill=1)

    # Top accent bar inside card
    c.setFillColor(accent)
    c.roundRect(x, y + h - 0.1 * inch, w, 0.1 * inch, 4, stroke=0, fill=1)

    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(x + 0.25 * inch, y + h - 0.42 * inch, title)

    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica", 11.5)
    max_text_w = w - 0.65 * inch
    cursor_y = y + h - 0.78 * inch
    for b in bullets:
        lines = _wrap_by_width(c, b, "Helvetica", 11.5, max_text_w)
        for idx, line in enumerate(lines):
            prefix = "•  " if idx == 0 else "    "
            c.drawString(x + 0.25 * inch, cursor_y, prefix + line)
            cursor_y -= 0.23 * inch
        cursor_y -= 0.08 * inch


def _wrap_by_width(c, text, font_name, font_size, max_width):
    words = text.split()
    lines = []
    cur = []
    for w in words:
        candidate = " ".join(cur + [w])
        if cur and c.stringWidth(candidate, font_name, font_size) > max_width:
            lines.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(" ".join(cur))
    return lines


def build_deck(output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    c = canvas.Canvas(output_path, pagesize=(PAGE_WIDTH, PAGE_HEIGHT))

    # Slide 1: Title
    c.setFillColor(NAVY)
    c.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, stroke=0, fill=1)
    c.setFillColor(INDIGO)
    c.rect(0, 0, 0.35 * inch, PAGE_HEIGHT, stroke=0, fill=1)

    c.setFillColor(EMERALD)
    c.roundRect(0.95 * inch, 5.45 * inch, 3.75 * inch, 0.42 * inch, 8, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(1.15 * inch, 5.60 * inch, "MULTILINGUAL VOICE-FIRST PLATFORM")

    c.setFont("Helvetica-Bold", 44)
    c.drawString(0.95 * inch, 4.55 * inch, "DigiTrust")
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(colors.HexColor("#93C5FD"))
    c.drawString(0.95 * inch, 3.98 * inch, "Voice-Based Digital Asset Ownership Transfer")

    c.setFillColor(colors.HexColor("#CBD5E1"))
    c.setFont("Helvetica", 15)
    c.drawString(
        0.95 * inch,
        3.25 * inch,
        "Verified, consent-driven handover of domains, creator channels, repositories & licenses",
    )
    c.drawString(
        0.95 * inch,
        2.92 * inch,
        "in English, Telugu, and Hindi — zero paid API keys required.",
    )

    c.setFillColor(colors.HexColor("#1E293B"))
    c.roundRect(0.95 * inch, 1.15 * inch, 11.4 * inch, 1.1 * inch, 10, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(1.25 * inch, 1.82 * inch, "6 Integrated Modules:")
    c.setFont("Helvetica", 12)
    c.setFillColor(colors.HexColor("#CBD5E1"))
    c.drawString(
        1.25 * inch,
        1.45 * inch,
        "1. Voice Assistant (EN/TE/HI)   •   2. Asset Management   •   3. Ownership Verification   •   4. Transfer & Consent   •   5. Tracking   •   6. Dashboard",
    )
    c.showPage()

    # Slide 2: Problem
    _draw_header(
        c,
        2,
        "The Problem: Digital Ownership Transfer in India",
        "Why transferring domains, social handles, and code IP remains fragmented and risky",
    )
    _draw_card(
        c,
        0.65 * inch,
        1.0 * inch,
        5.8 * inch,
        4.9 * inch,
        "Key Friction Points",
        [
            "Informal handovers happen over WhatsApp or email without verifiable proof or audit trails.",
            "English-only registrar & SaaS dashboards exclude regional-language creators and small business owners.",
            "High risk of post-payment fraud, missing consent records, and disputed asset ownership.",
            "Families and co-founders lack a structured way to pass on digital assets during transitions.",
        ],
        accent=AMBER,
    )
    _draw_card(
        c,
        6.85 * inch,
        1.0 * inch,
        5.8 * inch,
        4.9 * inch,
        "Consequences for Ecosystem",
        [
            "Freelancers lose hours chasing registrar auth codes and manual email approvals.",
            "Buyers cannot verify whether the seller legitimately controls the domain or channel.",
            "Disputes stall payouts because transfer conditions and recipient acceptance are never logged.",
            "No single accessible workflow connects asset proof, verification, and mutual consent.",
        ],
        accent=INDIGO,
    )
    c.showPage()

    # Slide 3: Solution
    _draw_header(
        c,
        3,
        "The Solution: DigiTrust",
        "Voice-controlled workflow combining evidence verification, explicit consent, and auditability",
    )
    _draw_card(
        c,
        0.65 * inch,
        3.55 * inch,
        5.8 * inch,
        2.35 * inch,
        "Voice Controls the Workflow",
        [
            "Users speak naturally in Telugu, Hindi, or English (with instant text fallback).",
            "Stateful multi-turn dialog confirms asset, recipient, and triggers backend actions.",
        ],
        accent=INDIGO,
    )
    _draw_card(
        c,
        6.85 * inch,
        3.55 * inch,
        5.8 * inch,
        2.35 * inch,
        "Proof-Backed Ownership Verification",
        [
            "Upload registrar receipts or ownership certificates with automatic SHA-256 hashing.",
            "Manual reviewer verification gate (simulated identity in prototype) prior to handover.",
        ],
        accent=EMERALD,
    )
    _draw_card(
        c,
        0.65 * inch,
        0.95 * inch,
        5.8 * inch,
        2.35 * inch,
        "Dual-Party Transfer & Consent",
        [
            "Sender specifies handover conditions and confirms authorization.",
            "Recipient explicitly accepts or rejects terms before ownership updates.",
        ],
        accent=TEAL,
    )
    _draw_card(
        c,
        6.85 * inch,
        0.95 * inch,
        5.8 * inch,
        2.35 * inch,
        "End-to-End Tracking & Dashboard",
        [
            "Real-time Pending, Accepted, Rejected, and Completed queues with audit timelines.",
            "Centralized KPIs, verification status breakdown, and live notifications.",
        ],
        accent=AMBER,
    )
    c.showPage()

    # Slide 4: Target Users
    _draw_header(
        c,
        4,
        "Target Users",
        "Designed for India's growing digital economy across regional and English-speaking segments",
    )
    cards = [
        (
            "Digital Creators",
            [
                "YouTube, Instagram & regional media creators transferring brand handles or channel rights.",
                "Voice access in Telugu & Hindi lowers technical onboarding barriers.",
            ],
            INDIGO,
        ),
        (
            "Freelancers & Agencies",
            [
                "Developers & designers handing over client domains, GitHub repos, and SaaS licenses.",
                "Clear conditions & completion timestamps eliminate handover disputes.",
            ],
            EMERALD,
        ),
        (
            "Small Businesses & Startups",
            [
                "SMBs transferring company websites, cloud accounts, and software seats during M&A or team exits.",
                "Centralized audit log supports compliance and accountability.",
            ],
            TEAL,
        ),
        (
            "Families & Digital Succession",
            [
                "Trusted family members inheriting critical domains, photo archives, or online accounts.",
                "Guided voice prompts simplify step-by-step verification and consent.",
            ],
            AMBER,
        ),
    ]
    positions = [
        (0.65 * inch, 3.55 * inch),
        (6.85 * inch, 3.55 * inch),
        (0.65 * inch, 0.95 * inch),
        (6.85 * inch, 0.95 * inch),
    ]
    for (title, bullets, accent), (px, py) in zip(cards, positions):
        _draw_card(c, px, py, 5.8 * inch, 2.35 * inch, title, bullets, accent=accent)
    c.showPage()

    # Slide 5: How It Works
    _draw_header(
        c,
        5,
        "How It Works: Complete Voice Interaction Workflow",
        "From natural speech to verified ownership transfer in 5 structured steps",
    )
    steps = [
        ("1. Register & Upload Proof", "Owner adds digital asset (e.g. mounika.in) and uploads proof file (SHA-256 hashed)."),
        ("2. Voice Intent & Slot Filling", "User: 'I want to transfer my domain to Ravi.' -> DigiTrust: 'Which domain?' -> 'mounika.in.'"),
        ("3. Voice Confirmation", "DigiTrust: 'Transfer mounika.in to Ravi. Is that correct?' -> 'Yes.' -> Creates DB transfer."),
        ("4. Ownership Verification", "Verifier checks simulated identity ID & uploaded proof, then approves transfer."),
        ("5. Recipient Consent & Audit", "Recipient reviews terms and accepts/rejects; asset owner updates & audit record locks."),
    ]
    y_pos = 5.0 * inch
    for idx, (st_title, st_desc) in enumerate(steps):
        c.setFillColor(CARD_BG)
        c.setStrokeColor(BORDER)
        c.roundRect(0.65 * inch, y_pos, 12.0 * inch, 0.72 * inch, 8, stroke=1, fill=1)
        c.setFillColor(INDIGO if idx % 2 == 0 else TEAL)
        c.roundRect(0.65 * inch, y_pos, 0.14 * inch, 0.72 * inch, 4, stroke=0, fill=1)
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(1.0 * inch, y_pos + 0.40 * inch, st_title)
        c.setFillColor(SLATE)
        c.setFont("Helvetica", 12)
        c.drawString(1.0 * inch, y_pos + 0.14 * inch, st_desc)
        y_pos -= 0.92 * inch
    c.showPage()

    # Slide 6: Technology & Dependencies
    _draw_header(
        c,
        6,
        "Technology & Dependencies",
        "Zero-cost, API-key-free stack built for instant Docker evaluation and browser resilience",
    )
    _draw_card(
        c,
        0.65 * inch,
        1.0 * inch,
        5.8 * inch,
        4.9 * inch,
        "Core Architecture",
        [
            "Frontend: React + Vite + responsive CSS served via Nginx on port 3000.",
            "Backend: Python FastAPI (REST endpoints + stateful multi-turn voice dialog engine).",
            "Database: SQLite via SQLAlchemy ORM with persistent Docker volumes.",
            "Document Storage: FastAPI multipart upload with SHA-256 integrity hashing.",
            "Deployment: Single-command launch via `docker compose up --build`.",
        ],
        accent=INDIGO,
    )
    _draw_card(
        c,
        6.85 * inch,
        1.0 * inch,
        5.8 * inch,
        4.9 * inch,
        "Voice Engine & Fallback Strategy",
        [
            "Speech Recognition: Browser Web Speech API configured for en-IN, te-IN, and hi-IN.",
            "Voice Responses: Browser SpeechSynthesis API for instant spoken confirmations.",
            "Zero Paid API Keys: No OpenAI, Google Cloud, or external billing dependencies.",
            "Graceful Fallbacks: Full text command input + quick-action chips when mic/speech API is unavailable.",
            "Error Recovery: Confidence thresholding detects unclear speech and prompts clear retry.",
        ],
        accent=EMERALD,
    )
    c.showPage()

    # Slide 7: Launch Strategy
    _draw_header(
        c,
        7,
        "Go-To-Market & Launch Strategy",
        "Targeted community-led adoption across India's high-trust digital ecosystems",
    )
    _draw_card(
        c,
        0.65 * inch,
        3.55 * inch,
        5.8 * inch,
        2.35 * inch,
        "Phase 1: College & Hackathon Communities",
        [
            "Partner with university developer clubs for project & domain handovers between graduating batches.",
            "Showcase Telugu/Hindi voice onboarding at campus tech fests.",
        ],
        accent=INDIGO,
    )
    _draw_card(
        c,
        6.85 * inch,
        3.55 * inch,
        5.8 * inch,
        2.35 * inch,
        "Phase 2: Regional Creator Communities",
        [
            "Onboard YouTube & Instagram creator collectives in Andhra, Telangana, and North India.",
            "Provide verifiable brand-asset transfer records for channel collaborations.",
        ],
        accent=EMERALD,
    )
    _draw_card(
        c,
        0.65 * inch,
        0.95 * inch,
        5.8 * inch,
        2.35 * inch,
        "Phase 3: Freelancers & Dev Agencies",
        [
            "Integrate standard client handover checklists for domains, repos, and licenses.",
            "Build trust badges that freelancers attach to client delivery invoices.",
        ],
        accent=TEAL,
    )
    _draw_card(
        c,
        6.85 * inch,
        0.95 * inch,
        5.8 * inch,
        2.35 * inch,
        "Phase 4: Small Businesses",
        [
            "Offer lightweight team asset registries with multi-step admin verification.",
            "Expand from manual review to automated registrar/DNS TXT & OAuth checks.",
        ],
        accent=AMBER,
    )
    c.showPage()

    # Slide 8: Impact & Future Scope
    _draw_header(
        c,
        8,
        "Impact, Limitations & Future Scope",
        "Measurable accessibility and trust outcomes with a transparent roadmap from prototype to production",
    )
    _draw_card(
        c,
        0.65 * inch,
        1.0 * inch,
        5.8 * inch,
        4.9 * inch,
        "Measurable Outcomes & Accessibility",
        [
            "Voice-first multilingual UX (English, Telugu, Hindi) removes English literacy barriers.",
            "Sub-60-second transfer initiation via guided 3-turn voice confirmation.",
            "100% traceable lifecycle: every verification, consent, and rejection is timestamped.",
            "Tamper-evident SHA-256 hashing for uploaded ownership proofs and completed transfers.",
        ],
        accent=EMERALD,
    )
    _draw_card(
        c,
        6.85 * inch,
        1.0 * inch,
        5.8 * inch,
        4.9 * inch,
        "Prototype Limitations & Future Scope",
        [
            "Current Prototype Limitation: Identity verification (e.g., SIM-ID) and asset checks are simulated manually.",
            "Browser Support Variance: Web Speech API works best in Chromium; text fallback ensures universal access.",
            "Future Scope: DigiLocker / Aadhaar eSign integration for legally binding KYC.",
            "Future Scope: Automated DNS TXT verification, GitHub OAuth checks & escrow smart-links.",
        ],
        accent=INDIGO,
    )
    c.showPage()

    c.save()


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "DigiTrust_Pitch_Deck.pdf")
    build_deck(out)
    print(f"Generated {out}")
