---
titulo: The daily review
resumen: Once a day, an agent rereads the conversations and proposes corrections to the memory.
---
During the day, agents write things down in a hurry, in the middle of their work, and some notes turn out wrong or go out of date. **Once a day, another agent rereads the new conversations** and compares them with the profile, the notes and the wiki. The process is inspired by the way memories are consolidated during sleep.

## The stages of the review

1. **When the computer is switched on**, a program checks whether that day’s review has been done. If it has not, and there are new conversations, it launches an agent in the background.
2. **The review agent reads and makes proposals.** It looks for preferences that nobody wrote down, notes that are no longer true, duplicates and information that ought to be in a different layer. It does not change any files: the program saves its proposal in a file, with the current and the proposed text for each point.
3. **The agent in the next session checks each point** and applies those that prove correct. The review makes mistakes too: in the first one ever carried out, one of its eleven findings was false.
4. **It then tells the user** in a few lines. The previous text is saved so that any change can be undone.

The user does not have to approve anything in advance, with one exception: they are asked before a preference is removed because they no longer seem to follow it. In addition, quotations from the user are never altered.

## The weekly pass

Once a week, the review also goes over the whole profile:

- **It puts each inbox entry** in its place. If the preference was already there, it is not added; if it contradicts another, it corrects it; if it is new, it goes to the core or an annex.
- **It looks for repeated preferences**, contradictions and misplaced points.
- **It measures each document**, which has a limit and a lower target. A document that exceeds its limit is cut back to the target, to leave some room and avoid having to trim it every day.

| Document | Limit | Target |
|---|---|---|
| Core of the profile | 6,500 words | 5,500 words |
| Each annex | 2,000 words | 1,600 words |
| Index of the notes | 1,000 words | 800 words |

If the inbox exceeds 800 words before the next pass is due, the review puts its entries in place that same day.

## The expected result

In the tests published by Anthropic, a wiki built with a process of this kind raised the proportion of questions about a set of documents that the agent answered correctly [from 13% to 48%](https://www.anthropic.com/research/components-of-agent-memory).
