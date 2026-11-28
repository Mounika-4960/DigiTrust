# DigiTrust — 3-Minute Demo Video Script & Shot Plan

> **Important Note for Recording:** Use the pre-seeded sample assets (`mounika.in`, `@mounika_creates`, `hydcraft.in`) and fictional users (`Mounika Sharma`, `Ravi Kumar`, `Ananya Rao`). Point out the **"Prototype Mode: Identity Verification Simulated"** banner clearly on screen.

---

## 0:00 – 0:25 | Introduce DigiTrust & The Problem
- **Visual:** Start on `http://localhost:3000` showing the DigiTrust Dashboard.
- **Narration:**
  > "Hi, I'm presenting **DigiTrust** — a voice-first digital asset ownership verification and transfer application built for India's creators, freelancers, small businesses, and families. Today, transferring domains, social media channels, or code repositories happens informally over chats and emails, with zero verifiable proof, high fraud risk, and English-only interfaces. DigiTrust fixes this with multilingual voice workflows, proof-backed verification, and explicit recipient consent."

## 0:25 – 0:55 | Show the Dashboard & Language Selection
- **Visual:**
  1. Highlight the 4 KPI cards (`Total Digital Assets`, `Pending Transfers`, `Verified Assets`, `Completed Transfers`), Verification Overview progress bars, Recent Transfer History, and Notifications feed.
  2. Click the Language switcher in the Voice Assistant / Top bar: switch to **తెలుగు (Telugu)**, then **हिंदी (Hindi)**, showing UI labels and voice assistant prompts localize instantly, then switch back to **English** (or keep Telugu/Hindi for the command!).
- **Narration:**
  > "Our dashboard gives an instant overview of registered digital assets, verification progress, and live alerts. Notice the top banner clearly labels that identity verification is simulated for this prototype. On the right is the persistent DigiTrust Voice Assistant supporting English, Telugu, and Hindi — with full browser speech recognition, spoken replies, and a text fallback."

## 0:55 – 1:40 | Perform a Complete Voice-Based Transfer Request
- **Visual:** Click the **Tap Mic to Speak** button (or use text fallback if recording without mic) and run the live multi-turn conversation:
  1. **You:** `"I want to transfer my domain to Ravi."`
  2. **DigiTrust (speaks & displays):** `"Which domain would you like to transfer? Available: mounika.in, hydcraft.in."` (Notice Workflow step updates to `awaiting asset` and Recipient slot shows `Ravi`.)
  3. **You:** `"mounika.in."`
  4. **DigiTrust (speaks & displays):** `"You want to transfer mounika.in to Ravi. Is that correct?"` (Notice Workflow step updates to `awaiting confirmation` and Asset slot shows `mounika.in`.)
  5. **You:** `"Yes."`
  6. **DigiTrust:** Creates Transfer in SQLite, automatically opens **Transfer & Consent**, and speaks the confirmation!
- **Narration:**
  > "Watch how voice actually controls the workflow — not just speech-to-text. DigiTrust tracks the conversation state, asks clarifying questions, confirms the asset and recipient, and creates the live transfer record in SQLite."

## 1:40 – 2:10 | Show Verification & Recipient Acceptance
- **Visual:**
  1. Switch to the **Verification** tab (or click `Open Verification`).
  2. Show the newly created transfer for `mounika.in → Ravi` with sender's simulated ID (`SIM-ID-IN-4821`), downloadable proof document (`mounika_in_registrar_certificate.txt`), and SHA-256 hash.
  3. Click **Approve Verification (Send to Recipient)**.
  4. Switch top-bar Role to **Recipient (Ravi / Ananya)** and open **Transfer & Consent**.
  5. Show the transfer in the **Recipient Consent Inbox** and click **Accept Ownership Transfer**.
- **Narration:**
  > "Before any recipient sees a request, the prototype verifier checks the sender's simulated identity and uploaded proof document. Once approved, switching to the recipient's view lets Ravi review the handover conditions and explicitly accept ownership — completing the transfer."

## 2:10 – 2:35 | Demonstrate an Error (Unclear Speech)
- **Visual:** In the Voice Assistant panel, click **Simulate Unclear Speech** (or speak unclearly / enter `"uhh..."`).
- **Narration:**
  > "Real-world voice systems also face background noise or unclear speech. When DigiTrust receives low-confidence or ambiguous audio, it never guesses or triggers an unintended transfer — instead, it flags the warning, speaks a clear recovery prompt, and offers one-tap suggestions and text fallback."

## 2:35 – 3:00 | Show Transaction History & Impact
- **Visual:** Click **Tracking & Records** -> click the **Completed Records** filter -> click **View Timeline** on the completed `mounika.in` transfer to display the timestamped audit trail and SHA-256 record hash, then return to **Dashboard** showing updated counts.
- **Narration:**
  > "Finally, under Tracking & Records, every pending, accepted, rejected, and completed transfer has a full timestamped audit timeline and cryptographic record hash. Built with React, FastAPI, SQLite, and Web Speech API — with zero paid API keys — DigiTrust runs with a single `docker compose up --build` command. Thank you!"
