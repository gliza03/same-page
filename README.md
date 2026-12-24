# Same Page

**Finds facts that differ between the English and Spanish versions of U.S. immigration form pages.**

[**Live demo**](https://gliza03.github.io/same-page/) (no login, in English and Spanish)

![Same Page showing an English and a Spanish page side by side with the differing dates highlighted](docs/screenshot.png)

People use uscis.gov to file immigration forms correctly. When the English page is updated and the Spanish one is not, Spanish readers can see an old date or an old rule. Same Page compares the two versions of each form page and shows the differences side by side.

## How it works

1. **Scan** downloads each English page and follows its own link to the Spanish version.
2. **Extract** finds the dates, dollar amounts, percentages, phone numbers, form numbers and time limits, and turns them into values that do not depend on the language.
3. **Compare** reports values that are on one page and not the other, and dates written day first.
4. **Publish** writes the results to a static site.

The reasons behind each step are in [docs/decisions.md](docs/decisions.md).

## How well it works

<!-- score -->
I changed 460 random numbers in real Spanish pages, one at a time, and counted how many the checker noticed. It caught **240 of 460 (52%)**, across 26 page pairs.

| Kind of number | Caught | Planted | Rate |
|---|---:|---:|---:|
| Dollar amount | 5 | 5 | 100% |
| Form number | 113 | 253 | 45% |
| Numeric date | 74 | 75 | 99% |
| Other number | 4 | 83 | 5% |
| Time limit or age | 21 | 21 | 100% |
| Written date | 23 | 23 | 100% |

"Other number" is mostly things the checker does not read, such as street addresses and list numbers.

This score covers missed mistakes only. False alarms have not been measured yet, so treat every result as a lead until a person has checked it.

## Run it

You need Python 3.11 or newer. The browser tests also need Node.js.

```sh
pip install -e ".[dev]"
samepage build                      # compare the saved pages, write site/data.json
samepage measure                    # plant mistakes and score the checker
python -m http.server -d site       # open http://localhost:8000
```

`samepage scan --refresh` downloads every page again. It waits 10 seconds between requests because the site's robots.txt asks for that, so it takes over half an hour.

## Tests

```sh
pytest                              # unit tests
rfbrowser init chromium             # once, to install the test browser
robot --outputdir results tests/robot
```

The Robot Framework tests plant a known mistake, open the site in a real browser and check what a visitor sees.

## Record a human review

Each result has an id, which is the `id` of its card on the site. Add it to `data/reviews.json` as `"real"` or `"false_alarm"`, then run `samepage build`.

## Limits

- It compares facts, not wording. A bad translation with the right numbers is not noticed.
- It shows what the pages said when they were last scanned.
- It is an independent project, not affiliated with USCIS, and not legal advice.
