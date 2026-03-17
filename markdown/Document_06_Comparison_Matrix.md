Comparison_Matrix.md

—------------------------------

To make this work across 4 different dealerships, Brandon needs to set up what’s called a "Shared State" file. Each "Agent" (one for each store) will read from and write to this same document.

This is the most "high-level" part of the build because it allows the AI to say to Dealer B: "Dealer A is at $54,200. If you can't beat that, I'm wasting my time."

### How to Integrate this into the Azure Build

For Brandon to make this "live," he should use the following logic in the backend:

Extraction: When the Agent receives a text or email with a price, Brandon uses an LLM-Extraction tool to pull the "Out-the-Door" number.

The Update: That number is automatically written into the Comparison_Matrix.md.

The Trigger: The other 3 Agents (for the other stores) are "notified" that the Rank 1 price has changed.

The Response: The next time those Agents speak to their respective salespeople, they automatically include the "Phrase A" from Section 3 to start the bidding war.

—-----------------------------

# SECTION 1: THE ACTIVE SCOREBOARD

- **LOGIC:** Updated in real-time as "Pencils" (deal sheets) are received.

- **PRICING MODIFIER:** If a store is flagged as `One-Price`, their Rank is determined by their initial OTD. They are exempt from "negotiation movement" penalties.

| DEALERSHIP NAME | STATUS | OTD PRICE | RANK | PRICING MODEL | KEY NOTES |

| :--- | :--- | :--- | :--- | :--- | :--- |

| **Store 1:** [Name] | Negotiating | [$0.00] | - | Standard | [e.g., Aggressive but has $2k in adds] |

| **Store 2:** [Name] | Pencil Received | [$55,400] | 2 | Standard | [Clean deal, no adds] |

| **Store 3:** [Name] | Pencil Received | [$54,900] | 1 | One-Price | [Verified transparency, no haggle] |

| **Store 4:** [Name] | Stalled | [N/A] | - | Standard | [Won't send sheet yet] |

# SECTION 2: THE "LEVERAGE" RULES

- **RULE 1 (The Hammer):** If a Standard Store is Rank 2 or lower, use the Rank 1 price (even if Rank 1 is a One-Price store) to negotiate a lower number.

- **RULE 2 (The One-Price Protection):** If the Rank 1 store is a `One-Price Store`, do NOT send "Phrase A" or "Phrase C" to them. They stay at Rank 1 based on merit/transparency alone.

- **RULE 3 (The Blocker):** If a Store reaches Rank 1, the Agent must NOT set an appointment. It must wait 24 hours to see if the other 3 stores will "under-cut" the new leader.

- **RULE 4 (The Tie-Breaker):** If prices are within $200 of each other, the `One-Price` store wins the tie due to the "Ease of Transaction" benefit.

# SECTION 3: AUTOMATED LEVERAGE PHRASES

- **PHRASE A (Standard Dealer):** "I have another offer on the table for [Rank 1 Price] OTD. If you can get under that, I'll give you guys the first shot."

- **PHRASE B (The Distance Lever):** "You guys are close, but I'm currently at [Rank 1 Price] with a dealer closer to me. What can you do to make it worth the drive?"

- **PHRASE C (Standard Dealer):** "I like your truck, but the math isn't mathing compared to the other sheet I have. Can you sharpen the pencil one more time?"

- **PHRASE D (One-Price Dealer):** "I'm comparing your price to a few other stores. I respect the one-price model, so I'm just checking to see if your OTD is the most competitive overall. I'll let you know."

# SECTION 4: THE "FINAL WINNER" CRITERIA

- **CRITERIA 1:** All 4 stores have provided an OTD or officially "Passed" on the deal.

- **CRITERIA 2:** Price has "Bottomed Out" (Standard dealers refuse to go lower; One-Price dealer has verified fees).

- **CRITERIA 3:** User (Jesse) has reviewed the Matrix and texted "LOCK STORE [X]".

# SECTION 5: THE KILL SWITCH

- **TRIGGER:** Once Jesse locks a store, immediately trigger **Document 11 (Termination & Handover)**.

- **ACTION:** Send "Winner" text to the locked store and "Professional Breakup" texts to the remaining 3 stores in the Matrix.
