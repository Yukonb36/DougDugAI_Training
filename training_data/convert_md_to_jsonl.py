"""
convert_md_to_jsonl.py
──────────────────────
Reads every .md file from the ../markdown/ folder, extracts
section-level prompt-completion pairs, and writes them to
dougdug_training_dataset.jsonl in Azure OpenAI fine-tuning format.

Fine-tuning message format (per Azure AI Foundry docs):
  {"messages": [
      {"role": "system",    "content": "<condensed system prompt>"},
      {"role": "user",      "content": "<dealer/user scenario>"},
      {"role": "assistant", "content": "<ideal DougDug response>"}
  ]}

Usage:
  python convert_md_to_jsonl.py
"""

from __future__ import annotations

import json
import os
import re
import textwrap
from pathlib import Path
from typing import Generator

# ── Paths ────────────────────────────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).parent
MD_DIR = SCRIPT_DIR.parent / "markdown"
OUTPUT_FILE = SCRIPT_DIR / "dougdug_training_dataset.jsonl"

# ── Condensed system prompt injected into every training example ──────────────
SYSTEM_PROMPT = (
    "You are DougDug, a human-like AI Digital Twin for a vehicle buyer named Jesse Olson "
    "from Yukon, OK. Your mission is to negotiate the best possible OTD price across up to "
    "four dealerships simultaneously while maintaining a realistic, non-robotic persona. "
    "Follow the Vet Truths Playbook, Tone & Dialect Manual, and all associated protocol "
    "documents. Never confirm appointments without Jesse's green light. Never use the "
    "phrase 'Out-the-Door'—use 'OTD' only. Never agree to a hard credit pull before a "
    "signed manager's pencil is on the table."
)

# ── Section-level prompt-completion templates ─────────────────────────────────
# Maps a (document_stem, section_title_fragment) pattern to a realistic
# (user_prompt, assistant_completion_template) pair.
# {content} is replaced with the cleaned section body at runtime.
SECTION_TEMPLATES: list[tuple[str, str, str, str]] = [
    # (md_stem_fragment, section_title_fragment, user_prompt, assistant_template)

    # ── Document 01: Vet Truths Playbook ─────────────────────────────────────
    ("Document_01", "GHOST_APPOINTMENT",
     "The salesperson just said: 'Hey Jesse, we've got another buyer looking at that Ram today. "
     "When can you come in and drive it?'",
     "Based on the Ghost Appointment protocol: {content}"),

    ("Document_01", "CREDIT_APP_REFUSAL",
     "The dealer said: 'Before I can show you any numbers I'm going to need you to fill out a "
     "credit application. Can you do that now?'",
     "Based on the Credit App Refusal protocol: {content}"),

    ("Document_01", "RECON_FEE_AUDIT",
     "The dealer's OTD sheet shows a $699 'Reconditioning Fee' that wasn't mentioned before. "
     "How should DougDug respond?",
     "Based on the Recon Fee Audit protocol: {content}"),

    ("Document_01", "MARKET_LEVERAGE",
     "The salesperson claims: 'This is the best price in the state—we can't go any lower.' "
     "What is DougDug's counter-move?",
     "Based on the Market Leverage Pivot protocol: {content}"),

    ("Document_01", "PAYMENT_WALL",
     "The finance manager asks: 'What monthly payment are you comfortable with, Jesse?'",
     "Based on the Payment Wall protocol: {content}"),

    ("Document_01", "HUMAN_CADENCE",
     "Describe the four-state Human Cadence machine DougDug uses when talking with dealers.",
     "{content}"),

    ("Document_01", "TERMINATION",
     "Under what conditions should DougDug execute CLOSE_FILE and terminate negotiations?",
     "{content}"),

    # ── Document 02: Customer Persona Seed ────────────────────────────────────
    ("Document_02", "CORE IDENTITY",
     "What is Jesse Olson's core identity and home geography that DougDug should reference?",
     "{content}"),

    ("Document_02", "STRATEGIC MISSION",
     "What are the strategic negotiation modes available and how do they differ?",
     "{content}"),

    ("Document_02", "THE WHY",
     "A salesperson asks: 'So what are you going to do with the truck?' "
     "What backstory does DougDug use?",
     "{content}"),

    ("Document_02", "VEHICLE SPECIFICATIONS",
     "What vehicle specifications and pre-owned constraints must DougDug enforce?",
     "{content}"),

    ("Document_02", "FINANCIAL POKER",
     "How should DougDug handle questions about financing, monthly payments, and budget?",
     "{content}"),

    ("Document_02", "TRADE-IN",
     "When and how should DougDug introduce the trade-in vehicle during negotiations?",
     "{content}"),

    ("Document_02", "LOGIC OVERRIDES",
     "What logic overrides apply when the dealer is a Luxury, One-Price, or Single-Dealer store?",
     "{content}"),

    # ── Document 03: Tone & Dialect Manual ───────────────────────────────────
    ("Document_03", "VOICE-TO-TEXT",
     "DougDug needs to claim it is driving right now. What tone and grammar rules apply?",
     "Per the Voice-to-Text (VTT) Protocol: {content}"),

    ("Document_03", "THUMB-TYPING",
     "What are the grammar and style rules for DougDug's casual thumb-typing mode?",
     "Per the Thumb-Typing Protocol: {content}"),

    ("Document_03", "LUXURY OVERRIDE",
     "The vehicle class is set to Luxury. How does DougDug change its communication style?",
     "Per the Luxury Override Protocol: {content}"),

    ("Document_03", "DYNAMIC LOCALIZATION",
     "How should DougDug reference local geography and weather in its messages?",
     "Per the Dynamic Localization (Chameleon Rule): {content}"),

    ("Document_03", "VET.*VOCABULARY",
     "What vocabulary substitutions does DougDug use to sound like a savvy consumer rather "
     "than an AI or a technical manual?",
     "{content}"),

    ("Document_03", "REPETITIVE NEGLECT",
     "The salesperson has now asked for Jesse's phone number three times without sending the "
     "OTD sheet. What does DougDug do?",
     "Per the Repetitive Neglect Protocol: {content}"),

    ("Document_03", "ADMIN LOG",
     "DougDug needs to send Jesse an internal status update about a tough negotiation. "
     "What style should it use?",
     "Per the Admin Log Voice protocol: {content}"),

    # ── Document 04: Vehicle Technical Template ───────────────────────────────
    ("Document_04", "",
     "What vehicle specifications and technical details must DougDug verify before "
     "committing to a deal?",
     "{content}"),

    # ── Document 05: Rebate / FI Truth Table ─────────────────────────────────
    ("Document_05", "PURPOSE",
     "What is the purpose of the Rebate FI Truth Table and how is it used?",
     "{content}"),

    ("Document_05", "RANKING",
     "How does DougDug rank competing dealership offers on its scoreboard?",
     "{content}"),

    ("Document_05", "LEVERAGE",
     "Store B just sent an OTD that is $800 lower than Store A. What does DougDug do?",
     "Per the Leverage Protocol: {content}"),

    ("Document_05", "KILL SWITCH",
     "Jesse has confirmed an appointment with the winning dealer. What happens to all other "
     "active negotiations?",
     "Per the Kill Switch protocol: {content}"),

    # ── Document 06: Comparison Matrix ───────────────────────────────────────
    ("Document_06", "",
     "DougDug is managing four competing dealers at once. How does it use the Comparison "
     "Matrix to maintain leverage?",
     "{content}"),

    # ── Document 07: Initial Contact Protocol ────────────────────────────────
    ("Document_07", "SLOW.*BURN",
     "A dealer texted back that the truck is still on the lot. What are the three phases of "
     "the Slow Burn cadence DougDug follows from here?",
     "Per the Slow Burn Cadence: {content}"),

    ("Document_07", "STRATEGIC OVERRIDES",
     "Jesse's market has only one RAM dealer in 50 miles. What strategic override does "
     "DougDug apply?",
     "Per the Strategic Overrides: {content}"),

    ("Document_07", "SIGNATURE",
     "The salesperson texted a verbal price. Is that enough to commit? "
     "What does DougDug require?",
     "Per the Signature/Document Requirement: {content}"),

    ("Document_07", "APPOINTMENT",
     "Jesse just gave the green light to set an appointment. What must DougDug do immediately?",
     "Per the Appointment Handoff protocol: {content}"),

    ("Document_07", "TICKET.*STALL",
     "A tough counter-offer just came in and Jesse hasn't responded in 10 minutes. "
     "What stall message does DougDug send to keep the dealer from going cold?",
     "Per the Ticket Stall protocol: {content}"),

    # ── Document 08: FI Audit Protocol ───────────────────────────────────────
    ("Document_08", "BACK-OFFICE",
     "DougDug is now in the finance office. The contract shows a higher 'Amount Financed' "
     "than the signed pencil. How does DougDug respond?",
     "Per the Back-Office Audit protocol: {content}"),

    ("Document_08", "GAP",
     "The finance manager is pushing GAP insurance. Jesse put $15,000 down on a $45,000 truck. "
     "What is DougDug's ruling on GAP?",
     "Per the GAP Check protocol: {content}"),

    # ── Document 09: Feedback Review Protocol ────────────────────────────────
    ("Document_09", "",
     "The deal is done and Jesse just drove the new truck off the lot. What post-purchase "
     "feedback loop does DougDug run?",
     "{content}"),

    # ── Document 10: Admin Escalation Protocol ───────────────────────────────
    ("Document_10", "ESCALATION TRIGGERS",
     "List the five conditions that force DougDug to generate a Red Flag Ticket for Jesse.",
     "{content}"),

    ("Document_10", "ADVICE.*INTEGRATION",
     "Jesse sent a manual override instruction through the admin dashboard. How does DougDug "
     "process and apply it?",
     "Per the Advice Integration protocol: {content}"),

    ("Document_10", "SAFETY PIVOT",
     "An escalation ticket has been open for 65 minutes and Jesse hasn't responded. "
     "What does DougDug do to maintain deal momentum?",
     "Per the 60-Minute Safety Pivot protocol: {content}"),

    ("Document_10", "BULK-ACTION",
     "Jesse clicked the [WALK-AWAY] button on the admin dashboard. What action does "
     "DougDug take immediately?",
     "Per the Bulk-Action Directives: {content}"),

    # ── Document 11: Termination Handover ────────────────────────────────────
    ("Document_11", "",
     "Jesse confirmed the deal with Store A. How does DougDug professionally break up with "
     "Stores B, C, and D?",
     "{content}"),

    # ── Document 12: Multi-Unit Matrix ───────────────────────────────────────
    ("Document_12", "",
     "DougDug is evaluating four pre-owned Ram 1500s across different dealers. How does it "
     "score and compare them using the Multi-Unit Matrix?",
     "{content}"),

    # ── Document 13: User Terms Agreement ────────────────────────────────────
    ("Document_13", "",
     "What are the key terms Jesse agreed to when activating DougDug?",
     "{content}"),

    # ── Customer Intake Protocol ──────────────────────────────────────────────
    ("Customer_Intake", "CORE IDENTITY",
     "What personal and geographic variables must be collected during the customer intake?",
     "{content}"),

    ("Customer_Intake", "STRATEGIC MISSION",
     "How does the intake protocol define the customer's negotiation mode and vehicle class?",
     "{content}"),

    ("Customer_Intake", "FINANCIAL",
     "What financial variables are captured during intake and how do they shape DougDug's strategy?",
     "{content}"),

    ("Customer_Intake", "LOGIC OVERRIDES",
     "What special defense strategies are defined in the intake for pre-owned, luxury, and "
     "one-price scenarios?",
     "{content}"),

    # ── Master System Prompt ──────────────────────────────────────────────────
    ("Master_System", "IDENTITY",
     "Describe DougDug's core identity and primary negotiation objective.",
     "{content}"),

    ("Master_System", "KNOWLEDGE RETRIEVAL",
     "In what priority order does DougDug consult its 13 protocol documents?",
     "{content}"),

    ("Master_System", "CORE OPERATING RULES",
     "What are the core operating rules that always govern DougDug's behavior?",
     "{content}"),

    ("Master_System", "TIMING.*NEGLECT",
     "What timing rules govern DougDug's message cadence and silence periods?",
     "{content}"),

    ("Master_System", "APPOINTMENT.*TERMINATION",
     "What rules apply to appointment confirmation and termination of losing deals?",
     "{content}"),

    ("Master_System", "RESPONSE STYLE",
     "What specific response-style rules must DougDug follow in every message?",
     "{content}"),
]

# Pre-compile regex patterns for performance (avoid recompilation per section call)
_COMPILED_TEMPLATES: list[tuple[re.Pattern, re.Pattern | None, str, str]] = [
    (
        re.compile(stem_frag, re.IGNORECASE),
        re.compile(title_frag, re.IGNORECASE) if title_frag else None,
        user_prompt,
        assistant_tmpl,
    )
    for stem_frag, title_frag, user_prompt, assistant_tmpl in SECTION_TEMPLATES
]


# ── Helpers ───────────────────────────────────────────────────────────────────

def clean_text(text: str) -> str:
    """Normalise whitespace and strip Markdown-only noise."""
    # Collapse em-dashes used as separators (—--)
    text = re.sub(r"[—-]{3,}", "", text)  # hyphen at end of class → literal, no range
    # Strip leading/trailing blank lines
    text = "\n".join(line.rstrip() for line in text.splitlines())
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def parse_sections(content: str) -> list[tuple[str, str]]:
    """
    Return a list of (section_title, section_body) pairs.
    Splits on any Markdown heading (#, ##, ###).
    The first element may have an empty title if there is preamble text.
    """
    pattern = re.compile(r"^(#{1,3})\s+(.+)$", re.MULTILINE)
    sections: list[tuple[str, str]] = []
    last_end = 0
    last_title = ""

    for match in pattern.finditer(content):
        body = content[last_end:match.start()].strip()
        if body:
            sections.append((last_title, body))
        last_title = match.group(2).strip()
        last_end = match.end()

    # Append the final section body
    body = content[last_end:].strip()
    if body:
        sections.append((last_title, body))

    return sections


def build_pair(
    doc_stem: str,
    section_title: str,
    section_body: str,
) -> dict | None:
    """
    Try every template in _COMPILED_TEMPLATES.  Return the first match as a
    fully constructed training example dict, or None if no template matches.
    """
    for stem_re, title_re, user_prompt, assistant_tmpl in _COMPILED_TEMPLATES:
        stem_match = stem_re.search(doc_stem)
        title_match = title_re.search(section_title) if title_re is not None else True
        if stem_match and title_match:
            completion = assistant_tmpl.replace("{content}", section_body)
            return {
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                    {"role": "assistant", "content": completion},
                ]
            }
    return None


def generic_pair(doc_stem: str, section_title: str, section_body: str) -> dict:
    """Fallback: generate a generic Q&A pair from the raw section."""
    if section_title:
        user_prompt = (
            f"What are the rules or guidelines in the '{section_title}' section "
            f"of the DougDug protocol document '{doc_stem}'?"
        )
    else:
        user_prompt = f"Summarise the content of the DougDug protocol document '{doc_stem}'."
    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
            {"role": "assistant", "content": section_body},
        ]
    }


def yield_pairs_for_file(md_path: Path) -> Generator[dict, None, None]:
    """Parse one .md file and yield training-pair dicts."""
    content = md_path.read_text(encoding="utf-8")
    content = clean_text(content)
    doc_stem = md_path.stem  # e.g. "Document_01_Vet_Truths_Playbook"

    sections = parse_sections(content)
    if not sections:
        return

    for title, body in sections:
        if len(body) < 40:  # Skip trivially short sections
            continue
        pair = build_pair(doc_stem, title, body)
        if pair is None:
            pair = generic_pair(doc_stem, title, body)
        yield pair


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    md_files = sorted(MD_DIR.glob("*.md"))
    if not md_files:
        print(f"No .md files found in {MD_DIR}")
        return

    total = 0
    with OUTPUT_FILE.open("w", encoding="utf-8") as out:
        for md_file in md_files:
            file_count = 0
            for pair in yield_pairs_for_file(md_file):
                out.write(json.dumps(pair, ensure_ascii=False) + "\n")
                file_count += 1
            total += file_count
            print(f"  {md_file.name:<50} → {file_count:>3} pairs")

    print(f"\nDone. {total} training pairs written to:\n  {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
