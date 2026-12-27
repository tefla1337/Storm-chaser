# How did the snow ride? Rate each row from its words alone

Each row holds sentences about one day with fresh snow in the mountains of northern Colorado: cut from the reports of people who were out that day (`field_reports`, sometimes several people in different places). Every number was replaced by "#". Many rows are thin, and many sentences are about where people went, the snowpack's layers or avalanches.

Give each row a rating for **how good the snow was to ski on that day**, in the writer's words:
- 5: excellent. Praise with no reservation (cold smoke, bottomless, fantastic riding).
- 4: good. Soft, light or creamy snow, or praise with small reservations.
- 3: middling. Mixed: good in sheltered spots and spoiled elsewhere, or dense but fun.
- 2: poor. Mostly heavy, upside down, wind-damaged, crusted, damp or hard work.
- 1: bad. The words only complain (rain crust, breakable, wet, wind hammered all over).
- `-`: no statement on how the snow rides or on the state of its surface. Use it when the words are only about where to go, avalanches, plans, or snow in general.

Rules: use only the words in the row. Don't guess the date, look anything up, or open any other file. If people disagree, weigh them together. Judge each row by itself.

Write a CSV with the header `id,rating` and one line per row, every id once.
