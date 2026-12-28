# What the written updates would have to say for v2

Items 1, 4, 7 and 8 are in force since December 26 (PR 283). The rest is a proposal: `pipeline/SCAN.md` is the rule until v2 goes live and Aybars has said yes to the change. `v2/sample-words.md` is December 26's
morning update rewritten this way, and `pipeline/storms.py` and `pipeline/app_data.py` (this branch) already read it.

## `live/overview.md`
1. **Overall: 250 to 300 words, told in order.** What just fell, the quiet days, the next storm, the one that matters, what to watch. Paragraphs, the way you'd tell a friend
   who skis. No bold openers, no list, no single dramatic sentence. "I" for our view. Our own numbers only: model amounts are on the page already and go stale within hours.
   Above each paragraph, a line with the days it covers (in force since December 28; `pipeline/SCAN.md`, "Overall, its shape"). The app reads it as `overview.story`.
2. **`## Storms` (after v2 is live).** One block a storm, for each one where our most likely is 3" or more somewhere. `python3 pipeline/storms.py` prints the headings;
   add a name after the last dot. Under it one or two plain paragraphs, no labels: what kind of storm it is, then how sure we are and what we're waiting to see. About 50 words, 80 at most.
   Words are matched to our numbers by date, so one that matches nothing is named as a problem on the page and never dropped in silence.
3. **What changed: two to four plain sentences on why** (in force since December 28: `pipeline/SCAN.md`, "The web app's overview" and "The voice"). The table under it lists every number that moved.

   **Long range** the same way: plain paragraphs, no bold leads such as "Where the snow goes." or "How sure."

## `live/states.md`, a trip's row
4. **`take`, in place of `for`, `against` and `shoes`** (Aybars, Dec 26: "just write like a normal ... human"): three to five plain paragraphs, no labels and no bold. Its first sentence stands
   alone on the front page, so the answer goes there. What to book or reserve now goes in the last one. `decide` stays.
5. **Why and the cases hold no model amounts.** They may say "the European is the snowy one"; the page has the inches.

## `live/forecasts.csv`
6. **`start=chart` or `start=utah` in a row's note** at Alta and Jackson, as `fam_total.py` prints it. The page says under the number why ours sits below or above the models.

## Everywhere
7. **Highlands is the name for skiing, Snowmass for the number.** "9" at Snowmass, about the same at Highlands" (Aybars, Dec 26: they ski Highlands most times; Snowmass stays graded).
8. **Name a day by one thing.** Either the morning report it is on or the day the snow falls, and say which: "on Sunday's report" or "falls Saturday night".
9. **Call snow light or heavy by the table's own number, for the same morning** (design audit, Dec 27). 11:1 or less is heavy, 12 to 14:1 is medium, 15:1 or more is fluffy. "Lighter than what's under it" is fine; "light" isn't
   when the table says 12:1. A cold storm with 10:1 on its first morning is heavy that morning.
10. **One name for each storm, for the days its snow falls and not its morning reports (Aybars, Dec 28), the same in every row and on every page**, and no tiers: "the longer trip", "a short chase", "a day trip". The page turns "Tier 1" to "longer trip" by itself until then.
