# Legacy data

This directory contains historical data used by version 1 of the analysis.

## Source

### Wishlists

The file `top_wishlists.json` is a manual compilation of the
[top 200 most wishlisted upcoming Steam games](https://store.steampowered.com/search/?filter=popularwishlist)
from the first eight pages, as of August 16, 2019.

### Followers

The file `upcoming_games.json` is the output of `download_hype.py` and contains
the most followed upcoming Steam games, with the minimum number of followers
arbitrarily set to 5000.

SteamHype.com and its API are unavailable. These files are retained for
reproducing the historical analysis; use `data_v2/` for the Steam/SteamDB
snapshots.
