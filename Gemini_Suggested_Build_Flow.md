### 1. The "Front-of-House" (The User Interface)

This is what the customer sees. It must feel like a premium shopping tool.

The Search Engine: A "Google-style" bar that calls the MarketCheck API.

Features: Filters for Price, Miles, and "Negotiability Score" (a custom DougDug metric).

The "Battle Desk": Once a user picks 1–3 cars, they move to this dashboard. It shows a side-by-side comparison of the active negotiations.

Status Lights: Green (Negotiating), Yellow (Awaiting Dealer), Red (Fee Detected).

The Proxy Inbox: A clean text-thread view where the user can "peek" at what the AI is saying to the dealer in real-time.

### 2. The "Brains" (The Azure Agent Logic)

This is the hidden engine where your 13 MD Protocols live.

The Protocol Engine: An Azure Logic App that "holds" the conversation state. It knows if the AI is currently in "The Battle" (MD 09) or "The Close" (MD 12).

The Dialect Filter: A specialized layer that ensures every outbound text uses your "Veteran Truth" Oklahoma voice (Doc 04).

The Fee Auditor: A specific sub-agent that scans dealer PDFs or texts for keywords like "Protection Package," "Doc Fee," or "Nitrogen."

### 3. The "Communication Hub" (The Pipes)

This is how the AI actually touches the outside world.

Lead Injector (Middleware): Uses LeadsBridge or LeadSync. When the user clicks "Negotiate," this pushes the ADF/XML data into the dealer's CRM.

Number Pool: Powered by Azure Communication Services (ACS). It assigns a unique local number to each user, so the dealer thinks they are texting a local buyer.

The "Human-in-the-Loop" Switch: A "Panic Button" for you, Jesse. If a dealer asks a question the AI can’t handle, the system alerts you to "Take the Wheel."

### 4. The "Data Vault" (The Memory)

The "Dealer Blacklist": A database that tracks which dealerships are "AI-friendly" vs. those that refuse to talk to agents.

The OTD Archive: Saves every successful "Out-the-Door" sheet. This allows your AI to tell a dealer: "I just got a similar truck for $2,000 less in Edmond; you need to match it."

### The "Functional Flow" (How it works in 30 seconds)

User searches for a 2025 F-150 in the app.

App pulls live inventory from the API.

User pays $10 to "Negotiate" this specific truck.

Middleware injects a lead into the dealer's CRM.

Azure Agent gets a text back from the dealer.

Azure Agent runs your 13 Protocols and begins the "Price Battle."
