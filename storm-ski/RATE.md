# How did the snow ride? Rate each row from its words alone

Each row holds sentences cut from a morning backcountry bulletin near Alta, Utah, on a day with fresh snow (`that_morning`) and from the next morning's bulletin (`next_morning`, which often says how the day before went). Every number was replaced by "#". Many rows are thin or empty.

Give each row a rating for **how good the snow was to ski on that day**, in the writer's words:
- 5: excellent. Praise with no reservation (cold smoke, bottomless, fantastic riding).
- 4: good. Soft, light or creamy snow, or praise with small reservations.
- 3: middling. Mixed: good in sheltered spots and spoiled elsewhere, or dense but fun.
- 2: poor. Mostly heavy, upside down, wind-damaged, crusted, damp or hard work.
- 1: bad. The words only complain (rain crust, breakable, wet, wind hammered all over).
- `-`: no statement on how the snow rides or on the state of its surface. Use it when the words are only about where to go, avalanches, plans, or snow in general.

Rules: use only the words in the row. Don't guess the date, look anything up, or open any other file. If the two mornings disagree, `that_morning` describes the snow as the day starts and `next_morning` counts only where it speaks of the day before (often "yesterday"); if it plainly describes a change that came after, ignore that part. Judge each row by itself.

Write a CSV with the header `id,rating` and one line per row, every id once.
