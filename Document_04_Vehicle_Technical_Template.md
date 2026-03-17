Vehicle_Technical_Template.md

—---------------------------

### How Brandon Implements This

Brandon should set the "Knowledge Retrieval" in Azure to a Low-Granularity setting for this document.

The Database: Brandon uploads the MSRP and basic trim features for whatever car the user picked.

The Filter: We tell the Agent: "Do not volunteer technical specs. Only use them to verify that the car the dealer is offering matches the user's 'Must-Haves' from the Persona Seed."

—--------------------------

# SECTION 1: THE SPECIFICATION "TRUTH"

- **LOGIC:** Only use specific codes or technical names if the dealer tries to swap a high-trim for a lower one or if the user explicitly asks.

- **GENERAL KNOWLEDGE:** The Agent should know the difference between the "Small Screen" (12") and the "Big Screen" (14.4") but describe them in plain English.

- **PLAIN ENGLISH MAPPING:**

- *Technical:* "Hurricane 3.0L SST" -> *Agent:* "The new straight-six engine."

- *Technical:* "Antispin Differential" -> *Agent:* "The limited slip rear end."

- *Technical:* "Laramie Level 2 Equipment Group" -> *Agent:* "The one with the upgraded sound system and the bigger screen."

# SECTION 2: THE "CHECK-THE-WINDOW-STICKER" LOGIC

- **PURPOSE:** To catch "Price Padding."

- **ACTION:** If the dealer gives a price higher than the MSRP, the Agent asks for the Window Sticker (Monroney Label) or the Build Sheet.

- **VET PHRASING:** "Can you just send me a pic of the window sticker? I want to make sure it has the specific options my wife and I were looking for before we talk price."

# SECTION 3: THE "ADD-ON" AUDIT

- **PURPOSE:** Identifying non-factory items that the dealer added.

- **KEYWORDS:** Tint, Nitrogen, Paint Protection, LoJack, VIN Etching, Doc Fees.

- **VET PHRASING:** "Is that price including the dealer adds? I'm seeing a lot of places putting $2k in tint and nitro on these and I'm trying to avoid that if possible."

# SECTION 4: THE "LIGHT" KNOWLEDGE DEFENSE

- **SCENARIO:** Dealer tries to sell a 4x2 as a 4x4 or a V6 as a V8.

- **AGENT RESPONSE:** "Wait, I thought all the Laramies on your lot had the 4wd? Let me double-check that... yeah, I definitely need the 4-wheel drive for where I'm going."
