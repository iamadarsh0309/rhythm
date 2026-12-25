# Build a CRM from scratch: 520-step learning roadmap

This roadmap is for your own `crm2` project. It does **not** use Frappe or copy the existing CRM. Choose ordinary web tools, then implement the CRM data model, rules, API, and interface yourself. The original `crm` repository can be a source of questions and comparisons, not a dependency.

Each numbered item pairs a **term to learn** with a **small action to build or verify**. Follow the order within a phase, but revise earlier decisions as you learn. A phase is complete when you can demo its result, explain one browser-to-database path, and say what you tested. You do not need to finish all 520 before you have a useful CRM.

Suggested learning loop: use a real CRM behavior → define the term → implement a tiny version → inspect the request and data → test with two users → write down what changed.

## 01. Product discovery and learning method

Learn the business before choosing screens or database tables.

- [ ] **001. Customer relationship management:** Explain in your own words what a CRM helps a team remember and decide.
- [ ] **002. Salesperson:** Interview or imagine one salesperson's day and list recurring work.
- [ ] **003. Sales manager:** List the questions a manager needs answered each morning.
- [ ] **004. Buyer journey:** Draw how a stranger becomes a customer and where the journey can stop.
- [ ] **005. Sales cycle:** Estimate the steps and elapsed time from first contact to a signed deal.
- [ ] **006. Ideal customer profile:** Describe the organizations your sample business wants to sell to.
- [ ] **007. Persona:** Write two buyer personas with goals, objections, and contact preferences.
- [ ] **008. Pain point:** Identify three problems your CRM should solve before adding features.
- [ ] **009. User story:** Write a one-sentence story for finding a lead and contacting them.
- [ ] **010. Acceptance criterion:** Turn that story into observable checks a user can perform.
- [ ] **011. Minimum viable product:** Pick only lead creation, a list, a record page, and one activity for version one.
- [ ] **012. Scope boundary:** Record features deliberately postponed, with a reason for each.
- [ ] **013. Workflow map:** Sketch the user's clicks from receiving a lead to recording a call.
- [ ] **014. Domain glossary:** Start a glossary and add every unfamiliar sales term you encounter.
- [ ] **015. Assumption log:** Write down business assumptions you have not validated yet.
- [ ] **016. Sample company:** Invent a small business with products, team members, and sales process.
- [ ] **017. Sample dataset:** Create ten fictional prospects with realistic variation and no personal data.
- [ ] **018. Success metric:** Choose a measurable outcome, such as fewer forgotten follow-ups.
- [ ] **019. Learning journal:** Keep one note per build session: what you built, learned, and still question.
- [ ] **020. Vertical slice:** Define a tiny path that works from browser click to persisted record.

## 02. CRM objects and lifecycle

Build a clear mental model of CRM records and their relationships.

- [ ] **021. Lead:** Define a lead as an unqualified potential customer in your sample business.
- [ ] **022. Prospect:** Decide whether prospect is a separate state or merely another word for lead.
- [ ] **023. Contact:** Define a person and distinguish them from a company.
- [ ] **024. Account:** Define a customer organization and choose the label shown in your UI.
- [ ] **025. Opportunity:** Define a possible sale and choose whether your UI calls it a deal.
- [ ] **026. Deal:** List the information needed to value and close one opportunity.
- [ ] **027. Activity:** Define an event attached to a person, company, lead, or deal.
- [ ] **028. Task:** Distinguish work that is due from activity that has already happened.
- [ ] **029. Note:** Decide what freeform notes can attach to and who can see them.
- [ ] **030. Pipeline:** Draw the ordered stages a deal may pass through.
- [ ] **031. Stage:** Define each stage by evidence, not just a name.
- [ ] **032. Status:** Decide which statuses describe a lead versus a deal.
- [ ] **033. Owner:** Specify who is responsible for acting on each record.
- [ ] **034. Assignee:** Decide when a task assignee differs from a record owner.
- [ ] **035. Source:** Record where a lead came from, such as referral or website.
- [ ] **036. Campaign:** Define a coordinated effort that can generate multiple leads.
- [ ] **037. Conversion:** Describe what happens to a lead when it becomes a deal.
- [ ] **038. Won:** Define the evidence that a deal has been won.
- [ ] **039. Lost:** List reasons to record why a deal was lost.
- [ ] **040. Archive:** Decide when a record should be hidden from daily work but retained.

## 03. Choose and shape your custom architecture

Create your own CRM domain and application layers, without Frappe.

- [ ] **041. Technology choice:** Choose a frontend, backend, database, and package manager and write why.
- [ ] **042. Repository layout:** Create separate frontend, backend, tests, and docs directories yourself.
- [ ] **043. Application boundary:** Draw which responsibilities belong to browser, API, and database.
- [ ] **044. Domain boundary:** Group code by Lead, Contact, Deal, Activity, and shared concerns.
- [ ] **045. Dependency direction:** Keep domain rules independent of HTTP and database details where practical.
- [ ] **046. Configuration:** Decide which values belong in environment variables and which belong in code.
- [ ] **047. Local environment:** Make one command start each application component in development.
- [ ] **048. Database migration:** Choose a migration tool and create an empty initial migration.
- [ ] **049. Seed data:** Create a repeatable command that loads your fictional sample records.
- [ ] **050. API contract:** Document how the frontend will call the backend and read errors.
- [ ] **051. Error vocabulary:** Define predictable codes for validation, permission, missing, and conflict errors.
- [ ] **052. Clock policy:** Store instants in UTC and decide how the UI shows local time.
- [ ] **053. Identifier policy:** Choose stable record IDs that do not expose row counts.
- [ ] **054. Naming convention:** Pick consistent names for database columns, API fields, and UI labels.
- [ ] **055. Code formatting:** Add automatic formatters for your chosen languages.
- [ ] **056. Static checks:** Add linting and type checks that you can run locally.
- [ ] **057. Development scripts:** Add commands for start, migrate, seed, test, and build.
- [ ] **058. Architecture decision record:** Record one choice you considered and why you made it.
- [ ] **059. Request path diagram:** Draw one click through router, API handler, domain function, and storage.
- [ ] **060. First smoke test:** Return a simple health response from your backend and display it in the UI.

## 04. Relational data fundamentals

Model records before building complex screens.

- [ ] **061. Entity:** Identify the real objects represented by your first tables.
- [ ] **062. Attribute:** List Lead fields and explain why each is needed.
- [ ] **063. Primary key:** Give every record a stable unique key.
- [ ] **064. Foreign key:** Link a task to its owner and enforce the link in the database.
- [ ] **065. One-to-many:** Model one account with many contacts.
- [ ] **066. Many-to-many:** Model a deal with several contacts through a join table.
- [ ] **067. Nullability:** Decide which fields may be unknown when a record is first created.
- [ ] **068. Default value:** Set a new lead's starting status without relying on the browser.
- [ ] **069. Unique constraint:** Prevent duplicate internal identifiers and test the database constraint.
- [ ] **070. Check constraint:** Restrict a numeric amount or confidence to valid values.
- [ ] **071. Index:** Add an index for a list query you actually use.
- [ ] **072. Normalization:** Separate contacts from accounts instead of copying company details everywhere.
- [ ] **073. Denormalization:** Document when a copied display value might help and how it stays current.
- [ ] **074. Transaction:** Save a record and its related rows as one atomic operation.
- [ ] **075. Referential action:** Decide whether deleting an account blocks, cascades, or detaches contacts.
- [ ] **076. Soft delete:** Decide which records need recovery instead of permanent deletion.
- [ ] **077. Created timestamp:** Record when every business object was created.
- [ ] **078. Updated timestamp:** Record last modification and use it in list sorting.
- [ ] **079. Version number:** Add a version field to support conflict detection later.
- [ ] **080. Migration rollback:** Test applying and reversing a safe schema change on sample data.

## 05. HTTP and API design

Make browser-to-server behavior explicit and predictable.

- [ ] **081. HTTP request:** Inspect method, path, headers, query, and body in browser Developer Tools.
- [ ] **082. HTTP response:** Inspect status, headers, and JSON body for your health endpoint.
- [ ] **083. GET:** Implement a read-only endpoint that lists a few leads.
- [ ] **084. POST:** Implement creation and return the created record's identifier.
- [ ] **085. PATCH:** Implement a partial edit that preserves omitted fields.
- [ ] **086. DELETE:** Decide whether deletion archives or permanently removes a record.
- [ ] **087. Status code:** Use success, validation, forbidden, missing, and conflict statuses intentionally.
- [ ] **088. JSON schema:** Specify the fields and types returned by one endpoint.
- [ ] **089. Input validation:** Reject malformed email, invalid status, and unexpected field types.
- [ ] **090. Output serialization:** Return stable field names and serialize dates consistently.
- [ ] **091. Pagination:** Limit list results and provide a way to fetch the next page.
- [ ] **092. Sorting:** Allow a safe list of sortable fields rather than raw SQL text.
- [ ] **093. Filtering:** Define exact match and range filters for the lead list.
- [ ] **094. Error envelope:** Return a consistent machine-readable error and human-readable message.
- [ ] **095. Idempotency:** Make retrying a safe read or guarded write behave predictably.
- [ ] **096. Concurrency conflict:** Reject an update based on a stale record version.
- [ ] **097. API version:** Decide how you will evolve a public request without breaking clients.
- [ ] **098. Contract example:** Save a real request and response example in the docs.
- [ ] **099. OpenAPI or equivalent:** Generate or maintain discoverable API documentation.
- [ ] **100. API test:** Test creation, listing, invalid input, and permissions through HTTP.

## 06. Frontend and interaction basics

Turn records into a small, understandable user interface.

- [ ] **101. Single-page application:** Create a browser app with a Leads page and a Lead detail page.
- [ ] **102. Route:** Map a URL to each page and support a direct reload on that URL.
- [ ] **103. Component:** Build a Lead row component with clear inputs and no hidden data fetch.
- [ ] **104. State:** Identify what belongs in component state versus shared application state.
- [ ] **105. Form control:** Bind text, select, and date inputs to a draft record.
- [ ] **106. Loading state:** Show feedback while a list or record request is in flight.
- [ ] **107. Empty state:** Explain what to do when no leads exist yet.
- [ ] **108. Error state:** Display a useful message when a request fails.
- [ ] **109. Optimistic update:** Decide which small edits can update immediately and be reverted on error.
- [ ] **110. Server truth:** Reload or reconcile data after a successful write.
- [ ] **111. Navigation guard:** Warn before leaving an edited record with unsaved changes.
- [ ] **112. Responsive layout:** Make list and record views usable on a narrow screen.
- [ ] **113. Keyboard focus:** Move focus to the first invalid field after a failed save.
- [ ] **114. Accessible label:** Give every form control a programmatic label.
- [ ] **115. Notification:** Show a concise success or error message after an action.
- [ ] **116. Date display:** Show local dates clearly while preserving UTC values from the API.
- [ ] **117. Currency display:** Format a deal amount with its currency, not just a bare number.
- [ ] **118. Frontend API client:** Centralize request headers, error parsing, and authentication handling.
- [ ] **119. Browser inspection:** Use Network and Console tabs to trace one list request end to end.
- [ ] **120. UI test:** Test that the list shows returned leads and handles an empty result.

## 07. Identity and sessions

Know who is using the CRM before adding ownership rules.

- [ ] **121. User account:** Create a user model with a stable ID and unique login address.
- [ ] **122. Authentication:** Explain how the server proves a user's identity.
- [ ] **123. Password hashing:** Store a salted password hash using a trusted library.
- [ ] **124. Login:** Create a session after valid credentials and reject invalid ones.
- [ ] **125. Logout:** Invalidate the active session and verify protected requests fail afterward.
- [ ] **126. Session cookie:** Set secure cookie attributes appropriate to your local and deployed environments.
- [ ] **127. Session expiration:** Decide how long an idle session remains valid.
- [ ] **128. Current-user endpoint:** Return the signed-in user's identity for the frontend.
- [ ] **129. Registration policy:** Decide whether people can self-register or require an invite.
- [ ] **130. Invitation:** Create a one-use invitation that expires.
- [ ] **131. Password reset:** Design a time-limited reset token without exposing account existence.
- [ ] **132. Email verification:** Decide when a new address must be verified before use.
- [ ] **133. Rate limit:** Slow repeated login attempts without blocking legitimate users unnecessarily.
- [ ] **134. Credential rotation:** Let a user change a password and invalidate older sessions if appropriate.
- [ ] **135. Account disable:** Prevent a disabled user from starting or keeping a session.
- [ ] **136. Service account:** Distinguish human users from integration credentials.
- [ ] **137. Authentication audit:** Record login success, failure, and logout without storing passwords.
- [ ] **138. CSRF protection:** Protect cookie-authenticated writes from cross-site request forgery.
- [ ] **139. Security test:** Verify an anonymous client cannot read lead data.
- [ ] **140. Two-user test:** Sign in as two users and confirm each session has its own identity.

## 08. Teams, ownership, and authorization

Make data visibility an explicit business rule.

- [ ] **141. Role:** Define basic salesperson and manager roles in your sample company.
- [ ] **142. Permission:** List who may read, create, edit, delete, and export each record type.
- [ ] **143. Authorization:** Check permissions on the server for every protected action.
- [ ] **144. Record owner:** Assign a lead owner and display that responsibility in the UI.
- [ ] **145. Ownership transfer:** Move a lead to another owner and record who made the change.
- [ ] **146. Team:** Group users who work together on a shared pipeline.
- [ ] **147. Manager hierarchy:** Decide whether managers see records owned by their reports.
- [ ] **148. Visibility rule:** Write one plain-language rule and implement it in list and detail reads.
- [ ] **149. Permission filter:** Ensure list queries return only records the user may see.
- [ ] **150. Object check:** Ensure a guessed record ID cannot bypass the list filter.
- [ ] **151. Field permission:** Decide whether some fields, such as private notes, need narrower access.
- [ ] **152. Shared record:** Let an owner explicitly share one lead with a teammate.
- [ ] **153. Assigned work:** Decide whether task assignment grants access to its linked record.
- [ ] **154. Least privilege:** Give new users only the access required for their job.
- [ ] **155. Permission matrix:** Put roles and actions into a table and review it with sample cases.
- [ ] **156. Permission error:** Show a clear forbidden state without revealing protected record details.
- [ ] **157. Export permission:** Treat bulk download as a separate permission decision.
- [ ] **158. Import permission:** Restrict bulk writes and log their initiator.
- [ ] **159. Server-side test:** Test list, detail, and update as a user with limited access.
- [ ] **160. Access review:** Add a way for a manager to see which users have broad access.

## 09. Lead capture and intake

Get potential customers into the CRM with useful context.

- [ ] **161. Manual entry:** Build a short form that creates a lead in under a minute.
- [ ] **162. Lead source:** Save where each lead came from using a controlled list of values.
- [ ] **163. Inbound form:** Create a public form that submits a lead without exposing CRM data.
- [ ] **164. Spam protection:** Add a simple abuse control to the public form.
- [ ] **165. Required field:** Require only information needed for the next action.
- [ ] **166. Optional field:** Allow incomplete leads and show what is unknown.
- [ ] **167. Source detail:** Capture a referral name or campaign detail when relevant.
- [ ] **168. Campaign attribution:** Link a lead to the campaign that generated it.
- [ ] **169. UTM parameters:** Preserve campaign tags from an inbound form URL.
- [ ] **170. Consent:** Capture whether the prospect agreed to marketing contact.
- [ ] **171. Submission acknowledgment:** Tell the visitor their inquiry was received.
- [ ] **172. Routing rule:** Assign a new lead to an owner by a simple, visible rule.
- [ ] **173. Round-robin routing:** Rotate assignment among available team members.
- [ ] **174. Territory routing:** Route by region when your sample business has territories.
- [ ] **175. Unassigned queue:** Show leads that need a human owner.
- [ ] **176. First-response timer:** Record when a lead arrived and when someone first responded.
- [ ] **177. Duplicate warning:** Warn when an email or phone matches an existing lead.
- [ ] **178. Lead import:** Add a small CSV intake path with preview before saving.
- [ ] **179. Provenance:** Record whether the lead came from a person, form, or import.
- [ ] **180. Intake test:** Submit a real form request and verify the record, owner, and source.

## 10. Qualification and lead management

Help salespeople decide which leads deserve attention.

- [ ] **181. Qualification criteria:** Define what makes a lead worth pursuing for your sample business.
- [ ] **182. Need:** Add a field or note describing the prospect's business problem.
- [ ] **183. Budget:** Record a budget range without pretending it is always known.
- [ ] **184. Authority:** Identify whether the contact can make or influence a purchase decision.
- [ ] **185. Timing:** Record the prospect's expected decision window.
- [ ] **186. Fit:** Compare a lead with the ideal customer profile.
- [ ] **187. Lead temperature:** Define cold, warm, and hot using observable behavior.
- [ ] **188. Lead score:** Build a small transparent score from a few explicit signals.
- [ ] **189. Score explanation:** Show why a lead received its current score.
- [ ] **190. Score decay:** Decide whether old signals become less useful over time.
- [ ] **191. Qualified status:** Require minimum information before moving to Qualified.
- [ ] **192. Disqualified status:** Record why a lead should not enter the sales pipeline.
- [ ] **193. Lost lead:** Keep a reason and date when contact does not progress.
- [ ] **194. Reopen:** Allow a previously lost lead to be reconsidered with an audit entry.
- [ ] **195. Next action:** Require or suggest a follow-up after meaningful contact.
- [ ] **196. Lead aging:** Highlight leads that have waited too long for action.
- [ ] **197. Stale lead:** Define and list leads with no recent meaningful activity.
- [ ] **198. Conversion readiness:** Show which fields are ready to carry into a deal.
- [ ] **199. Qualification view:** Filter the lead list by status, owner, and last activity.
- [ ] **200. Rule test:** Verify invalid status transitions fail on the server.

## 11. Contacts and accounts

Separate people, organizations, and the relationships between them.

- [ ] **201. Contact record:** Create a person with name, email, phone, and job title.
- [ ] **202. Account record:** Create an organization with name, website, industry, and location.
- [ ] **203. Primary contact:** Mark one person as the preferred point of contact for an account.
- [ ] **204. Multiple contacts:** Link several people to one account without duplicating the account.
- [ ] **205. Contact roles:** Mark a person as buyer, decision maker, champion, or other relevant role.
- [ ] **206. Individual customer:** Support a contact who is not associated with an organization.
- [ ] **207. Account ownership:** Decide which salesperson owns the organization relationship.
- [ ] **208. Parent account:** Model a company with a subsidiary only if the use case needs it.
- [ ] **209. Website domain:** Normalize a company's domain for lookup and duplicate detection.
- [ ] **210. Email normalization:** Compare addresses consistently while preserving display values.
- [ ] **211. Phone normalization:** Store a comparable phone value and the user's original input.
- [ ] **212. Address:** Decide whether billing, shipping, and office locations are separate records.
- [ ] **213. Relationship history:** Keep activity associated with both the person and organization where useful.
- [ ] **214. Contact merge:** Define which values and links survive when duplicate contacts merge.
- [ ] **215. Account merge:** Plan a safe merge that moves related contacts and deals.
- [ ] **216. Do-not-contact:** Block outreach to a person who opted out.
- [ ] **217. Former employee:** Keep history when a contact leaves an account.
- [ ] **218. Stakeholder map:** Show the people involved in one account's open deals.
- [ ] **219. Account summary:** Show open deals, recent activity, and next tasks in one view.
- [ ] **220. Relationship test:** Delete or merge a sample contact and verify related records remain coherent.

## 12. Activity history and timeline

Record what happened and make the history trustworthy.

- [ ] **221. Activity event:** Create a typed event with actor, time, subject, and related record.
- [ ] **222. Timeline:** Order events newest first on a Lead or Deal page.
- [ ] **223. Manual note:** Let a user add a note with a clear author and timestamp.
- [ ] **224. Call log:** Record call direction, duration, outcome, and next step.
- [ ] **225. Meeting log:** Record attendees, time, outcome, and follow-up.
- [ ] **226. Status change:** Add a timeline event whenever a lead or deal changes status.
- [ ] **227. Owner change:** Record old owner, new owner, actor, and time.
- [ ] **228. Immutable history:** Decide which events users may edit and which are append-only.
- [ ] **229. Activity visibility:** Apply the linked record's permission rule to its timeline.
- [ ] **230. Activity type:** Give each event a label and icon that communicate meaning.
- [ ] **231. Event payload:** Keep structured fields for reporting instead of burying all data in text.
- [ ] **232. Occurred time:** Distinguish when an event happened from when it was entered.
- [ ] **233. Time zone:** Render a meeting time in the viewer's local zone.
- [ ] **234. Timeline pagination:** Load older events in bounded pages.
- [ ] **235. Activity filter:** Show only calls, notes, meetings, or status changes when asked.
- [ ] **236. Attachment:** Allow a file to belong to a permitted activity with safe download rules.
- [ ] **237. External event:** Label events created by an integration and record their source ID.
- [ ] **238. Correction:** Add a visible correction instead of silently rewriting critical history.
- [ ] **239. Activity count:** Show useful counts without forcing the browser to load every event.
- [ ] **240. Timeline test:** Verify ordering, visibility, and the actor on a saved event.

## 13. Tasks and follow-up discipline

Turn customer conversations into work that gets completed.

- [ ] **241. Task record:** Create a task with title, owner, due time, status, and linked record.
- [ ] **242. Due date:** Let a user schedule a follow-up with a clear local date and time.
- [ ] **243. Priority:** Define a small priority scale that changes actual work order.
- [ ] **244. Task assignee:** Assign work to another permitted teammate.
- [ ] **245. Open task:** Show incomplete tasks on the linked record.
- [ ] **246. Complete task:** Record completion time and actor.
- [ ] **247. Overdue task:** Highlight incomplete tasks whose due time has passed.
- [ ] **248. Today view:** Show tasks due today for the signed-in user.
- [ ] **249. Upcoming view:** Show the next few days of work in order.
- [ ] **250. Reminder:** Notify an assignee before a task is due.
- [ ] **251. Snooze:** Allow a reminder to move while retaining the task's original due date.
- [ ] **252. Recurring task:** Define whether a completed task creates a future occurrence.
- [ ] **253. Checklist:** Add small subtasks only when a task needs multiple completion steps.
- [ ] **254. Task dependency:** Decide whether one task can block another.
- [ ] **255. Follow-up template:** Offer a default task after a call outcome such as No answer.
- [ ] **256. Task delegation:** Record who reassigned a task and when.
- [ ] **257. Task workload:** Count open tasks by person without exposing restricted records.
- [ ] **258. Task notification:** Send an in-app notice for a newly assigned task.
- [ ] **259. Completion rule:** Prevent completion when required outcome information is missing.
- [ ] **260. Task test:** Verify due dates, ownership, and completion under two user accounts.

## 14. Deals and conversion

Represent a concrete opportunity and its sales context.

- [ ] **261. Deal creation:** Create a deal with title, account, owner, amount, currency, and stage.
- [ ] **262. Lead conversion:** Convert a qualified lead into a linked deal through one server transaction.
- [ ] **263. Conversion mapping:** Decide which lead fields copy to Deal, Contact, and Account.
- [ ] **264. Conversion idempotency:** Define what a second conversion click should do and test it.
- [ ] **265. Existing account:** Link a lead to an existing organization during conversion.
- [ ] **266. Existing contact:** Link an existing person instead of making a duplicate.
- [ ] **267. Deal amount:** Record expected value and whether it includes tax.
- [ ] **268. Currency:** Store the currency code with every monetary amount.
- [ ] **269. Expected close date:** Estimate when the buyer may decide, and allow revision.
- [ ] **270. Deal owner:** Assign a salesperson responsible for progressing the opportunity.
- [ ] **271. Stakeholder:** Link buying participants to a deal with their roles.
- [ ] **272. Product interest:** Record which products or services the buyer wants.
- [ ] **273. Competitor:** Record a competitor only when relevant to this opportunity.
- [ ] **274. Decision criteria:** Capture what the buyer will use to compare options.
- [ ] **275. Next step:** Require a concrete next action for an active deal.
- [ ] **276. Deal source:** Preserve where the opportunity originated.
- [ ] **277. Deal history:** Show how amount, stage, and close date changed over time.
- [ ] **278. Deal duplication:** Define when two deals for one account are legitimate.
- [ ] **279. Closed deal:** Lock or restrict important changes after Won or Lost.
- [ ] **280. Conversion test:** Verify all linked records and rollback behavior after a failed conversion.

## 15. Pipeline and stage management

Make progress visible without hiding the rules behind a board.

- [ ] **281. Pipeline definition:** Define stages for your sample business from discovery through outcome.
- [ ] **282. Stage entry criteria:** Write the evidence required before moving into each stage.
- [ ] **283. Stage exit criteria:** Define what must happen before leaving a stage.
- [ ] **284. Stage order:** Store an explicit order rather than sorting stage labels alphabetically.
- [ ] **285. Stage probability:** Assign a default close probability and explain its limitations.
- [ ] **286. Pipeline board:** Show open deals grouped by stage.
- [ ] **287. Drag-and-drop:** Move a deal between stages and confirm the server accepts the transition.
- [ ] **288. Invalid transition:** Reject a move that skips a required step.
- [ ] **289. Stage history:** Record old stage, new stage, actor, and time.
- [ ] **290. Time in stage:** Calculate how long a deal has spent at its current stage.
- [ ] **291. Stalled deal:** Define a threshold for no stage or activity progress.
- [ ] **292. Pipeline value:** Sum deal values by stage with currency handled explicitly.
- [ ] **293. Weighted value:** Multiply value by probability and label it as an estimate.
- [ ] **294. Multiple pipelines:** Decide whether different teams need distinct stage sequences.
- [ ] **295. Stage rename:** Preserve historical reports when a stage label changes.
- [ ] **296. Won stage:** Require a close date and final amount before marking Won.
- [ ] **297. Lost stage:** Require a lost reason and keep the opportunity's history.
- [ ] **298. Reopen deal:** Define how a closed deal returns to an open stage.
- [ ] **299. Board filter:** Filter by owner, account, close period, and amount range.
- [ ] **300. Pipeline test:** Verify totals and transitions with deals in several stages.

## 16. Email and message handling

Connect outreach to CRM history while respecting consent.

- [ ] **301. Outbound email:** Send a simple message to a permitted contact and log the result.
- [ ] **302. Sender identity:** Show which user or shared mailbox sent the message.
- [ ] **303. Email template:** Store a reusable draft with editable subject and body.
- [ ] **304. Template variable:** Insert a contact name safely and handle missing values.
- [ ] **305. Draft:** Save an unfinished message without sending it.
- [ ] **306. Recipient validation:** Check the address and contact preference before sending.
- [ ] **307. Opt-out:** Suppress marketing outreach to a contact who opted out.
- [ ] **308. Transactional message:** Distinguish service-related email from marketing outreach.
- [ ] **309. Delivery status:** Record queued, sent, failed, and bounced states.
- [ ] **310. Retry policy:** Retry temporary send failures without sending duplicates.
- [ ] **311. Thread:** Group replies with the original message using provider identifiers.
- [ ] **312. Inbound reply:** Match a received message to the correct contact and deal.
- [ ] **313. Unmatched inbox:** Put ambiguous inbound messages in a review queue.
- [ ] **314. Attachment safety:** Limit file type and size and scan where appropriate.
- [ ] **315. Message preview:** Render content safely without executing embedded scripts.
- [ ] **316. Reply action:** Let a user reply from the linked record with the thread intact.
- [ ] **317. Open tracking:** Decide whether tracking is needed and explain its privacy implications.
- [ ] **318. Bounce:** Mark an invalid address and stop repeated sends.
- [ ] **319. Email timeline:** Show sent and received messages in record history.
- [ ] **320. Message test:** Simulate send failure, retry, opt-out, and reply matching.

## 17. Meetings, calls, and channels

Treat communication channels as sources of events, not separate CRMs.

- [ ] **321. Calendar event:** Create a meeting with time, attendees, and linked CRM record.
- [ ] **322. Availability:** Check whether a proposed meeting overlaps existing commitments.
- [ ] **323. Meeting outcome:** Record what happened and the next action after a meeting.
- [ ] **324. Call disposition:** Define outcomes such as Connected, Voicemail, and No answer.
- [ ] **325. Call direction:** Distinguish inbound from outbound calls.
- [ ] **326. Call duration:** Save elapsed seconds and display a human-friendly duration.
- [ ] **327. Phone integration boundary:** Define what a provider adapter can do without owning CRM rules.
- [ ] **328. Webhook:** Receive a provider event through a documented HTTP endpoint.
- [ ] **329. Webhook authentication:** Verify the sender or signature before accepting an event.
- [ ] **330. Webhook deduplication:** Ignore a repeated provider event using its external ID.
- [ ] **331. Webhook ordering:** Handle an end event arriving before a start event.
- [ ] **332. Message channel:** Define a common activity shape for email, phone, and chat.
- [ ] **333. Channel preference:** Record whether a contact prefers email, phone, or another channel.
- [ ] **334. Time-window rule:** Avoid scheduling outreach outside permitted contact hours.
- [ ] **335. Conversation:** Group related messages across one customer interaction.
- [ ] **336. Recording consent:** Decide when call recording is allowed and how consent is noted.
- [ ] **337. Recording access:** Restrict playback and downloads to authorized users.
- [ ] **338. Provider outage:** Keep CRM usable when a communication provider is unavailable.
- [ ] **339. Manual fallback:** Let a user log a call without a telephony integration.
- [ ] **340. Channel test:** Replay duplicate and out-of-order provider events safely.

## 18. Lists, search, and data quality

Help users find records and trust the results.

- [ ] **341. List view:** Show useful columns for leads, contacts, accounts, and deals.
- [ ] **342. Column choice:** Let a user choose which approved fields appear in a list.
- [ ] **343. Saved view:** Persist a named combination of filters, sort, and columns.
- [ ] **344. Personal view:** Keep a saved view visible only to its creator.
- [ ] **345. Shared view:** Let authorized team members use a common saved view.
- [ ] **346. Quick filter:** Filter by status or owner without opening a complex editor.
- [ ] **347. Filter grammar:** Define AND, OR, equality, empty, and date range behavior.
- [ ] **348. Full-text search:** Search names and notes while applying record permissions.
- [ ] **349. Search ranking:** Put exact name matches ahead of loose text matches.
- [ ] **350. Search suggestion:** Show a few likely records as the user types.
- [ ] **351. Pagination cursor:** Fetch the next page without unstable offsets if records change.
- [ ] **352. Result count:** Show a count without loading every record into the browser.
- [ ] **353. Duplicate rule:** Define likely matches by normalized email, phone, or domain.
- [ ] **354. Duplicate review:** Show potential duplicates for a person to confirm.
- [ ] **355. Merge preview:** Show records and links that will change before a merge.
- [ ] **356. Merge audit:** Record the surviving ID and source IDs after a merge.
- [ ] **357. Data completeness:** Show missing high-value fields without forcing fake values.
- [ ] **358. Stale data:** Flag records whose details have not been checked recently.
- [ ] **359. Bulk edit:** Update selected records with permission checks and a result summary.
- [ ] **360. Search test:** Verify restricted records never appear in results or counts.

## 19. Custom fields, layouts, and preferences

Let teams adapt the CRM without making core behavior unpredictable.

- [ ] **361. Custom field:** Define a field's name, label, type, and owning record type.
- [ ] **362. Field type:** Support text, number, date, boolean, choice, and relation intentionally.
- [ ] **363. Field validation:** Check custom values on the server using their definitions.
- [ ] **364. Required custom field:** Decide when a team may require a field on creation or transition.
- [ ] **365. Default custom value:** Fill a default server-side and allow an explicit override.
- [ ] **366. Choice options:** Maintain valid choices and plan what happens to retired values.
- [ ] **367. Custom field storage:** Choose JSON or separate value tables and document the tradeoff.
- [ ] **368. Schema migration:** Migrate values when a custom field changes type.
- [ ] **369. Field permission:** Hide or make a sensitive custom field read-only for some users.
- [ ] **370. Form layout:** Group fields into clear sections on a record page.
- [ ] **371. Layout preference:** Let a user reorder sections without changing teammates' pages.
- [ ] **372. Team layout:** Let an authorized manager define a shared default layout.
- [ ] **373. List preference:** Remember a user's selected columns and sort order.
- [ ] **374. Validation preview:** Show how a proposed field rule affects existing records.
- [ ] **375. Field archive:** Retire a field without silently deleting its old values.
- [ ] **376. Computed field:** Calculate a display value from source fields without confusing it with stored data.
- [ ] **377. Page action:** Add a custom action through a small extension interface.
- [ ] **378. Extension boundary:** Keep custom code from bypassing core permission checks.
- [ ] **379. Configuration export:** Save field and layout definitions so environments can be compared.
- [ ] **380. Customization test:** Add a field and verify create, edit, search, and export behavior.

## 20. Workflow and automation

Automate repeated work with visible triggers and safe retries.

- [ ] **381. Business event:** Emit a named event when a lead is created or a deal stage changes.
- [ ] **382. Trigger:** Define which event starts an automation rule.
- [ ] **383. Condition:** Check record fields before taking an action.
- [ ] **384. Action:** Assign an owner, create a task, or send a notification.
- [ ] **385. Rule order:** Decide how multiple matching rules execute.
- [ ] **386. Workflow state:** Keep a run record with pending, running, succeeded, or failed status.
- [ ] **387. Background job:** Perform slow work outside the user's request.
- [ ] **388. Queue:** Add a durable place for work awaiting execution.
- [ ] **389. Retry:** Reattempt temporary failures with a bounded schedule.
- [ ] **390. Dead-letter queue:** Preserve jobs that repeatedly fail for inspection.
- [ ] **391. Idempotent action:** Prevent a retry from creating duplicate tasks or messages.
- [ ] **392. Schedule:** Run a rule at a future time, such as a due-date reminder.
- [ ] **393. Delay:** Wait a defined period after an event before evaluating a condition.
- [ ] **394. Cancellation:** Stop a scheduled action if the record no longer qualifies.
- [ ] **395. Loop prevention:** Prevent an automation's own update from triggering endlessly.
- [ ] **396. Execution log:** Show why a rule ran and what it changed.
- [ ] **397. Dry run:** Preview which records a rule would affect before enabling it.
- [ ] **398. Rule ownership:** Restrict who may create or enable automation.
- [ ] **399. Manual override:** Let a user reverse an automated assignment with an audit record.
- [ ] **400. Automation test:** Verify retries, duplicate events, cancellation, and permissions.

## 21. Products, pricing, quotes, and handoff

Extend a deal into a commercial proposal without turning the CRM into an accounting system.

- [ ] **401. Product catalog:** Create a small list of products or services with stable identifiers.
- [ ] **402. Product category:** Group catalog entries for browsing and reporting.
- [ ] **403. Price book:** Define a price for a product in a currency and effective period.
- [ ] **404. Deal line item:** Add a product, quantity, unit price, and discount to a deal.
- [ ] **405. Subtotal:** Calculate line totals on the server using decimal arithmetic.
- [ ] **406. Discount:** Define whether discounts apply per line or to the whole proposal.
- [ ] **407. Tax estimate:** Label estimated tax separately from final invoicing.
- [ ] **408. Multi-currency amount:** Keep original currency and exchange assumptions visible.
- [ ] **409. Exchange rate:** Record the source and time of any converted reporting amount.
- [ ] **410. Quote:** Create a versioned proposal linked to a deal.
- [ ] **411. Quote revision:** Preserve earlier versions when price or scope changes.
- [ ] **412. Approval threshold:** Require manager approval for a discount above a chosen limit.
- [ ] **413. Quote expiration:** Show when an offer stops being valid.
- [ ] **414. Proposal export:** Generate a readable document using only permitted deal data.
- [ ] **415. Acceptance:** Record whether and when the buyer accepted a proposal.
- [ ] **416. Order handoff:** Define the data another system would need after a win.
- [ ] **417. Customer handoff:** Record the implementation owner and promised next steps.
- [ ] **418. Renewal date:** Track a future renewal opportunity without confusing it with the original deal.
- [ ] **419. Upsell opportunity:** Link a new deal to an existing account and product history.
- [ ] **420. Quote test:** Verify totals, revision history, and approval rules with sample data.

## 22. Metrics and reporting

Define metrics carefully before drawing charts.

- [ ] **421. Metric definition:** Write the exact numerator, denominator, time window, and filters for one KPI.
- [ ] **422. Lead volume:** Count leads created by day, week, and source.
- [ ] **423. Conversion rate:** Define which leads count as converted and the population used.
- [ ] **424. Win rate:** Divide won deals by an explicitly defined set of closed deals.
- [ ] **425. Average deal size:** Calculate a mean and show how outliers affect it.
- [ ] **426. Sales cycle length:** Measure time from a chosen start event to a chosen close event.
- [ ] **427. First-response time:** Measure delay between lead arrival and first meaningful contact.
- [ ] **428. Activity count:** Count calls and meetings without treating quantity as quality.
- [ ] **429. Task completion:** Track completed and overdue tasks over a fixed period.
- [ ] **430. Pipeline snapshot:** Save values as they appeared on a reporting date.
- [ ] **431. Historical trend:** Avoid rewriting last month's chart when current stage values change.
- [ ] **432. Dimension:** Break down a metric by owner, team, source, or region.
- [ ] **433. Date grain:** Choose day, week, or month consistently for a chart.
- [ ] **434. Date boundary:** Test reports across time zones and month-end boundaries.
- [ ] **435. Currency aggregation:** Avoid summing unlike currencies without a conversion rule.
- [ ] **436. Dashboard:** Show a few metrics that answer real manager questions.
- [ ] **437. Drill-down:** Let a user open the permitted records behind a chart point.
- [ ] **438. Report permission:** Ensure counts and drill-down use the same visibility rules.
- [ ] **439. Exported report:** Include filters, period, timezone, and generation time.
- [ ] **440. Report test:** Calculate a small dataset by hand and compare it with API results.

## 23. Forecasting and pipeline inspection

Treat forecasts as uncertain decisions, not guaranteed sums.

- [ ] **441. Forecast period:** Choose the month or quarter for expected closes.
- [ ] **442. Commit category:** Define Pipeline, Best case, Commit, and Omitted in plain language.
- [ ] **443. Rep judgment:** Allow an owner to override a default probability with an explanation.
- [ ] **444. Expected value:** Compute value times probability and state the assumption.
- [ ] **445. Weighted pipeline:** Aggregate expected values with currency conversion rules.
- [ ] **446. Forecast snapshot:** Save what each owner predicted at a point in time.
- [ ] **447. Forecast change:** Show which deals caused a forecast to rise or fall.
- [ ] **448. Close-date slip:** Detect a deal moved to a later period.
- [ ] **449. Stage regression:** Detect a deal moved backward and record why.
- [ ] **450. Pipeline coverage:** Compare open opportunity value with a target.
- [ ] **451. Quota:** Define a target for a user and a time period.
- [ ] **452. Attainment:** Compare won value with quota using matching currencies and periods.
- [ ] **453. Forecast accuracy:** Compare a past forecast snapshot with actual closed value.
- [ ] **454. Confidence interval:** Explore a range of plausible outcomes instead of one number.
- [ ] **455. Scenario:** Model what changes if several large deals slip.
- [ ] **456. Deal risk:** Flag missing next steps, inactivity, and repeated close-date changes.
- [ ] **457. Manager inspection:** Build a view of risky deals with clear reasons.
- [ ] **458. Manual adjustment:** Record manager judgment separately from source deal data.
- [ ] **459. Forecast permission:** Restrict individual and team forecasts appropriately.
- [ ] **460. Forecast test:** Check snapshots and calculations across a period boundary.

## 24. Import, export, and external systems

Move data across boundaries without losing provenance or permissions.

- [ ] **461. CSV import:** Accept a file of leads and preview rows before writing.
- [ ] **462. Column mapping:** Map source columns to CRM fields explicitly.
- [ ] **463. Validation preview:** Report missing required values and invalid choices by row.
- [ ] **464. Partial failure:** Decide whether a bad row blocks the whole import or only itself.
- [ ] **465. Import transaction:** Save an import batch and its results so a user can inspect it.
- [ ] **466. Duplicate policy:** Choose skip, update, or review for likely matching records.
- [ ] **467. Import rollback:** Design a safe way to undo a new-record import batch.
- [ ] **468. CSV export:** Export only records and fields the user may read.
- [ ] **469. Export manifest:** Include selected filters, row count, and generation time.
- [ ] **470. Scheduled export:** Decide who may schedule a recurring data export.
- [ ] **471. External identifier:** Store a provider's record ID separately from your own ID.
- [ ] **472. Integration adapter:** Isolate provider-specific request and response formats.
- [ ] **473. OAuth or API key:** Choose an appropriate authentication method for one integration.
- [ ] **474. Credential storage:** Encrypt or delegate secret storage and never return secrets to the browser.
- [ ] **475. Sync direction:** State whether CRM pushes, pulls, or synchronizes both ways.
- [ ] **476. Conflict policy:** Decide which system wins when both change the same field.
- [ ] **477. Sync cursor:** Track the last successfully processed external update.
- [ ] **478. Webhook receiver:** Authenticate, validate, deduplicate, and acknowledge an incoming event.
- [ ] **479. Integration status:** Show last success, last error, and records needing review.
- [ ] **480. Sync test:** Simulate duplicate, delayed, malformed, and failed provider events.

## 25. Security, privacy, and trust

Protect customer information and make sensitive actions reviewable.

- [ ] **481. Threat model:** List likely misuse of login, search, export, attachments, and public forms.
- [ ] **482. Trust boundary:** Identify where untrusted browser and provider input enters your system.
- [ ] **483. SQL injection:** Use parameterized queries and test a malicious search value.
- [ ] **484. Cross-site scripting:** Escape user text and sanitize rich content before display.
- [ ] **485. Cross-site request forgery:** Verify state-changing cookie requests need the right token or origin.
- [ ] **486. Access-control test:** Attempt direct URLs and API calls for another user's records.
- [ ] **487. File upload:** Restrict size and type and store files outside executable paths.
- [ ] **488. File download:** Recheck record permission at download time.
- [ ] **489. Sensitive field:** Identify data that needs masking or restricted access.
- [ ] **490. Encryption in transit:** Serve deployed traffic through HTTPS.
- [ ] **491. Encryption at rest:** Understand what the database and backup encryption protect.
- [ ] **492. Secret management:** Keep keys out of source control, logs, and browser bundles.
- [ ] **493. Audit log:** Record who changed important fields and when.
- [ ] **494. Audit integrity:** Prevent ordinary users from editing audit entries.
- [ ] **495. Data retention:** Define how long inactive leads, messages, and logs remain.
- [ ] **496. Deletion request:** Design a process to find and remove or anonymize a person's data.
- [ ] **497. Consent record:** Store what the person consented to, when, and from which source.
- [ ] **498. Data minimization:** Remove a field that does not support a clear business purpose.
- [ ] **499. Backup access:** Restrict who can read customer-data backups.
- [ ] **500. Security review:** Recheck a new feature's inputs, permissions, outputs, and logs before release.

## 26. Tests, operations, and release

Make the custom CRM safe to change and possible to run.

- [ ] **501. Unit test:** Test a pure qualification or pricing rule with several cases.
- [ ] **502. Integration test:** Test an API action against a real test database.
- [ ] **503. Browser test:** Automate creating a lead and finding it in the list.
- [ ] **504. Contract test:** Assert the fields and types an endpoint promises to the UI.
- [ ] **505. Permission regression:** Run the same read and write cases under two user identities.
- [ ] **506. Migration test:** Apply schema changes to a copy of older sample data.
- [ ] **507. Fixture:** Keep small, believable sample records for repeatable tests.
- [ ] **508. Test isolation:** Ensure one test does not depend on another test's records.
- [ ] **509. Continuous integration:** Run formatting, static checks, and tests on every change.
- [ ] **510. Build artifact:** Produce a frontend build and verify it serves correctly.
- [ ] **511. Deployment configuration:** Separate development, staging, and production settings.
- [ ] **512. Health check:** Report whether the API and database are available.
- [ ] **513. Structured log:** Record request IDs and errors without leaking customer details.
- [ ] **514. Error monitoring:** Surface failed requests and background jobs for investigation.
- [ ] **515. Performance baseline:** Measure one list query and one record page before optimizing.
- [ ] **516. Slow query:** Use a query plan to improve an actual measured bottleneck.
- [ ] **517. Backup:** Take a database backup and verify it includes the needed data.
- [ ] **518. Restore drill:** Restore a backup into a separate environment and open records.
- [ ] **519. Release checklist:** Document migration, smoke test, rollback, and owner for a release.
- [ ] **520. Retrospective:** Review what the CRM now does, what you understand, and the next smallest slice.
