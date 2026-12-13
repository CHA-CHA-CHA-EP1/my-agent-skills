---
name: flow-onboarding
description: Onboard someone to a system by turning its repositories into a short visual HTML book of each business flow, with TL;DR, diagrams, APIs, config, a check against downstream API specs and open questions. Use for flow onboarding, explaining how flows work, or designing a SaaS version of a flow.
---

# Flow onboarding

The reader knows basic programming but not the business. They must be able to explain each flow to someone else after reading. Write in the user's language (casual, plain Thai for Thai users); keep identifiers as in code.

## Source rules
- Code is the main source. State the branch and how far it is ahead of the last tag; production may differ.
- Sample config and `.env` files are not production values. Say so where you quote them.
- Mark three things apart: read in code, inferred (why something exists), proposed (not built).
- List repos that appear in the architecture but are not available. Do not fill them from guesses.
- Never copy secrets into the book.

## Downstream spec check
Code shows what we do, not how the other side says it must be used. For every outbound dependency that matters to a flow (third-party engine, partner platform, another team's API), read its real spec and compare.

1. Find the spec: a copy the user or their wiki or drive has, then the vendor's official docs. Ask for it if it is behind a login or a contract. Record title, version, date and link.
2. Read the intended usage first (call order, what each call returns for the next one), then the fields.
3. Compare per call: order, request fields (required, type, limits), response fields, error codes and retry rules, size and timeout limits, security requirements (one-time tokens, replay binding, signature, TLS), API or SDK version.
4. Write a table: item | spec says | our code does (repo and file) | status. Status is one of: matches, differs, we do not use it, spec is silent, not verified.
5. Explain what each difference could cause. Do not call it a bug before the owner confirms; the spec may be for another version or a private agreement may apply.

If no spec can be read, say so on the flow page. Do not rebuild the spec from our own code or from memory. Keep internal code, names and data out of web searches. Summarize the vendor's text and link to it instead of copying it.

## Steps
1. Get the architecture picture and the flow list. Map each box to a repo.
2. Per flow read in this order: `main` (routes, consumers) → handler → validator → usecase → outbound clients → consumers → repository queries. Then every config file and every env flag that changes behaviour.
3. Draft one flow first, including its downstream spec check, and send it, so the user can correct the shape early.
4. Build the rest, render, open it in a browser, look at the diagrams, then send.

## Book shape (one idea per page, paged navigation)
1. Start page: overview diagram of all flows, numbered A1.., B1.., C1.. per flow, with a short table.
2. Per flow:
   - **Summary and flow chart** (first page): TL;DR table with rows Client / We / We → third-party engine, plus one line for the result. Then a flow chart with decision points tagged with behaviour IDs.
   - Overview: L2 diagram when there are queues (show producer and consumer), then sequence diagrams.
   - L3: sequence with the tasks inside each service, tagged A1, A2.. per flow.
   - Request and response JSON, headers, result codes.
   - "Spec vs our flow": the intended sequence from the downstream spec, then the comparison table.
   - "Read the code in this order" table and observations (lost messages, missing retries, missing ownership checks).
3. Reference: full service names and endpoints; config per product; "what the system does today" table (ID, behaviour, switched on by, code location, keep/drop/change if SaaS).
4. Proposal pages (only if asked): kept apart from as-is pages. Keep the existing request contract unless the user says otherwise. State assumptions about other teams.
5. Last page: open questions.

## Diagrams
- Use full service names and real endpoint paths, not "Orch" or "Proc".
- Split a sequence diagram when it has more than about six participants.
- L2: solid = HTTP, blue dashed = Kafka, rounded = topic, dashed box = data store.
- Offer a `.drawio` copy of overview diagrams; say that it does not stay in sync.

## Working with the user
- Lead with the short version. Long tables are for lookup, not first reading.
- When the user says not to write yet, restate what you understood and wait.
- Open questions: add only the ones the user asks for, one at a time.
- "Done" means checked: say what was not run or verified.

## Template
`assets/template.html` shows the expected look with every page and diagram type (fictitious data). Open it before building, and match it.

| Diagram | Function | Use for |
| --- | --- | --- |
| L2 | `graph` | services, topics and stores, all flows or one flow |
| L3 | `l3` | tasks inside each service, in order |
| Sequence | `seq` | calls between services |
| Flow chart | `flowchart` | decisions and what switches them |

## Scripts
`scripts/booklib.py` (needs `pip install markdown`) gives `seq`, `l3`, `flowchart`, `graph`, `drawio` and `build`. Run `python3 scripts/example.py OUTDIR` to see the input format. Coordinates in `graph` are set by hand: render and look for overlaps.
