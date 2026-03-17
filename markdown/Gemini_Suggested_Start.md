ACT AS: Senior Full-Stack Developer and Product Architect. PROJECT: "DougDug" — An AI-powered automotive negotiation platform.

MISSION: Build a React-based functional prototype for the "Phase 1: Local Beta." Use Tailwind CSS for a professional "Veteran-Owned" aesthetic (Deep Navy, Slate, and Gold accents).

### PHASE 1 CORE FEATURES TO RENDER:

Search-First Landing: A central search bar that simulates a vehicle search. Show a results grid with 3 mockup cards (Image, Year, Make, Model, VIN, Dealer Name, MSRP).

Selection System: Allow users to click "Select for Negotiation" on up to 3 cars.

The 'Battle Desk' Dashboard: Transition to a central hub that contains:

NEW: Dealer Comparison Matrix: A side-by-side table comparing the 3 selected cars. Columns must include: [MSRP] vs [Current Asking Price], [Estimated Hidden Fees], [Market Days Supply (MDS)], and [DougDug Negotiation Strength Score].

Status Badges: "Lead Injected," "Price Battle Active," "Fee Alert!" or "Price Locked."

AI Negotiation Log: A side-panel chat window showing a simulated transcript of the AI agent talking to the dealer using "Veteran Truth" persona logic (Doc 01 & 09).

### CODE ARCHITECTURE:

Use Next.js and Tailwind CSS.

Structure the comparison table to pull from a mockData.json file so Brandon can later map it to the MarketCheck API.

Include a "Fee Auditor" logic that highlights "Doc Fees" or "Dealer Add-ons" in RED within the comparison table.

INTERACTION GOAL: I want to search, select 3 trucks, and immediately see the comparison table highlight which dealer is the most "negotiable" based on their inventory age (MDS).

DO NOT WRITE CODE YET. Start by giving me a structured Project Plan and a Wireframe Layout description for the Comparison Matrix. Once I approve, we will build.

TASK: Internalize the project "DougDug" and act as its Lead Systems Architect.

THE VISION: DougDug is a consumer-advocate AI designed to break the traditional, high-friction car dealership model. It is not just a chatbot; it is a professional negotiator that "ghosts" for the customer to secure the best Out-the-Door (OTD) price without the customer ever having to set foot in a dealership or pick up a phone.

### GOALS & INTENTIONS:

Transparency First: The AI’s primary goal is to strip away "junk fees" (doc fees, nitrogen, protection packages) that dealers hide in fine print.

Authority & Persona: The agent uses a "Veteran Truth" persona—firm, no-nonsense, knowledgeable, and locally grounded in Oklahoma dialect. It treats the negotiation like a mission, not a conversation.

Search-First Efficiency: Users find vehicles via an integrated API search (MarketCheck) and pay $10 per dealership to "Deploy the Agent."

CRM Integration: The system uses "Lead Injection" (ADF/XML) to land directly in a dealer's VinSolutions/eLead CRM, ensuring it is treated as a "Real Buyer" from second one.

### THE "DOUG DUG" EDGE:

Our secret sauce is a set of 13 Markdown Protocols (MD 01-13) that govern the AI’s "Dialect," "Fee Auditing," "Price Battling," and "Final Hand-off."

We prioritize Azure OpenAI and Azure Communication Services for a robust, enterprise-grade backbone.

INSTRUCTIONS: Please confirm you understand this mission by summarizing how DougDug handles a dealer who insists on a "non-negotiable" $599 Doc Fee. Then, await my next command to begin Phase 1 of the build.
