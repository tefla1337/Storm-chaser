# The Weather Service's written peak forecasts at our mountains, Nov 2020 to Dec 30 2026

Snow and water for 6 and 12 hour periods out to 48 hours (Jackson to day 5 to 7), two to four forecasts a day, October to May:
- `BOU.csv.gz`: Mt. Werner, Rabbit Ears, Berthoud, Loveland, Vail and Fremont Passes, Eisenhower Tunnel, Breckenridge Peak 8, Snowmass (the first two peaks from Nov 2020, all by 2021 but the tunnel, Oct 2024)
- `RIW.csv.gz`: Rendezvous Mountain (one product in Feb 2021, then from fall 2021), Teton Village (from Sep 2024)
- `SLC.csv.gz`: Alta, Alta/Snowbird in Little Cottonwood (from Nov 2021)

Source: products AVGBOU, AVGRIW and AVGSLC in Iowa State's public archive. Made by `research/nws_peak_text.py` on main (`pull`, then `cut`); columns and traps, among them the
early low and high ends that don't belong to their forecast, are in its header. Forecasts only. Nothing here is graded.
