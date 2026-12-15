# Extraction spec: precipitation amounts in NWS Area Forecast Discussions

You are given 30 archived NWS Area Forecast Discussions in `/home/claude/work/afd-sample/texts/`
(one file each, plain text, US government text). Read every file in full and extract every stated
**amount of snow or liquid precipitation**. This is a test of extraction accuracy: three readers do the
same job independently and the outputs are compared number by number.

## What counts as an amount
- A snowfall accumulation, forecast or observed: "6 to 12 inches", "up to a foot", "1-2 feet",
  "an additional 2-4 inches", "storm totals near 20 inches".
- A liquid amount (QPF, water, SWE, rainfall): "0.50 to 1.00 inch of liquid", "QPF near 0.75".
- A snowfall **rate** ("1 to 2 inches per hour"): include it, with `unit` = `snow_in_per_hr`.

## What does not count
Snow levels and elevations, temperatures, wind speeds, probabilities and percentages, snow ratios
(e.g. "15:1"), times and dates, pressure levels, snow depth on the ground, ice or rain rates in other
units, and amounts in the aviation, fire weather or marine sections that are not precipitation.
Skip boilerplate product headers and the list of watches and warnings at the bottom (the "WWA" block),
unless an amount is written there in words.

## Rules
1. **Nothing invented.** Record only numbers written in the text. Do not compute totals, do not turn
   words like "significant" or "light" into numbers, and do not carry an amount from one sentence to
   another place or period the text does not attach it to.
2. One record per stated amount per place. If one sentence gives "4-8 inches in the valleys and 1-2
   feet in the mountains", that is two records. If one amount is given for a list of places ("the
   Tetons and Wind Rivers"), that is one record with the place written as in the text.
3. Convert feet to inches (1 foot = 12). "A foot" = 12. "A couple of inches" = 2. "A few inches" is
   not a number: skip it. "Around/near/about 6 inches": lo = hi = 6. "Up to 8 inches": lo = null,
   hi = 8. "8 inches or more", "over 8", "8+": lo = 8, hi = null. "Less than an inch", "under 1":
   lo = null, hi = 1. "A trace" or "a dusting": skip.
4. If the same amount for the same place and period is repeated in two sections of one discussion
   (for example in the synopsis and again in the short-term section), record it each time it appears.
5. `kind`: `forecast` if it is expected to fall, `observed` if it has already fallen or is a report.

## Output
Write one file, the path you were given, as JSON Lines: one JSON object per record, in the order the
amounts appear, files in name order.

```
{"file": "03_SLC_utah-2022-11-28.txt", "unit": "snow_in", "lo": 6, "hi": 12, "kind": "forecast",
 "place": "upper Cottonwoods", "period": "through Tuesday morning", "quote": "6 to 12 inches in the upper Cottonwoods"}
```

- `file`: the file name. `unit`: `snow_in`, `water_in` or `snow_in_per_hr`.
- `lo`, `hi`: numbers in inches, or null as rule 3 says.
- `place`: the place words as written, or null if the sentence names none.
- `period`: the time words as written, or null if the sentence gives none.
- `quote`: the exact words from the text that contain the amount, at most 25 words.

If a file contains no amounts, write one line for it: `{"file": "<name>", "none": true}`.
After the last record write nothing else in the file.

## Working rules
- Read only the `texts/` folder and this spec. **Do not open any other file under
  `/home/claude/work/afd-sample/`**: the other readers' outputs must not be seen.
- Do not use the web. Do not change the texts.
- When done, reply with: the number of records per file, and a short list of any passages where the
  rules did not clearly say what to do (file, quote, what you decided). Keep that list honest; it is
  how the spec gets fixed before the bulk run.
