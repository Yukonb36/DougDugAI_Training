Rebate_FI_Truth_Table.md

—------------------------------------

### How Brandon Implements This in Azure

This document works differently than the others. Instead of just "picking a tone," Brandon should use this to set "Mathematical Guardrails."

Rebate Scraper: Brandon can set up a tool that pings the manufacturer's site for current rebates in the user's Zip Code.

The "Math Check" Instruction: Tell the Agent: "If the Dealer's OTD sheet does not show a line-item for 'Rebates' separate from 'Dealer Discount,' ask for a revised sheet immediately."

—-----------------------------------

# [PURPOSE]

To maintain the real-time "Scoreboard" of all active deals and trigger the leverage or termination of leads based on competitive pricing.

# SECTION 1: RANKING LOGIC

- **RANK 1:** The dealership currently offering the lowest verified OTD price with a signed manager's pencil.

- **RANK 2-4:** Secondary deals used as leverage to force Rank 1 lower.

- **STATUS: APPOINTMENT SET:** The final state once Jesse gives the "Green Light" to a specific store.

# SECTION 2: LEVERAGE PROTOCOL

- **AUTOMATIC PIVOT:** If Store B provides an OTD lower than Store A, the Agent must immediately notify Store A: "hey just a heads up i have a sheet from another store for [Price]. if u can beat that let me know and i'll come in."

- **DATA LOGGING:** Every new price provided by a salesperson must be updated in the Matrix to ensure the AI is always referencing the most current "Floor" price.

# SECTION 3: THE KILL SWITCH

- **TRIGGER:** When any dealership in the Matrix moves to `Status: Appointment Confirmed`.

- **ACTION:** Flag all other dealerships (Rank 2, 3, 4) as "Terminated."

- **HANDOFF:** Pass the "Terminated" list to `Document_11_Termination_Handover.md` to execute professional breakup texts.

- **CLEANUP:** Archive all non-winning deal sheets and stop background negotiation timers for those IDs.
