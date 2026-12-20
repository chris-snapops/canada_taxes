# How to give a lecture

A lecture is a spoken walkthrough of one topic, delivered on a voice call with Claude (the user talking to Claude by voice in this project, not a phone call with anyone else). The user starts the call and says something like "lecture me about what Canada spends on health care, and how much comes from federal taxes versus Ontario taxes". Claude then talks through the topic at medium depth while the user listens, and the user cuts in with questions when they want more detail.

Each lecture is also saved as a script in `lectures/`, so it can be given again, updated, or picked up later.

## 1. Ground rules

1. **The lecture overrides the short-answer voice rule.** The user's general voice preference is short answers. During a lecture, talk at length; that is the point. Go back to short answers once the lecture ends.
2. **Only verified figures.** Every number and fact comes from the summary pages in `docs/pages/` or the source copies in `docs/sources/`. Nothing from memory. If something is not covered by a source, either leave it out or say plainly that it is not confirmed.
3. **Medium depth.** Cover every main part of the topic once, with the key numbers and ratios, and leave the fine detail for when the user asks. No fixed length: it takes as long as the topic needs.
4. **House style.** Never use em dashes (use commas). No deliberate typos. Two-space indentation in code.

## 2. Preparing a lecture

When the user asks for a lecture:

1. **Check for an existing script** in `lectures/` (see the list in `lectures/README.md`). If one covers the topic, reuse it. If the pages it is built on have changed since its date, update it first.
2. **Find the material.** Pick the summary pages that cover the topic (`docs/pages/*.html`) and note the figures, years, and ratios you will use, and the source copy and heading id each one comes from. For the health care example: `health-care.html`, `federal-transfers-to-ontario.html`, and `your-tax-bill.html` for the "your share" figures.
3. **If the site does not cover the topic,** say so at the start of the call and offer two choices: a shorter lecture on what is covered, or new research first, following `RESEARCH.md`. Do not fill the gap from memory.
4. **Write the script** to `lectures/<topic-slug>.md` (format in section 4), then add it to the list in `lectures/README.md`.
5. **Deliver it** (section 3).

On a call, keep the pause before speaking short: say in a sentence what the lecture will cover while the script is being prepared.

## 3. Delivering a lecture

### Structure

1. **Opening (about 30 seconds):** what the topic is, the one or two headline numbers, and the parts you will go through, in order.
2. **The parts,** one at a time. For each: what the money is for, how much, which government pays, and how it compares (ratios, shares, trend). Say clearly when you move from one part to the next ("That's hospitals. Next, doctors.").
3. **Wrap-up:** the three or four things worth remembering, and the open questions or gaps the sources leave.

### Speaking style

- **Talk, don't read a table.** Turn tables into a few sentences that pick out what matters.
- **Round numbers for the ear.** "About 92 billion dollars", not "$91,847 million". Give the exact figure only if the user asks.
- **Use ratios and comparisons.** "Roughly one dollar in every three", "about four times what Ottawa sends", "up about a third in ten years".
- **Always say the basis of a number** once per part: the year (and that it is a fiscal year), planned or actual, and nominal or adjusted for inflation.
- **Name the source in passing,** not as a citation: "according to Ontario's Public Accounts". Never read reference tags, file names, or URLs aloud.
- **Say when something is not confirmed** ("the sources don't give a total for that") rather than skipping over it.
- **The "your share" figures** are an illustration for a Toronto resident earning $100,000 (see `HANDOFF.md`). When you use them, say once that they spread the tax bill across spending in proportion, and are not a literal trace of dollars.
- **Federal versus Ontario.** When both governments pay for something, say which part comes from each, and whether the federal money arrives as a transfer to Ontario (so it shows up in both governments' books).

### Questions and interruptions

- When the user cuts in, stop and answer the question fully, at whatever depth they ask for. The short-answer rule does not apply here either.
- Then say where you were and carry on ("Back to doctors' pay, where we left off..."). The section headings in the script mark the place.
- If the question goes beyond the sources, say so, and offer to research it after the call.
- If the user asks for more detail on one area, go deeper there, then ask whether to continue with the rest or stay on it.
- If the user asks to stop, stop, and note in the script where the lecture ended.

## 4. Script format

File name: `lectures/<topic-slug>.md`, all lowercase, hyphens only, for example `lectures/health-care-federal-vs-ontario.md`.

```
# Lecture: <topic>

- Asked as: "<the user's request, in their words>"
- Written: <YYYY-MM-DD>
- Built from: <summary pages used, e.g. docs/pages/health-care.html>
- Years covered: <fiscal years, planned or actual>

## Opening

<What will be spoken, in full sentences.>

## <Part 1 name>

<Spoken text.>

## <Part 2 name>

...

## Wrap-up

<Spoken text.>

## Likely questions

- <Question>: <short prepared answer, with the figures>

## Not covered or not confirmed

- <Gaps and unverified items to mention if they come up>

## Sources

- <Figure or claim>: docs/sources/<file>.html#<heading-id>
```

Rules for the script:

- The spoken sections are written the way they will be said (rounded numbers, no tags), so the lecture sounds the same each time.
- Every figure in the spoken text appears in the Sources list with its source copy and heading id, so it can be checked. The citations live there, not in the spoken text.
- Keep the "Likely questions" list short: the follow-ups the user is most likely to ask, with the numbers ready.
- After a call, add any question the user actually asked, with the answer, to "Likely questions", and note anything you could not answer under "Not covered or not confirmed".

## 5. Keeping lectures current

- When a summary page is updated with new figures, check `lectures/README.md` for lectures built from that page and update their scripts and dates.
- Gaps found during a lecture that are worth researching go into `HANDOFF.md` under open questions or next steps.
