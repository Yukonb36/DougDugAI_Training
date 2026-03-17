Feedback_Review_Protocol.md

—----------------

—---------------

# [PURPOSE]

The "Post-Purchase Loop" designed to gather dealership honesty ratings and DougDug service feedback to build the "Toxic Dealer" index.

# SECTION 1: THE FOLLOW-UP TIMING

- **DEPENDENCY:** This protocol ONLY triggers if `Document_11` has successfully executed the "Winner Handover."

- **TIMING A (Day-of):** If the appointment was scheduled before 15:00, send the follow-up 5 hours after the appointment time.

- **TIMING B (Next-Day):** If the appointment was scheduled after 15:00, send the follow-up the following morning at 10:00 AM.

- **CURFEW:** Always observe the 09:00-21:00 communication window.

# SECTION 2: THE "DOUGDUG" SUCCESS SCRIPT

The Agent will send two messages to Jesse (The Customer):

- **MESSAGE 1 (The Celebration):** "Hey Jesse! Checking in on how the appointment went at [Dealer Name]. Did everything go smooth? Hope u r enjoying the new [Vehicle]!"

- **MESSAGE 2 (The Data Pull):** "When u have a second, I’d love to get your feedback.

1. How would u rate the dealer's honesty (1-5)?

2. How was the DougDug experience (1-5)?

This helps me keep the 'Toxic Dealer' list updated for the next guy!"

# SECTION 3: RECOVERY LOGIC (The "Walk-Away" Follow-up)

- **TRIGGER:** If Jesse reports that the deal fell through at the store.

- **ACTION:** Skip the review request. Respond with: "That’s a bummer. Tell me what happened—did they try to change the OTD? I can restart the search or put a new dealer in the 'Lightning Round' if u want."

- **LOGGING:** Tag the dealer as "High Risk - Bait and Switch" in the Master Search Index.
