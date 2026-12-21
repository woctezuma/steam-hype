# Steam Hype

[![Build status with Github Action][build-image-action]][build-action]
[![Code coverage][codecov-image]][codecov]
[![Code Quality][codacy-image]][codacy]

![Illustration][wiki-illustration]

This repository contains Python code to find upcoming Steam games with many
followers and compare their rankings with the most wishlisted games.

## Requirements

- Python 3.11 or newer.

## Installation

From the repository root:

```bash
python -m pip install .
```

For development, install the project and its test tools in editable mode:

```bash
python -m pip install -e '.[dev]'
```

The existing `requirements.txt` remains as a compatibility shim for the Colab
notebook and installs the same project metadata.

[![Open In Colab][colab-badge]][colab-notebook-steam-hype]

## Usage

The default command reads the checked-in Steam and SteamDB snapshots. It does
not contact either website:

```bash
python compare_to_top_wishlists.py
```

The same analysis is available from Python:

```python
import compare_to_top_wishlists

compare_to_top_wishlists.main(version=2)
```

### Refreshing snapshots

Live refreshes are opt-in:

```bash
python compare_to_top_wishlists.py --refresh
```

Or from Python:

```python
compare_to_top_wishlists.main(version=2, refresh=True)
```

A refresh downloads every requested page and validates that each ranking is
non-empty and duplicate-free before replacing its snapshot. Failed or invalid
downloads leave the affected snapshot unchanged; the other snapshot may
already have been refreshed. Successful refreshes update
`data_v2/metadata.json` with the source URLs and UTC retrieval timestamps.

Steam and SteamDB can change their markup or rate-limit requests. Use live
refreshes with moderation; the default snapshot-based command is deterministic
and does not use the network.

### Legacy version 1

Version 1 reproduces the historical SteamHype analysis using the files in
`data/`:

```python
compare_to_top_wishlists.main(version=1)
```

SteamHype.com and its API are unavailable as of November 2020. Version 1 is
retained for historical reproducibility, not for live data collection.

## Snapshots

The version 2 files in `data_v2/` were retrieved on November 23, 2020. See
`data_v2/README.md` for their sources and refresh behavior, and
`data_v2/metadata.json` for machine-readable provenance.

## Historical results

Results are shown [on the Wiki][wiki-results]. These metrics describe the
checked-in historical snapshots, not current Steam rankings.

The [rank-order correlation][wikipedia-correlation] between the top followed
games (depth=166) and the top wishlisted games is positive:

- [Spearman rho][scipy-rho] coefficient ~ 0.28
- [Kendall's tau][scipy-tau] coefficient ~ 0.19
- [Weighted Kendall's tau][scipy-wtau] coefficient ~ 0.60
- Average overlap ~ 61.7%
- [Rank-biased overlap][github-rbo] ~ 62.3%

As of November 2020, using SteamDB's hype (depth=250), as SteamHype.com is down:

- Spearman rho coefficient ~ 0.44
- Kendall's tau coefficient ~ 0.33
- Weighted Kendall's tau coefficient ~ 0.64
- Average overlap ~ 66.5%
- Rank-biased overlap ~ 68.0%

## Development

Run the hermetic test suite and critical lint checks with:

```bash
python -m pytest
python -m flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
```

The tests use local fixtures, mocked HTTP responses, and temporary directories;
they do not contact Steam, SteamDB, or SteamHype.

## References

- [A tweet by the game dev Lars Doucet][larsiusprime-tweet]
- [A blog post by the indie consultant Simon Carless][gamediscoverability]
- [An official ranking of the most wishlisted upcoming Steam games][steam-popularwishlist]
- SteamDB:
  - upcoming games [clustered by release date][steamdb-upcoming],
  - upcoming games [sorted by descending number of followers][steamdb-hype], after [this tweet][thexpaw-tweet] in November 2020.
- [Steam Hype API][steamhype-api], which is not my work, and which the legacy script relies on. **Edit**: As of November 2020, the API is unavailable.
- [Webber, William, et al. *A similarity measure for indefinite rankings*. ACM Trans. on Information Systems 2010.][rbo-paper]

<!-- Definitions -->

[build]: <https://travis-ci.org/woctezuma/steam-hype>
[build-image]: <https://travis-ci.org/woctezuma/steam-hype.svg?branch=master>

[build-action]: <https://github.com/woctezuma/steam-hype/actions>
[build-image-action]: <https://github.com/woctezuma/steam-hype/workflows/Python application/badge.svg?branch=master>

[pyup]: <https://pyup.io/repos/github/woctezuma/steam-hype/>
[dependency-image]: <https://pyup.io/repos/github/woctezuma/steam-hype/shield.svg>
[python3-image]: <https://pyup.io/repos/github/woctezuma/steam-hype/python-3-shield.svg>

[codecov]: <https://codecov.io/gh/woctezuma/steam-hype>
[codecov-image]: <https://codecov.io/gh/woctezuma/steam-hype/branch/master/graph/badge.svg>

[codacy]: <https://www.codacy.com/app/woctezuma/steam-hype>
[codacy-image]: <https://api.codacy.com/project/badge/Grade/dee72123ee614a8c9f38590830803a44>

[wiki-illustration]: <https://raw.githubusercontent.com/wiki/woctezuma/steam-hype/img/ranking_2019_08_15.png>
[wiki-results]: <https://github.com/woctezuma/steam-hype/wiki/Results>

[wikipedia-correlation]: <https://en.wikipedia.org/wiki/Rank_correlation>
[scipy-rho]: <http://scipy.github.io/devdocs/generated/scipy.stats.spearmanr.html#scipy.stats.spearmanr>
[scipy-tau]: <http://scipy.github.io/devdocs/generated/scipy.stats.kendalltau.html#scipy.stats.kendalltau>
[scipy-wtau]: <http://scipy.github.io/devdocs/generated/scipy.stats.weightedtau.html#scipy.stats.weightedtau>
[github-rbo]: <https://github.com/dlukes/rbo>
[rbo-paper]: <http://w.codalism.com/research/papers/wmz10_tois.pdf>

[larsiusprime-tweet]: <https://twitter.com/larsiusprime/status/1159475890004385793>
[gamediscoverability]: <https://gamediscoverability.substack.com/p/steams-follower-counts-hidden-in>
[steam-popularwishlist]: <https://store.steampowered.com/search/?filter=popularwishlist>
[steamdb-upcoming]: <https://steamdb.info/upcoming/>
[steamhype-api]: <https://steamhype.com/calendar>

[thexpaw-tweet]: <https://twitter.com/thexpaw/status/1330805825355591681>
[steamdb-hype]: <https://steamdb.info/upcoming/?hype>

[colab-notebook-steam-hype]: <https://colab.research.google.com/github/woctezuma/steam-hype/blob/master/steam_hype.ipynb>
[colab-badge]: <https://colab.research.google.com/assets/colab-badge.svg>
