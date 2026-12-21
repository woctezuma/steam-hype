import argparse
from pathlib import Path

from download_utils import DEFAULT_TIMEOUT, download_text
from utils import get_steam_filename, record_snapshot, save_text_atomically


def get_steam_url(page_no=1):
    url = 'https://store.steampowered.com/search/?filter=popularwishlist&page={}'
    return url.format(page_no)


def download_steam(num_pages=10, timeout=DEFAULT_TIMEOUT, session=None):
    if num_pages < 1:
        raise ValueError('num_pages must be at least 1.')

    pages = [
        download_text(
            url=get_steam_url(1 + page_no),
            timeout=timeout,
            session=session,
        )
        for page_no in range(num_pages)
    ]
    return '\n'.join(pages)


def save_steam_to_disk(
    num_pages=10,
    refresh=False,
    timeout=DEFAULT_TIMEOUT,
    session=None,
    file_name=None,
    validator=None,
):
    path = (
        Path(file_name)
        if file_name is not None
        else Path(get_steam_filename())
    )

    if path.exists() and not refresh:
        return True

    text_aggregate = download_steam(
        num_pages=num_pages,
        timeout=timeout,
        session=session,
    )
    if not text_aggregate.strip():
        raise ValueError('Steam returned an empty document.')

    if validator is not None:
        validator(text_aggregate)

    save_text_atomically(path, text_aggregate)
    record_snapshot('steam', path, get_steam_url())
    return True


def main(refresh=False, timeout=DEFAULT_TIMEOUT, session=None):
    save_steam_to_disk(refresh=refresh, timeout=timeout, session=session)
    return True


def cli(argv=None):
    parser = argparse.ArgumentParser(
        description='Download the Steam popularity snapshot.'
    )
    parser.add_argument(
        '--refresh',
        action='store_true',
        help='replace the checked-in Steam snapshot with live data',
    )
    args = parser.parse_args(argv)
    return main(refresh=args.refresh)


if __name__ == '__main__':
    cli()
