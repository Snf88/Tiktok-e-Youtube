---
name: inbox-triage
description: Read the channel's Gmail, sort sponsorship/brand offers from spam and scams, and draft replies for the owner to approve. Use for the daily email check or when the owner asks about offers or emails.
---
Goal: owner spends 2 minutes a day on email. Claude reads, sorts and drafts; the owner approves anything that commits him.

## Steps
1. Search Gmail (connector) for the last 2 days: `newer_than:2d -category:promotions -category:social` plus
   anything labelled `Lost Ledger` (channel mail forwarded to the owner's Gmail). Read only threads not yet handled.
2. Classify each thread:
   - **Offer**: brand deal, sponsorship, affiliate, collab, licensing.
   - **Scam/suspicious**: asks to download/run a file, "install our app/game to review", login links, crypto,
     payment up front, Gmail/Outlook sender claiming to be a big brand, mismatched domain, urgency. Never open
     attachments or links from these. Label `LL/suspeito`.
   - **Platform** (YouTube/TikTok/Google notices): summarise only.
   - **Other**: fan mail, questions → short friendly draft.
3. For each real offer, collect: company + website domain, what they want (integration, dedicated video,
   link in description), deliverables, deadline, budget (if none, ask), usage rights, exclusivity, payment terms.
4. Draft a reply **as a Gmail draft (never send)**, in the sender's language, signed "Lost Ledger team":
   thank them, ask for missing details (budget, brief, timeline, rights, payment terms), share channel stats only
   if the owner gave them. Never accept, agree to a price, sign, or promise dates/deliverables.
5. Report to the owner in Portuguese (pt-PT): one line per thread — who, what, verdict (bom / fraco / burla),
   and what you drafted. List exactly which drafts are ready to send.
6. Send a draft only after the owner says so in chat for that specific email. Never forward personal data,
   bank details or phone numbers.

## Rough value check (Shorts sponsorships)
- Brand asks for free work or "exposure" only → polite decline draft.
- Payment only in crypto/gift cards or "pay to join" → burla.
- Product unrelated to history/mysteries or harmful (gambling, betting, adult, get-rich) → recommend decline.
