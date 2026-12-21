import argparse
from html.parser import HTMLParser
from pathlib import Path

from download_steam import save_steam_to_disk
from download_utils import DEFAULT_TIMEOUT
from utils import get_steam_filename, validate_app_ids


class SteamAppIDParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.app_ids = []

    def handle_starttag(self, tag, attrs):
        app_id = dict(attrs).get('data-ds-appid')
        if app_id is None:
            return

        try:
            self.app_ids.append(int(app_id))
        except (TypeError, ValueError) as error:
            raise ValueError(f'Invalid Steam app ID: {app_id!r}.') from error


def parse_steam_document(document):
    parser = SteamAppIDParser()
    parser.feed(document)
    parser.close()
    return parser.app_ids


def validate_steam_document(document, expected_count=None):
    return validate_app_ids(
        parse_steam_document(document),
        source='Steam',
        expected_count=expected_count,
    )


def load_steam_ranking(
    refresh=False,
    expected_count=None,
    num_pages=10,
    timeout=DEFAULT_TIMEOUT,
    session=None,
    file_name=None,
):
    path = (
        Path(file_name)
        if file_name is not None
        else Path(get_steam_filename())
    )

    def validator(document):
        validate_steam_document(document, expected_count=expected_count)

    save_steam_to_disk(
        num_pages=num_pages,
        refresh=refresh,
        timeout=timeout,
        session=session,
        file_name=path,
        validator=validator,
    )
    document = path.read_text(encoding='utf8')
    steam_ranking = validate_steam_document(
        document,
        expected_count=expected_count,
    )
    print(f'[Steam] #apps = {len(steam_ranking)}')
    return steam_ranking


def main(refresh=False):
    load_steam_ranking(refresh=refresh)
    return True


def cli(argv=None):
    parser = argparse.ArgumentParser(
        description='Load the Steam popularity snapshot.'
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
