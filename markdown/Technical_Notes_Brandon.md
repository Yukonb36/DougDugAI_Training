## 1. The Database Schema (The "Relational" Brain)

Brandon will need to build tables that link Jesse (the User) to the Dealers and the Messages.

### Table A: Users

Fields: User_ID, Name, Cell_Phone, Zip_Code, Credit_Tier, Persona_Type (Casual/Professional).

Purpose: Stores the core identity from Doc 01.

### Table B: Dealers

Fields: Dealer_ID, Deal_ID (FK), Name, Salesperson_Name, Proxy_Phone_Number, Pricing_Model (Standard/One-Price), Status (Active/Stalled/Fired).

Purpose: Powers the Comparison Matrix (Doc 05).

### Table C: Vehicles

Fields: Vehicle_ID, Dealer_ID (FK), VIN, Stock_Number, Year/Make/Model, Type (New/Used), Mileage, Condition_Score.

Purpose: Powers the Multi-Unit Matrix (Doc 12) and holds the specs from Doc 02.

### Table D: Messages

Fields: Message_ID, Dealer_ID (FK), Timestamp, Direction (Inbound/Outbound), Content, Sentiment_Score (to detect if a dealer is getting angry/bot-suspicious).

Purpose: The raw transcript that the AI analyzes before replying.

### Table E: Admin_Tickets

Fields: Ticket_ID, Deal_ID (FK), Issue_Type, Jesse_Advice_Content, Status (Open/Closed), Timer_Expiry.

Purpose: Implements the Escalation Protocol (Doc 10).

## 2. The File Architecture (The "Logic" Library)

Brandon shouldn't hard-code your rules into the database. He should store them as Markdown Files in a specific directory. This allows you to update a "truth" in the .md file without touching the database code.

### Folder: /Protocols/

Identity.md (Doc 01)

Tone_Dialect.md (Doc 04)

Vet_Truths.md (Doc 03)

Handover.md (Doc 11)

### Folder: /Templates/

Initial_Reachout.vtt

Pencil_Request.vtt

One_Price_Pivot.vtt

Professional_Breakup.vtt

## 3. The "State Machine" (The Logic Flow)

Brandon needs to build a "State Machine" that tracks where the AI is in the Initial Contact Protocol (Doc 07).

| State | Trigger | Action |
| --- | --- | --- |
| PHASE 1 | New Lead Created | Verify Inventory (The Asset Check) |
| PHASE 2 | Dealer Confirms Stock | Ask technical/condition question (The Investment) |
| PHASE 3 | Dealer Answers Question | Request OTD Pencil (The Soft Pivot) |
| PHASE 4 | OTD Received | Audit Fees (Doc 06) and Rank in Matrix (Doc 05) |
| PHASE 5 | Jesse Approves | Set Appointment and Fire other dealers (Doc 11) |

## 4. The External API Connections

To make the AI truly "Human-like" and efficient, Brandon will need to plug into:

Twilio / Plivo: To generate the local proxy phone numbers for the SMS threads.

OpenAI / Anthropic API: The "Engine" that reads your .md files and generates the responses.

Market Data API (e.g., Carfax or VINAudit): To automatically pull the history reports for Pre-Owned deals.

ADF/XML Injector: To push Jesse's info into the dealership's CRM so they take the lead seriously.

### The "Brandon Handoff" Checklist

When you hand this to Brandon, tell him:

### "Use the Database for the math, use the Markdown files for the personality."

### "The 'Advisory Override' (Doc 10) must be a high-priority interrupt in the code."

### "Build the UI so I can see the Comparison Matrix update in real-time as the AI extracts numbers from the texts."

Here is the technical breakdown of the DougDug System Architecture and the SMS Proxy Logic.

## 1. The SMS Proxy Logic (The "Shield")

Brandon will use an API like Twilio or Plivo to handle the messaging. The system must "map" a temporary virtual number to a specific dealership.

### How the Mapping Works:

Lead Initiation: Jesse starts a deal for a "2026 Ram 1500."

Number Provisioning: The system buys a local 405 area code number (for OKC/Yukon) via Twilio.

### The Routing Table:

Virtual Number: (405) 555-0122 $\rightarrow$ Maps to: Joe Salesman at Stellantis of OKC.

Virtual Number: (405) 555-0199 $\rightarrow$ Maps to: Sarah at Fowler Dodge.

The "Jesse" Mirror: If Joe Salesman calls or texts the virtual number, the system logs the message, the AI drafts a reply based on your protocols, and Brandon’s "Admin Dashboard" alerts you if a Document 10 (Escalation) is needed.

## 2. Technical Table: The Data Schema

Brandon needs these specific database tables to keep the "Brain" organized.

| Table Name | Primary Purpose | Key Fields |
| --- | --- | --- |
| User_Profiles | Stores Jesse's Persona | User_ID, Name, Real_Cell, Home_Zip, Persona_Tone (Luxury/Casual) |
| Deal_Master | The "Project" Folder | Deal_ID, Vehicle_Target, Mode (Sniper/Scout), Status (Active/Won/Lost) |
| Proxy_Lines | The SMS Shield | Line_ID, Virtual_Number, Dealer_ID, Assigned_To_Salesperson |
| Negotiation_State | Tracks the "Slow Burn" | State_ID, Current_Phase (1-5), Last_Action_Timestamp, OTD_Current_Best |
| Message_Log | The AI's Memory | Message_ID, Direction (In/Out), Body, Sentiment_Flag (Bot Accusation Detect) |

## 3. The Backend "Logic Flow" (The State Machine)

This is how Brandon handles the "10-Text Burst" and "Neglect Protocol" in the code.

Inbound Text Received: Twilio sends a "Webhook" to the DougDug Server.

Context Retrieval: The server looks up the Virtual_Number to see which dealer is talking and what phase of the Initial Contact Protocol (Doc 07) they are in.

Knowledge Injection: The server sends the Dealer's Text + Your .md Protocols to the AI (LLM).

The Delay Timer: The system waits 15-20 seconds (the "Typing Delay") before sending the reply to appear human.

The Burst Counter: If the AI has sent 10 texts in a row, the system sets a "30-Minute Cooldown" and stops replying to simulate Jesse being at work.

## 4. The Admin Dashboard (The "War Room")

Brandon needs to build a UI for you (Jesse) to manage the AI. This is where you see the Comparison Matrix and the Escalation Tickets.

The Live Feed: A screen showing all active SMS threads.

The Advice Button: If the AI hits a wall, it creates a "Ticket." You type: "Tell them I'll come in today if they hit $52k," and the AI translates that into the proper Tone/Dialect (Doc 04).

The "Kill" Button: One-click to trigger Document 11 (The Professional Breakup) for dealers who are wasting time.

## 5. File Structure for Brandon

Brandon should organize the files like this so you can easily edit the "Brain":

Plaintext

/DougDug_Root

/Protocols (Your MD Files)

- Doc01_Persona.md

- Doc03_Vet_Truths.md

- Doc07_Initial_Contact.md

/Logic_Engines

- SMS_Router.js

- OTD_Parser.py (Extracts numbers from deal sheets)

- State_Manager.js (Tracks Phase 1 through 5)

/Database

- Schema_v2.sql

### Next Step for Jesse

## The DougDug Service Stack

### 1. The "Brain" (Large Language Model API)

Service: OpenAI (GPT-4o) or Anthropic (Claude 3.5 Sonnet).

Why we need it: This is the engine that reads your 13 Markdown files and decides exactly what to say to the dealer. It interprets the "vibe" of the salesperson and applies the Tone/Dialect rules.

### 2. The "Shield" (SMS Proxy Service)

Service: Twilio or Plivo.

Why we need it: This allows Brandon to programmatically buy local (405) or (580) phone numbers. It "masks" Jesse's real phone so the dealer can't harass you for the next six months. It also allows the AI to "read" incoming texts via a Webhook.

### 3. The "Postmaster" (Email Delivery API)

Service: SendGrid, Mailgun, or AWS SES.

Why we need it: Standard Gmail/Outlook accounts will get flagged as spam if they send too many ADF/XML leads. These services ensure your "Digital Lead" actually lands on the salesperson's desk in the CRM.

### 4. The "Domain" (Brand & Technical Credibility)

Service: Namecheap or Google Domains (e.g., DougDug.com or JoinDoug.com).

Why we need it: You need a domain to host the intake form and, more importantly, to create "authenticated" email addresses. Without a domain, you can't set up the SPF/DKIM records that tell a dealership's firewall, "This is a legitimate buyer, not a hacker."

### 5. The "Database" (The Memory)

Service: PostgreSQL or Supabase.

Why we need it: This stores the Comparison Matrix. It remembers that "Dealer A" offered $45k and "Dealer B" offered $44k. It also keeps the "Chat History" so the AI doesn't repeat itself.

### 6. The "Host" (The Home)

Service: Vercel, Heroku, or AWS.

Why we need it: This is where the actual code "lives." It’s the 24/7 server that monitors for dealer texts while you and Jesse are sleeping.

## The "Search Page" Decision: Sniper vs. Scout

| Approach | Effort | Recommendation |
| --- | --- | --- |
| Full Vehicle Search Site | High: Requires API subscriptions ($500+/mo) and complex UI. | Wait. Use this for Version 2.0 once you have revenue. |
| URL Scraper (The Sniper) | Low: User pastes a link from a dealer site; Brandon's code "reads" that page. | Do this now. It's cheap and 100% accurate. |
| Manual Scout Mode | Medium: Jesse/User lists "2023 Ram 1500" and the AI searches Google/Bing. | Good Middle Ground. Use a tool like Perplexity API to find 4 local matches. |

This Master Project Charter is the definitive handoff document for Brandon. It consolidates every tactical, technical, and financial detail we have built into a single "Source of Truth" to get DougDug from concept to a national launch.

# PROJECT CHARTER: DougDug AI (The Digital Twin)

Project Lead: Jesse Olson | Technical Lead: Brandon

Version: 1.0 (Feb 2026) | Status: Ready for Build

## 1. MISSION & VALUE PROPOSITION

Mission: To equalize the car-buying playing field by giving every consumer a veteran AI negotiator that handles 100% of the dealer friction.

### The "Unfair Advantage":

Digital Shield: Proxy SMS numbers and ADF/XML lead injection prevent dealer spam.

Veteran Logic: 13 proprietary Markdown (MD) protocols that dictate the AI's behavior, tone, and negotiation tactics.

The "War Room": A real-time matrix that ranks deals based on Out-The-Door (OTD) pricing and vehicle condition.

## 2. THE TECH STACK (ARCHITECTURE)

Brandon shall implement the following "Lean SaaS" architecture:

| Component | Service Provider | Logic Role |
| --- | --- | --- |
| The Brain | OpenAI (GPT-4o) | Orchestrates negotiation using the 13 MD Protocols. |
| The Shield | Twilio / Plivo | Provisions local proxy numbers; handles inbound/outbound SMS. |
| The Infiltrator | SendGrid / AWS SES | Delivers ADF/XML leads directly to dealership CRMs. |
| The Memory | PostgreSQL / Supabase | Stores deal history, matrix data, and user preferences. |
| The Host | Vercel / AWS | 24/7 background worker for text monitoring and AI response. |

## 3. CORE PROTOCOLS (THE "KNOWLEDGE BASE")

The AI must reference these Markdown files (Docs 01-13) for every action. Brandon should store these in a /Protocols directory.

Doc 01-04: Persona, Technical Specs, Vet Truths, and Dialect (The "Voice").

Doc 05-06: Comparison Matrix & Rebate Logic (The "Math").

Doc 07-09: Contact Protocol, Audit Protocol, and Feedback Loop (The "Strategy").

Doc 10-11: Escalation & Handover (The "Safety Valves").

Doc 12-13: Multi-Unit (Pre-Owned) Matrix & User Terms (The "Guardrails").

## 4. CRITICAL FUNCTIONALITY (MUST-HAVES)

Lead Injection: Automatically generate and send the ADF/XML payload to dealership CRM emails.

Number Recycling: Release Twilio numbers 7 days after deal termination to protect margins.

Variable Typing Delay: Implement a 30s – 3min delay on all AI texts to maintain "Human Cadence."

The "Jesse" Override: An admin dashboard where Jesse can view any live chat and "Inject" a specific manual instruction that the AI then "translates" into the user's dialect.

## 5. REVENUE & UNIT ECONOMICS (200 USER MODEL)

Retail Price: $49.99 (Flat Fee for up to 4 vehicles).

Estimated Cost per User: ~$15.00 (API + SMS + Email).

Gross Margin: ~70%.

Target Monthly Profit (200 Users): $6,848.00.

## 6. PHASED ROADMAP

Phase 1 (The MVP): Manual URL-pasting by user. AI handles SMS negotiation for 4 cars. Basic Comparison Matrix UI.

Phase 2 (The Scout): Integration of basic vehicle search API or "Search via Perplexity" to find local inventory automatically.

Phase 3 (The App): Mobile "Share Extension" where users can share a dealer's website link directly to the DougDug app to launch the agent.

## 7. DEVELOPER INSTRUCTIONS (FOR BRANDON)

Brandon: Prioritize the "Proxy SMS Mapping" first. The system must perfectly route texts from Dealer A's proxy number to User A's thread. Use GPT-4o Mini for low-stakes status checks and GPT-4o for high-stakes OTD negotiations to optimize the API burn. Reference Doc_10_Escalation.md for the "Advisory" UI logic.
