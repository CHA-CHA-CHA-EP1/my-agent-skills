---
name: "ground-up-explainer"
description: "Write a from-the-basics, step-by-step document or book that makes someone understand a topic, built by walking back through what they must know first. Use for 'explain X from scratch'."
---

# Ground-up explainer

Goal: produce a document the reader can follow from the very bottom to the target topic without ever hitting a term or idea that was not taught earlier. Never assume the reader already knows something just because it feels obvious to you. Do not quiz or interview the reader about their level; instead state the baseline openly and start from the floor.

## 1. Fix the target
Write one sentence: "After this, the reader can understand/do X." Also note why they want it (explain to a team, build it, decide whether to adopt it). This decides which companion pages in step 8 are needed.

## 2. Declare the baseline
At the top, list the few things the reader must already know (e.g. basic HTML/JS) and what tools they need. Keep it minimal and concrete. Everything above this baseline must be taught in the document.

## 3. Walk backwards
Starting from the target, repeatedly ask: "What must be understood first for this to make sense?" Apply the question to every answer until you reach the baseline. When unsure whether a prerequisite is needed, include it, briefly. Write the result as a prerequisite graph (concept -> its prerequisites).

## 4. Check the graph
- No cycles.
- No concept appears before its prerequisites.
- No chapter needs a term that no earlier chapter introduced (term-before-use). Scan every chapter for this before finalising.

## 5. Order bottom-up
Turn the graph into Parts and chapters, lowest first. Each chapter adds exactly one new idea and uses only ideas already taught.

## 6. Pain before solution
Before introducing the target (or any big idea), give the reader a chapter where they try the simple approach and feel its cost. Then the new idea arrives as the answer to a problem they have already met.

## 7. Chapter template
1. One-line definition or claim first.
2. Smallest example that works.
3. Explanation of that example piece by piece.
4. Check questions at the end, mixing three depths: recall (what is it), apply (use it in a new case), analyse/design (why this and not that). Put answers after the questions.
5. Pointer to the next chapter and why it comes next.

Use one analogy per big idea and keep it consistent across the document. Use a diagram when structure or timing matters.

## 8. Honest status
Keep a status page: for each part, whether the examples were actually run or only explained from documentation. Mark untested chapters at their top. The reader must be able to say truthfully what has and has not been tried.

## 9. Companion pages (only if the goal calls for them)
Glossary; common errors with causes; one-page cheat sheet; likely questions with answers; a short summary for talking to others. If the user has a real project or repo, ground examples in it rather than invented ones.

## 10. Verify
Run the code examples where possible and update the status page. Re-run the term-before-use scan. Fix any chapter that depends on something not yet taught.

## Output
Write in the user's language. Use the format that fits where it will live: a doc to keep and share, or the book tooling already in the repo (for example mdBook) if one exists.