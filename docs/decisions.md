# Decisions

Why the project works the way it does, and what each choice costs.

### Compare facts, not sentences

A good translation changes the wording and keeps the facts. So the checker pulls out dates, dollar amounts, percentages, phone numbers, form numbers and time limits, turns each into a value that has no language ("Nov. 16, 2026" and "16 de noviembre de 2026" both become `2026-11-16`), and compares the values.

The cost: a mistranslated sentence with the right numbers in it is not noticed.

### Rules first, no AI model yet

Rules give the same answer every time, cost nothing to run, and can be tested exactly. They also give a baseline: if a language model is added later to judge wording, its results can be measured against something.

### Compare whole pages, then look for the matching paragraph

A fact counts as missing only if it appears nowhere on the other page. Translated pages often put the same fact in a different paragraph, and comparing paragraph by paragraph would report all of those.

The cost: if a date appears twice in English and only one of the two is dropped in Spanish, the checker does not notice.

When both pages have the same number of text blocks, a missing value and an extra value in the same block are reported as one changed value.

### Weak evidence can cancel an alarm but never raise one

English says "under 21" where Spanish says "menor de 21 años". The English version has no unit, so it is too vague to report by itself, but it is enough to show that the Spanish page did not invent the number. "Un día festivo" (a holiday) is handled the same way, because it is not a one-day limit.

### Form numbers are reported only when the pages line up

Pages often link to different related forms, which is not a mistake. Reporting every difference produced mostly noise.

### Plant mistakes to measure the checker

`samepage measure` changes one random number at a time in the real Spanish pages and counts how often the checker reports something new. The planting code does not use the checker's own patterns, so it also changes numbers the checker cannot see. That makes the score lower and more honest.

It does not measure false alarms. Those need a person who reads both languages, which is what `data/reviews.json` is for.

### A static site with no server

The results change only when pages are scanned again, so the site is plain HTML, CSS and JavaScript that reads two JSON files. There is nothing to log in to, pay for or keep running.

### Robot Framework for the browser tests

The test names and steps read like sentences, so someone who does not code can see what is covered. Each test builds a tiny pair of pages with one known mistake and checks what a visitor sees. The first run found a real bug: a day-first date inside the edition box was silently ignored.

### Ten seconds between requests

The robots.txt file on uscis.gov asks for a 10-second delay, and the scanner follows it. A full scan takes over half an hour. Page text is saved in `data/snapshots`, so tests and rebuilds never touch the government site.
