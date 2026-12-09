---
name: writing-style
description: "Use for any text you write: docs, comments, commit messages, pull request text, UI copy. Plain words, no AI tells."
---

# Writing style: plain text that does not read as machine-made

Applies to everything you write: docs, comments, commit messages, pull request text, error messages, the words in the interface and the paper.

Run the `humanizer` skill over any text longer than a few sentences before you hand it in. The list below comes from Wikipedia's "Signs of AI writing" guide.

## Rules

1. **Plain words.** "use", not "utilize". "help", not "facilitate". "so", not "in order to".
2. **No em dashes.** Use a period, a comma, a colon or parentheses. Do not swap them for spaced en dashes. CI fails on an em dash.
3. **Cut the words that give it away:** delve, crucial, pivotal, tapestry, landscape, realm, testament, vibrant, seamless, robust, comprehensive, leverage, streamline, ensure, foster, underscore, showcase, "it is important to note".
4. **No padding.** No opening that restates the question. No closing that restates the text. No "In conclusion".
5. **No forced threes.** Do not group things in threes to sound complete. List the real number.
6. **No "not just X, but Y"** and no "more than a tool, it is a partner".
7. **Say the specific thing.** Replace "improves performance" with what got faster and by how much. Replace "various" and "several" with the number.
8. **Active voice, short sentences.** One idea each. Vary length a little.
9. **No promotional tone.** Describe, do not sell.
10. **Do not hedge in stacks.** Say it, or say what you do not know.
11. **Research claims need a source or a number.** A rate comes from code in `backend/apps/analysis/`, never typed by hand. If there is no result yet, say there is no result yet.

## Interface text

- Buttons are verbs: "Save read", "Invite reader". Not "Submit" and not "Click here".
- Say what will happen, then what to do next. Errors say what went wrong and how to fix it. No blame, no codes alone.
- Empty states say why it is empty and the next step.
- One name for one thing, everywhere. The answers are "positive", "negative" and "uncertain". A reader is a "radiologist" in the interface and `reader` in code. Pick one and keep it.
- Headings use sentence case.

## Commit and pull request text

The steps and the template headings are in the `pull-request` skill.

- Subject: what changed, in the present tense, under 70 characters.
- Body: why, and how you checked it. Not a list of every file.

## Check before you finish

- [ ] Search for em dashes and en dashes: none
- [ ] None of the words in rule 3
- [ ] Every claim is specific or removed
- [ ] You read it aloud once and it sounds like a person
