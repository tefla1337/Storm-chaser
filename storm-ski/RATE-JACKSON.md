# How did the snow ride? Rate each row from its words alone

Each row holds sentences about one day with fresh snow in the Tetons, near Jackson, Wyoming: cut from the reports of people who were out in the backcountry that day (`field_reports`, often several people in different places), from that morning's avalanche bulletin (`that_morning`) and from the next morning's (`next_morning`, which sometimes says how the day before went). Every number was replaced by "#". Many rows are thin, and many sentences are about where people went, the snowpack's layers or avalanches.

Give each row a rating for **how good the snow was to ski on that day**, in the writer's words:
- 5: excellent. Praise with no reservation (cold smoke, bottomless, fantastic riding).
- 4: good. Soft, light or creamy snow, or praise with small reservations.
- 3: middling. Mixed: good in sheltered spots and spoiled elsewhere, or dense but fun.
- 2: poor. Mostly heavy, upside down, wind-damaged, crusted, damp or hard work.
- 1: bad. The words only complain (rain crust, breakable, wet, wind hammered all over).
- `-`: no statement on how the snow rides or on the state of its surface. Use it when the words are only about where to go, avalanches, plans, or snow in general.

Rules: use only the words in the row. Don't guess the date, look anything up, or open any other file. `field_reports` count most, since those people skied that day; `that_morning` describes the snow as the day starts, and `next_morning` counts only where it speaks of the day before. If people disagree, weigh them together. Judge each row by itself.

Write a CSV with the header `id,rating` and one line per row, every id once.
