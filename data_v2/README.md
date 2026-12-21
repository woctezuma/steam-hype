# Data

This directory contains snapshots of games with the most wishlists and the
highest number of followers.

## Source

### Wishlists

The file `steam.txt` is a compilation of the [top 250 most wishlisted upcoming
Steam games](https://store.steampowered.com/search/?filter=popularwishlist),
as of November 23, 2020.

### Followers

The file `steamdb.txt` is a compilation of the [top 250 most followed upcoming
Steam games](https://steamdb.info/upcoming/?hype), as of November 23, 2020.

### Metadata

`metadata.json` records each snapshot's source URL and retrieval date. The
original snapshots have date-only values. A live refresh writes a UTC ISO 8601
timestamp.

## Refreshing

From the repository root, run:

```bash
python compare_to_top_wishlists.py --refresh
```

A refresh downloads every requested page and checks that each ranking is
non-empty and duplicate-free before replacing its snapshot and updating
`metadata.json`. Failed or invalid downloads leave the affected snapshot
unchanged; the other snapshot may already have been refreshed. Live websites
can change their markup or rate-limit requests, so use refreshes with
moderation.
