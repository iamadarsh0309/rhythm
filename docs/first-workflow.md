# First workflow: a referral to Northstar

Northstar is a fictional studio selling design workshops. Alex receives an
introduction to a potential buyer. The buyer wants to discuss a project next
month, so Alex needs to find their email again and see the last conversation
without opening another system.

## Walkthrough

1. Sign in as Alex, add a lead named Robin Lake and use `robin@lake.example`
   as the address. Choose Referral as the source. Aim to complete this in
   under one minute.
2. Reload, search for `lake.example` and open Robin's record. Confirm that the
   source survived the reload and the owner is Alex.
3. Log a connected call with the note “Send a workshop outline on Monday.”
   Reopen the same URL. Confirm that the note, actor and time are visible.
4. Sign out. Sign in as Sam and try the same record URL. The API should
   return a 404; searching for Robin should return no matches.

## What to trace

In the browser's network tab, inspect `POST /api/v1/leads/`. Follow the
request through session authentication, membership lookup, validation,
capacity check and database write. Compare the UUID in the response with
the detail request. Check `/api/v1/usage/` before and after creation.
Saving a call should leave the lead count unchanged.

In this slice a **lead** is a potential buyer, a **call** records a past
interaction and the **owner** identifies who created the lead. A **workspace**
is the boundary for the sales team's records and subscription. Qualification
is a status; conversion, scheduled tasks, calling providers and outbound
messages belong to later roadmap phases.
