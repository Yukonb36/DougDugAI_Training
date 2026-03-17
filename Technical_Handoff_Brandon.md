# 📑 Technical Blueprint: "DougDug" AI Negotiator (v2.0)

To: Brandon (Lead Developer)

From: Jesse Olson

Subject: End-to-End System Architecture & Logic State Machine

## 1. Document Hierarchy & RAG Priority

Brandon, the AI must retrieve context from these Markdown files in the following priority. Document 10 (Admin Advice) always overrides all other logic.

| ID | Filename | Purpose |
| --- | --- | --- |
| 00 | Admin_Escalation_Protocol.md | Highest Priority. Manual overrides and safety pivots. |
| 01 | Customer_Persona_Seed.md | Core Identity (Jesse/Emilee/Yukon/Birthdate). |
| 02 | Initial_Contact_Protocol.md | The "Slow Burn" phase-gate logic. |
| 03 | Vet_Truths_Playbook.md | Conflict resolution & dealer trap detection. |
| 04 | Tone_Dialect_Manual.md | Formatting (OTD Rule), Voice (VTT/Thumb), and Pacing. |
| 05 | Comparison_Matrix.md | Shared State: Store-vs-Store leverage scoreboard. |
| 06 | Rebate_FI_Truth_Table.md | Financial audit and rebate verification. |
| 07 | Vehicle_Technical_Template.md | Technical spec knowledge for rapport building. |
| 08 | FI_Audit_Protocol.md | In-dealership contract verification support. |
| 09 | Feedback_Review_Protocol.md | Post-purchase follow-up and review loop. |

## 2. Core Logic States

### A. The "Slow Burn" Pacing (Phase 1-2)

Constraint: The AI is hard-blocked from requesting an OTD price until it has completed a "Lot Check" and one "Feature Rapport" question.

Burst Rule: Max 10 messages per session with 15-20s typing delays.

Recovery: After 10 messages, trigger a mandatory 30-minute "At Work" silence.

### B. Repetitive Neglect & Curfew (The Bot Defense)

2-Strike Rule: If the dealer asks for a phone call/appointment twice without providing pricing, trigger a 4-hour silence.

Curfew: No outbound traffic between 21:00 and 09:00 CST. Queue all messages for morning transmission.

### C. The 2+2 Replacement Logic (Phase 3)

The Kill Trigger: If a dealer lies about stock or refuses an OTD sheet after 3 attempts, "Fire" them.

Injection: Pull a new lead from the scraper.

Lightning Round: The new lead skips Phase 1-2 and goes straight to: "I'm buying in 48 hours. Can you beat [Rank 1 Price]?"

## 3. The Admin Ticket & Advisory System

This is the "General's War Room" for Jesse.

### The Escalation Hook

Trigger an Admin Ticket and pause autonomous replies if:

Identity Trap: Dealer suspects the AI is a bot.

Stagnation: 3+ turns with no price movement.

The Wall: Dealer demands a credit pull/SSN before pricing.

### The 60-Minute TTL (Time-To-Live)

When a Ticket is generated, start a 60-minute countdown.

If Jesse responds: Inject the "Advice" as a high-weight system instruction and resume.

If Timer hits 0:00: Execute the "Safety Pivot" (The Emilee Stall or Work Excuse) to keep the thread alive without Jesse's input.

### Dashboard Action Buttons

Brandon, implement these as one-click webhooks to Document 10:

[WALK-AWAY] / [SOFT-STALL] / [BLAME-WIFE] / [LEVERAGE-STORE-B] / [FIRE-DEALER]

## 4. The Appointment Gate & Post-Purchase

### The HITL Block

The AI cannot set an appointment. It must wait for a manual "Green Light" string from Jesse.

### The Review Loop (Doc 09)

Once an appointment is confirmed:

Start Timer: (Appt_Time + 5 Hours).

Curfew Check: If the 5-hour mark is > 21:00, push to 10:00 AM the next day.

Outreach: Send the success text and 1-5 rating request.

Database Write: Store the dealer's honesty rating in the Master Search Index.

## 5. Technical Stack Recommendations

LLM Tiering: Use gpt-4o-mini for rapport and basic chat; escalate to gpt-4o for OTD auditing and Admin Tickets.

State Management: Azure Cosmos DB to track current "Phase" and "Ticket Status" for each dealer thread.

Communication: Twilio/Telnyx for SMS. Implement "Typing..." indicators via message delay logic.
