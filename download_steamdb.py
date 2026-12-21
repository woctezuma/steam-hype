import argparse
from pathlib import Path

from download_utils import DEFAULT_TIMEOUT, download_text
from utils import get_steamdb_filename, record_snapshot, save_text_atomically


def get_steamdb_url():
    return 'https://steamdb.info/upcoming/?hype'


def get_headers():
    return {
        'user-agent': (
            'steam-hype/2.0 (+https://github.com/woctezuma/steam-hype)'
        ),
    }


def download_steamdb(timeout=DEFAULT_TIMEOUT, session=None):
    return download_text(
        url=get_steamdb_url(),
        headers=get_headers(),
        timeout=timeout,
        session=session,
    )


def save_steamdb_to_disk(
    refresh=False,
    timeout=DEFAULT_TIMEOUT,
    session=None,
    file_name=None,
    validator=None,
):
    path = (
        Path(file_name)
        if file_name is not None
        else Path(get_steamdb_filename())
    )

    if path.exists() and not refresh:
        return True

    text_aggregate = download_steamdb(timeout=timeout, session=session)
    if not text_aggregate.strip():
        raise ValueError('SteamDB returned an empty document.')

    if validator is not None:
        validator(text_aggregate)

    save_text_atomically(path, text_aggregate)
    record_snapshot('steamdb', path, get_steamdb_url())
    return True


def main(refresh=False, timeout=DEFAULT_TIMEOUT, session=None):
    save_steamdb_to_disk(refresh=refresh, timeout=timeout, session=session)
    return True


def cli(argv=None):
    parser = argparse.ArgumentParser(
        description='Download the SteamDB followers snapshot.'
    )
    parser.add_argument(
        '--refresh',
        action='store_true',
        help='replace the checked-in SteamDB snapshot with live data',
    )
    args = parser.parse_args(argv)
    return main(refresh=args.refresh)


if __name__ == '__main__':
    cli()
