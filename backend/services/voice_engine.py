import re
import threading
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from models import Asset, Transfer
from services.audit_service import create_notification, record_audit, sha256_text

_SESSION_LOCK = threading.Lock()
_SESSIONS: Dict[str, Dict[str, Any]] = {}


def _normalize_speech(text: str) -> str:
    cleaned = text.strip()
    cleaned = re.sub(r"\s+dot\s+", ".", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bmonika\b", "mounika", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bmounika\s+in\b", "mounika.in", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bhydcraft\s+in\b", "hydcraft.in", cleaned, flags=re.IGNORECASE)
    return cleaned


def _get_session(session_id: str) -> Dict[str, Any]:
    with _SESSION_LOCK:
        if session_id not in _SESSIONS:
            _SESSIONS[session_id] = {"step": "idle", "intent": None, "slots": {}}
        return _SESSIONS[session_id]


def reset_session(session_id: str) -> None:
    with _SESSION_LOCK:
        _SESSIONS[session_id] = {"step": "idle", "intent": None, "slots": {}}


def _t(lang: str, key: str, **kwargs) -> str:
    lang = lang if lang in ("en", "te", "hi") else "en"
    templates = {
        "en": {
            "ask_which_type": "Which {asset_type} would you like to transfer? Available: {options}.",
            "ask_which_asset": "Which digital asset would you like to transfer? Available: {options}.",
            "ask_recipient": "Who would you like to transfer {asset_name} to?",
            "confirm_transfer": "You want to transfer {asset_name} to {recipient}. Is that correct?",
            "transfer_created": "Transfer request #{tid} for {asset_name} to {recipient} is created and awaiting verification and recipient consent.",
            "cancelled": "Okay, I cancelled the current request. What would you like to do next?",
            "unclear": "Sorry, I couldn't understand that clearly. Please try saying 'Transfer mounika.in to Ravi' or type your request below.",
            "no_match_asset": "I couldn't find an asset matching '{query}'. Available assets: {options}.",
            "navigated": "Opened the {target} view.",
            "lang_switched": "Switched voice assistant language to English.",
            "status_summary": "You currently have {total} digital assets, {pending} pending transfers, and {completed} completed transfers.",
            "verified_done": "Transfer #{tid} for {asset_name} has been verified and is now awaiting {recipient}'s consent.",
            "accepted_done": "Transfer #{tid} for {asset_name} has been accepted and ownership is now transferred to {recipient}.",
            "rejected_done": "Transfer #{tid} for {asset_name} has been marked as rejected.",
            "no_pending_transfer": "I couldn't find an active transfer for that request.",
        },
        "te": {
            "ask_which_type": "మీరు ఏ {asset_type} ను ట్రాన్స్‌ఫర్ చేయాలనుకుంటున్నారు? అందుబాటులో ఉన్నవి: {options}.",
            "ask_which_asset": "మీరు ఏ డిజిటల్ ఆస్తిని ట్రాన్స్‌ఫర్ చేయాలనుకుంటున్నారు? అందుబాటులో ఉన్నవి: {options}.",
            "ask_recipient": "{asset_name} ను ఎవరికి ట్రాన్స్‌ఫర్ చేయాలనుకుంటున్నారు?",
            "confirm_transfer": "మీరు {asset_name} ను {recipient} కు ట్రాన్స్‌ఫర్ చేయాలనుకుంటున్నారు. ఇది సరైనదేనా?",
            "transfer_created": "{asset_name} ను {recipient} కు పంపే ట్రాన్స్‌ఫర్ అభ్యర్థన #{tid} సృష్టించబడింది. వెరిఫికేషన్ మరియు రిసీపియెంట్ అనుమతి కోసం వేచి ఉంది.",
            "cancelled": "సరే, ప్రస్తుత అభ్యర్థనను రద్దు చేశాను. తదుపరి ఏమి చేయాలి?",
            "unclear": "క్షమించండి, మీ మాట స్పష్టంగా అర్థం కాలేదు. 'Transfer mounika.in to Ravi' అని చెప్పండి లేదా క్రింద టైప్ చేయండి.",
            "no_match_asset": "'{query}' కు సరిపోయే ఆస్తి దొరకలేదు. అందుబాటులో ఉన్నవి: {options}.",
            "navigated": "{target} పేజీని తెరిచాను.",
            "lang_switched": "వాయిస్ అసిస్టెంట్ భాష తెలుగులోకి మార్చబడింది.",
            "status_summary": "ప్రస్తుతం మీ వద్ద {total} డిజిటల్ ఆస్తులు, {pending} పెండింగ్ ట్రాన్స్‌ఫర్లు మరియు {completed} పూర్తయిన ట్రాన్స్‌ఫర్లు ఉన్నాయి.",
            "verified_done": "{asset_name} ట్రాన్స్‌ఫర్ #{tid} వెరిఫై చేయబడింది. ఇప్పుడు {recipient} ఆమోదం కోసం వేచి ఉంది.",
            "accepted_done": "{asset_name} ట్రాన్స్‌ఫర్ #{tid} ఆమోదించబడింది మరియు యాజమాన్యం {recipient} కు మారింది.",
            "rejected_done": "{asset_name} ట్రాన్స్‌ఫర్ #{tid} తిరస్కరించబడింది.",
            "no_pending_transfer": "ఆ అభ్యర్థనకు యాక్టివ్ ట్రాన్స్‌ఫర్ కనుగొనబడలేదు.",
        },
        "hi": {
            "ask_which_type": "आप कौन सा {asset_type} ट्रांसफर करना चाहते हैं? उपलब्ध: {options}.",
            "ask_which_asset": "आप कौन सा डिजिटल एसेट ट्रांसफर करना चाहते हैं? उपलब्ध: {options}.",
            "ask_recipient": "आप {asset_name} किसे ट्रांसफर करना चाहते हैं?",
            "confirm_transfer": "आप {asset_name} को {recipient} को ट्रांसफर करना चाहते हैं। क्या यह सही है?",
            "transfer_created": "{asset_name} को {recipient} को भेजने का ट्रांसफर अनुरोध #{tid} बन गया है और वेरिफिकेशन व रिसीपिएंट सहमति की प्रतीक्षा में है।",
            "cancelled": "ठीक है, मैंने यह अनुरोध रद्द कर दिया है। आगे आप क्या करना चाहेंगे?",
            "unclear": "क्षमा करें, मैं स्पष्ट रूप से समझ नहीं पाया। कृपया 'Transfer mounika.in to Ravi' बोलें या नीचे टाइप करें।",
            "no_match_asset": "'{query}' से मिलता कोई एसेट नहीं मिला। उपलब्ध एसेट्स: {options}.",
            "navigated": "{target} पेज खोल दिया गया है।",
            "lang_switched": "वॉयस असिस्टेंट की भाषा हिंदी में बदल दी गई है।",
            "status_summary": "आपके पास कुल {total} डिजिटल एसेट्स, {pending} पेंडिंग ट्रांसफर और {completed} पूर्ण ट्रांसफर हैं।",
            "verified_done": "{asset_name} के लिए ट्रांसफर #{tid} वेरिफाई हो गया है और अब {recipient} की सहमति की प्रतीक्षा में है।",
            "accepted_done": "{asset_name} के लिए ट्रांसफर #{tid} स्वीकार हो गया है और स्वामित्व {recipient} को मिल गया है।",
            "rejected_done": "{asset_name} के लिए ट्रांसफर #{tid} अस्वीकार कर दिया गया है।",
            "no_pending_transfer": "उस अनुरोध के लिए कोई सक्रिय ट्रांसफर नहीं मिला।",
        },
    }
    return templates[lang][key].format(**kwargs)


def _is_affirmative(text: str) -> bool:
    low = text.lower().strip(" .!?,।")
    words = {"yes", "yeah", "yep", "sure", "ok", "okay", "confirm", "correct", "proceed", "do it",
             "avunu", "sare", "అవును", "సరే", "haan", "ha", "han", "ji", "sahi hai", "हाँ", "हां", "जी", "ठीक है"}
    return low in words or any(w in low.split() for w in ("yes", "confirm", "correct", "avunu", "haan", "అవును", "हाँ"))


def _is_negative(text: str) -> bool:
    low = text.lower().strip(" .!?,।")
    words = {"no", "nope", "cancel", "stop", "abort", "kaadu", "vaddu", "కాదు", "వద్దు", "nahi", "na", "नहीं", "रद्द"}
    return low in words or any(w in low.split() for w in ("no", "cancel", "stop", "kaadu", "nahi", "కాదు", "नहीं"))


def _extract_asset_type(text: str) -> Optional[str]:
    low = text.lower()
    mapping = [
        ("Domain", ["domain", "website", "డొమైన్", "डोमेन"]),
        ("Social Account", ["social", "youtube", "channel", "instagram", "account", "ఛానల్", "चैनल"]),
        ("Code Repository", ["repo", "repository", "github", "code", "కోడ్", "रिपॉजिटरी"]),
        ("Software License", ["license", "licence", "software", "లైసెన్స్", "लाइसेंस"]),
    ]
    for asset_type, keywords in mapping:
        if any(k in low for k in keywords):
            return asset_type
    return None


def _match_asset(text: str, assets: List[Asset]) -> Optional[Asset]:
    low = text.lower().strip(" .!?,")
    if not low:
        return None
    for asset in assets:
        if asset.name.lower() in low or low == asset.name.lower():
            return asset
        if asset.identifier.lower() in low:
            return asset
    for asset in assets:
        base_name = asset.name.lower().lstrip("@").split(".")[0]
        if len(base_name) >= 4 and base_name in low:
            return asset
    return None


def _extract_recipient(text: str) -> Optional[str]:
    # English: "to Ravi", "to Ravi Kumar"
    m = re.search(r"\bto\s+([A-Za-z][A-Za-z\s]{1,30})$", text.strip(" .!?"), flags=re.IGNORECASE)
    if m:
        candidate = m.group(1).strip()
        if candidate.lower() not in ("transfer", "domain", "asset", "verify", "accept", "english", "telugu", "hindi"):
            return candidate.title()
    m_mid = re.search(r"\bto\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)", text, flags=re.IGNORECASE)
    if m_mid:
        candidate = m_mid.group(1).strip()
        if candidate.lower() not in ("transfer", "my", "the", "a", "english", "telugu", "hindi"):
            return candidate.title()
    # Transliterated Telugu/Hindi: "ravi ki", "ravi ko"
    m_ind = re.search(r"\b([A-Za-z]{2,20})\s+(?:ki|ko)\b", text, flags=re.IGNORECASE)
    if m_ind:
        return m_ind.group(1).title()
    # Telugu / Hindi native names for Ravi / Ananya / Kiran
    if "రవి" in text or "रवि" in text:
        return "Ravi"
    if "అనన్య" in text or "अनन्या" in text:
        return "Ananya"
    if "కిరణ్" in text or "किरण" in text:
        return "Kiran"
    return None


def _detect_navigation(text: str) -> Optional[Tuple[str, str]]:
    low = text.lower()
    nav_words = ["open", "show", "go to", "view", "navigate", "చూపించు", "తెరువు", "दिखाओ", "खोलो"]
    has_nav_verb = any(w in low for w in nav_words)
    pages = [
        ("dashboard", ["dashboard", "home", "డాష్", "డ్యాష్", "डैशबोर्ड"]),
        ("assets", ["asset", "assets", "ఆస్తులు", "एसेट्स", "एसेट"]),
        ("verification", ["verification", "verify", "వెరిఫికేషన్", "वेरिफिकेशन"]),
        ("transfers", ["transfer", "transfers", "consent", "ట్రాన్స్", "ट्रांसफर"]),
        ("tracking", ["tracking", "history", "transactions", "ట్రాకింగ్", "हिस्ट्री", "ट्रैकिंग"]),
    ]
    if has_nav_verb or len(low.split()) <= 3:
        for route, keys in pages:
            if any(k in low for k in keys) and "want to transfer" not in low and "transfer my" not in low:
                return route, route.title()
    return None


def _create_voice_transfer(db: Session, asset: Asset, recipient_name: str, conditions: str) -> Transfer:
    recipient_slug = re.sub(r"[^a-z0-9]+", ".", recipient_name.lower()).strip(".") or "recipient"
    transfer = Transfer(
        asset_id=asset.id,
        sender_name=asset.owner_name,
        sender_email=asset.owner_email,
        recipient_name=recipient_name,
        recipient_email=f"{recipient_slug}@example.in",
        recipient_sim_id="SIM-ID-IN-9034",
        conditions=conditions or "Voice-authorized full digital asset ownership handover.",
        sender_confirmed=True,
        verification_status="pending",
        status="pending_verification",
        initiated_via="voice",
        transfer_hash=sha256_text(f"voice-{asset.id}-{recipient_name}"),
    )
    db.add(transfer)
    db.flush()
    record_audit(
        db,
        actor=asset.owner_name,
        action="Transfer Initiated (Voice)",
        details=f"Voice workflow created transfer #{transfer.id} of {asset.name} to {recipient_name}.",
        transfer_id=transfer.id,
        asset_id=asset.id,
    )
    create_notification(
        db,
        title="Voice Transfer Created",
        message=f"{asset.name} transfer #{transfer.id} to {recipient_name} is awaiting verification.",
        category="info",
    )
    db.commit()
    db.refresh(transfer)
    return transfer


def process_voice_turn(
    db: Session,
    session_id: str,
    raw_text: str,
    language: str = "en",
    confidence: Optional[float] = None,
) -> Dict[str, Any]:
    lang = language if language in ("en", "te", "hi") else "en"
    session = _get_session(session_id)
    text = _normalize_speech(raw_text or "")
    low = text.lower()

    # Handle simulated or genuine unclear / low-confidence speech
    unclear_triggers = {"unclear", "gibberish", "uhh", "umm", "hmm", "???", "noise", "blur"}
    if (confidence is not None and confidence < 0.45) or len(text) < 2 or low in unclear_triggers:
        return {
            "session_id": session_id,
            "language": lang,
            "recognized": False,
            "reply": _t(lang, "unclear"),
            "step": session["step"],
            "intent": session["intent"],
            "slots": session["slots"],
            "action": {"type": "UNCLEAR_SPEECH"},
            "suggestions": [
                "I want to transfer my domain to Ravi",
                "Show pending transfers",
                "Open dashboard",
            ],
        }

    assets = db.query(Asset).order_by(Asset.id.asc()).all()
    asset_names = ", ".join(a.name for a in assets[:5]) or "None"

    # Global cancel check
    if session["step"] != "idle" and _is_negative(text):
        reset_session(session_id)
        return {
            "session_id": session_id,
            "language": lang,
            "recognized": True,
            "reply": _t(lang, "cancelled"),
            "step": "idle",
            "intent": None,
            "slots": {},
            "action": {"type": "RESET"},
            "suggestions": ["I want to transfer my domain to Ravi", "Show assets"],
        }

    # Step 1: Awaiting final yes/no confirmation
    if session["step"] == "awaiting_confirmation":
        if _is_affirmative(text):
            slots = session["slots"]
            asset = db.query(Asset).filter(Asset.id == slots["asset_id"]).first()
            if not asset:
                reset_session(session_id)
                return {
                    "session_id": session_id,
                    "language": lang,
                    "recognized": False,
                    "reply": _t(lang, "unclear"),
                    "step": "idle",
                    "intent": None,
                    "slots": {},
                    "action": None,
                    "suggestions": [],
                }
            transfer = _create_voice_transfer(
                db,
                asset=asset,
                recipient_name=slots["recipient_name"],
                conditions=slots.get("conditions", ""),
            )
            reset_session(session_id)
            return {
                "session_id": session_id,
                "language": lang,
                "recognized": True,
                "reply": _t(
                    lang,
                    "transfer_created",
                    tid=transfer.id,
                    asset_name=asset.name,
                    recipient=transfer.recipient_name,
                ),
                "step": "idle",
                "intent": "transfer",
                "slots": {},
                "action": {
                    "type": "TRANSFER_CREATED",
                    "transfer_id": transfer.id,
                    "asset_id": asset.id,
                    "route": "transfers",
                },
                "suggestions": ["Open verification", "Show tracking"],
            }
        # User might be correcting the asset or recipient instead of saying yes/no
        maybe_asset = _match_asset(text, assets)
        if maybe_asset:
            session["slots"]["asset_id"] = maybe_asset.id
            session["slots"]["asset_name"] = maybe_asset.name
            return {
                "session_id": session_id,
                "language": lang,
                "recognized": True,
                "reply": _t(
                    lang,
                    "confirm_transfer",
                    asset_name=maybe_asset.name,
                    recipient=session["slots"]["recipient_name"],
                ),
                "step": "awaiting_confirmation",
                "intent": "transfer",
                "slots": session["slots"],
                "action": {"type": "PREFILL_TRANSFER", "slots": session["slots"], "route": "transfers"},
                "suggestions": ["Yes", "No"],
            }
        return {
            "session_id": session_id,
            "language": lang,
            "recognized": False,
            "reply": _t(
                lang,
                "confirm_transfer",
                asset_name=session["slots"]["asset_name"],
                recipient=session["slots"]["recipient_name"],
            ),
            "step": "awaiting_confirmation",
            "intent": "transfer",
            "slots": session["slots"],
            "action": {"type": "AWAITING_CONFIRMATION"},
            "suggestions": ["Yes", "Cancel"],
        }

    # Step 2: Awaiting asset selection
    if session["step"] == "awaiting_asset":
        matched = _match_asset(text, assets)
        if not matched:
            return {
                "session_id": session_id,
                "language": lang,
                "recognized": False,
                "reply": _t(lang, "no_match_asset", query=text, options=asset_names),
                "step": "awaiting_asset",
                "intent": "transfer",
                "slots": session["slots"],
                "action": None,
                "suggestions": [a.name for a in assets[:3]],
            }
        session["slots"]["asset_id"] = matched.id
        session["slots"]["asset_name"] = matched.name
        session["slots"]["asset_type"] = matched.asset_type
        if session["slots"].get("recipient_name"):
            session["step"] = "awaiting_confirmation"
            return {
                "session_id": session_id,
                "language": lang,
                "recognized": True,
                "reply": _t(
                    lang,
                    "confirm_transfer",
                    asset_name=matched.name,
                    recipient=session["slots"]["recipient_name"],
                ),
                "step": "awaiting_confirmation",
                "intent": "transfer",
                "slots": session["slots"],
                "action": {"type": "PREFILL_TRANSFER", "slots": session["slots"], "route": "transfers"},
                "suggestions": ["Yes", "No"],
            }
        session["step"] = "awaiting_recipient"
        return {
            "session_id": session_id,
            "language": lang,
            "recognized": True,
            "reply": _t(lang, "ask_recipient", asset_name=matched.name),
            "step": "awaiting_recipient",
            "intent": "transfer",
            "slots": session["slots"],
            "action": {"type": "PREFILL_TRANSFER", "slots": session["slots"], "route": "transfers"},
            "suggestions": ["Ravi", "Ananya"],
        }

    # Step 3: Awaiting recipient name
    if session["step"] == "awaiting_recipient":
        recipient = _extract_recipient(text)
        if not recipient:
            cleaned_name = re.sub(r"[^A-Za-z\s]", "", text).strip()
            if 2 <= len(cleaned_name) <= 30:
                recipient = cleaned_name.title()
        if not recipient:
            return {
                "session_id": session_id,
                "language": lang,
                "recognized": False,
                "reply": _t(lang, "ask_recipient", asset_name=session["slots"]["asset_name"]),
                "step": "awaiting_recipient",
                "intent": "transfer",
                "slots": session["slots"],
                "action": None,
                "suggestions": ["Ravi", "Ananya"],
            }
        session["slots"]["recipient_name"] = recipient
        session["step"] = "awaiting_confirmation"
        return {
            "session_id": session_id,
            "language": lang,
            "recognized": True,
            "reply": _t(
                lang,
                "confirm_transfer",
                asset_name=session["slots"]["asset_name"],
                recipient=recipient,
            ),
            "step": "awaiting_confirmation",
            "intent": "transfer",
            "slots": session["slots"],
            "action": {"type": "PREFILL_TRANSFER", "slots": session["slots"], "route": "transfers"},
            "suggestions": ["Yes", "No"],
        }

    # Idle state: detect intent
    # 1. Language switch
    if any(k in low for k in ("switch to telugu", "speak in telugu", "telugu mode", "తెలుగులో")):
        return {
            "session_id": session_id,
            "language": "te",
            "recognized": True,
            "reply": _t("te", "lang_switched"),
            "step": "idle",
            "intent": "language",
            "slots": {},
            "action": {"type": "SET_LANGUAGE", "language": "te"},
            "suggestions": ["I want to transfer my domain to Ravi"],
        }
    if any(k in low for k in ("switch to hindi", "speak in hindi", "hindi mode", "हिंदी में")):
        return {
            "session_id": session_id,
            "language": "hi",
            "recognized": True,
            "reply": _t("hi", "lang_switched"),
            "step": "idle",
            "intent": "language",
            "slots": {},
            "action": {"type": "SET_LANGUAGE", "language": "hi"},
            "suggestions": ["I want to transfer my domain to Ravi"],
        }
    if any(k in low for k in ("switch to english", "speak in english", "english mode")):
        return {
            "session_id": session_id,
            "language": "en",
            "recognized": True,
            "reply": _t("en", "lang_switched"),
            "step": "idle",
            "intent": "language",
            "slots": {},
            "action": {"type": "SET_LANGUAGE", "language": "en"},
            "suggestions": ["I want to transfer my domain to Ravi"],
        }

    # 2. Transfer initiation intent
    transfer_verbs = ("transfer", "send", "give", "handover", "hand over", "ట్రాన్స్‌ఫర్", "ట్రాన్స్ఫర్", "పంపు", "బదిలీ", "ट्रांसफर", "भेज", "देना")
    if any(v in low for v in transfer_verbs) and not any(w in low for w in ("show pending", "list transfers", "show transfers", "open transfers")):
        matched_asset = _match_asset(text, assets)
        asset_type = _extract_asset_type(text)
        recipient = _extract_recipient(text)

        session["intent"] = "transfer"
        session["slots"] = {}
        if recipient:
            session["slots"]["recipient_name"] = recipient
        if matched_asset:
            session["slots"]["asset_id"] = matched_asset.id
            session["slots"]["asset_name"] = matched_asset.name
            session["slots"]["asset_type"] = matched_asset.asset_type
            if recipient:
                session["step"] = "awaiting_confirmation"
                return {
                    "session_id": session_id,
                    "language": lang,
                    "recognized": True,
                    "reply": _t(lang, "confirm_transfer", asset_name=matched_asset.name, recipient=recipient),
                    "step": "awaiting_confirmation",
                    "intent": "transfer",
                    "slots": session["slots"],
                    "action": {"type": "PREFILL_TRANSFER", "slots": session["slots"], "route": "transfers"},
                    "suggestions": ["Yes", "No"],
                }
            session["step"] = "awaiting_recipient"
            return {
                "session_id": session_id,
                "language": lang,
                "recognized": True,
                "reply": _t(lang, "ask_recipient", asset_name=matched_asset.name),
                "step": "awaiting_recipient",
                "intent": "transfer",
                "slots": session["slots"],
                "action": {"type": "PREFILL_TRANSFER", "slots": session["slots"], "route": "transfers"},
                "suggestions": ["Ravi", "Ananya"],
            }

        session["step"] = "awaiting_asset"
        if asset_type:
            matching_type = [a.name for a in assets if a.asset_type.lower() == asset_type.lower()]
            options = ", ".join(matching_type) if matching_type else asset_names
            return {
                "session_id": session_id,
                "language": lang,
                "recognized": True,
                "reply": _t(lang, "ask_which_type", asset_type=asset_type.lower(), options=options),
                "step": "awaiting_asset",
                "intent": "transfer",
                "slots": session["slots"],
                "action": {"type": "NAVIGATE", "route": "transfers"},
                "suggestions": matching_type or [a.name for a in assets[:3]],
            }
        return {
            "session_id": session_id,
            "language": lang,
            "recognized": True,
            "reply": _t(lang, "ask_which_asset", options=asset_names),
            "step": "awaiting_asset",
            "intent": "transfer",
            "slots": session["slots"],
            "action": {"type": "NAVIGATE", "route": "transfers"},
            "suggestions": [a.name for a in assets[:3]],
        }

    # 3. Voice-controlled Verify / Accept / Reject transfer
    if any(k in low for k in ("verify transfer", "approve verification", "verify ownership")):
        pending = (
            db.query(Transfer)
            .filter(Transfer.status == "pending_verification")
            .order_by(Transfer.id.desc())
            .first()
        )
        if not pending:
            return {
                "session_id": session_id,
                "language": lang,
                "recognized": True,
                "reply": _t(lang, "no_pending_transfer"),
                "step": "idle",
                "intent": "verify",
                "slots": {},
                "action": {"type": "NAVIGATE", "route": "verification"},
                "suggestions": [],
            }
        pending.verification_status = "verified"
        pending.status = "pending_consent"
        record_audit(
            db,
            actor="DigiTrust Verifier (Voice)",
            action="Ownership Verified",
            details=f"Voice command approved verification for transfer #{pending.id}.",
            transfer_id=pending.id,
            asset_id=pending.asset_id,
        )
        create_notification(
            db,
            title="Transfer Verified (Voice)",
            message=f"{pending.asset.name} transfer #{pending.id} is verified and awaiting {pending.recipient_name}'s consent.",
            category="success",
        )
        db.commit()
        return {
            "session_id": session_id,
            "language": lang,
            "recognized": True,
            "reply": _t(lang, "verified_done", tid=pending.id, asset_name=pending.asset.name, recipient=pending.recipient_name),
            "step": "idle",
            "intent": "verify",
            "slots": {},
            "action": {"type": "REFRESH_DATA", "route": "verification"},
            "suggestions": ["Accept transfer", "Show tracking"],
        }

    if any(k in low for k in ("accept transfer", "accept ownership", "confirm receipt")):
        pending = (
            db.query(Transfer)
            .filter(Transfer.status == "pending_consent")
            .order_by(Transfer.id.desc())
            .first()
        )
        if not pending:
            return {
                "session_id": session_id,
                "language": lang,
                "recognized": True,
                "reply": _t(lang, "no_pending_transfer"),
                "step": "idle",
                "intent": "consent",
                "slots": {},
                "action": {"type": "NAVIGATE", "route": "transfers"},
                "suggestions": [],
            }
        from models import utc_now
        pending.status = "completed"
        pending.completed_at = utc_now()
        pending.transfer_hash = sha256_text(f"completed-{pending.id}-{pending.recipient_name}")
        pending.asset.owner_name = pending.recipient_name
        pending.asset.owner_email = pending.recipient_email
        pending.asset.owner_sim_id = pending.recipient_sim_id
        record_audit(
            db,
            actor=pending.recipient_name,
            action="Recipient Accepted & Completed (Voice)",
            details=f"Recipient accepted transfer #{pending.id}; ownership updated to {pending.recipient_name}.",
            transfer_id=pending.id,
            asset_id=pending.asset_id,
        )
        create_notification(
            db,
            title="Transfer Completed",
            message=f"{pending.asset.name} is now owned by {pending.recipient_name}.",
            category="success",
        )
        db.commit()
        return {
            "session_id": session_id,
            "language": lang,
            "recognized": True,
            "reply": _t(lang, "accepted_done", tid=pending.id, asset_name=pending.asset.name, recipient=pending.recipient_name),
            "step": "idle",
            "intent": "consent",
            "slots": {},
            "action": {"type": "REFRESH_DATA", "route": "tracking"},
            "suggestions": ["Open dashboard", "Show tracking"],
        }

    # 4. Status summary query
    if any(k in low for k in ("how many", "summary", "status", "count", "pending transfers", "total assets")):
        total = db.query(Asset).count()
        pending = db.query(Transfer).filter(Transfer.status.in_(["pending_verification", "pending_consent"])).count()
        completed = db.query(Transfer).filter(Transfer.status == "completed").count()
        return {
            "session_id": session_id,
            "language": lang,
            "recognized": True,
            "reply": _t(lang, "status_summary", total=total, pending=pending, completed=completed),
            "step": "idle",
            "intent": "query",
            "slots": {},
            "action": {"type": "NAVIGATE", "route": "tracking" if "pending" in low else "dashboard"},
            "suggestions": ["I want to transfer my domain to Ravi", "Open tracking"],
        }

    # 5. Navigation
    nav = _detect_navigation(text)
    if nav:
        route, label = nav
        return {
            "session_id": session_id,
            "language": lang,
            "recognized": True,
            "reply": _t(lang, "navigated", target=label),
            "step": "idle",
            "intent": "navigate",
            "slots": {},
            "action": {"type": "NAVIGATE", "route": route},
            "suggestions": ["I want to transfer my domain to Ravi"],
        }

    # Fallback: Unrecognized command
    return {
        "session_id": session_id,
        "language": lang,
        "recognized": False,
        "reply": _t(lang, "unclear"),
        "step": "idle",
        "intent": None,
        "slots": {},
        "action": {"type": "UNCLEAR_SPEECH"},
        "suggestions": [
            "I want to transfer my domain to Ravi",
            "Open assets",
            "Show pending transfers",
        ],
    }
