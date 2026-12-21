import argparse
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from download_steamdb import save_steamdb_to_disk
from download_utils import DEFAULT_TIMEOUT
from utils import get_steamdb_filename, validate_app_ids


class SteamDBAppIDParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.app_ids = []

    def handle_starttag(self, tag, attrs):
        if tag != 'a':
            return

        href = dict(attrs).get('href') or ''
        parsed_url = urlsplit(href)
        if parsed_url.netloc not in ('', 'steamdb.info', 'www.steamdb.info'):
            return

        match = re.match(r'^/app/(\d+)(?:/|$)', parsed_url.path)
        if match is not None:
            self.app_ids.append(int(match.group(1)))


def parse_steamdb_document(document):
    parser = SteamDBAppIDParser()
    parser.feed(document)
    parser.close()
    return parser.app_ids


def validate_steamdb_document(document, expected_count=None):
    return validate_app_ids(
        parse_steamdb_document(document),
        source='SteamDB',
        expected_count=expected_count,
    )


def load_steamdb_ranking(
    refresh=False,
    expected_count=None,
    timeout=DEFAULT_TIMEOUT,
    session=None,
    file_name=None,
):
    path = (
        Path(file_name)
        if file_name is not None
        else Path(get_steamdb_filename())
    )

    def validator(document):
        validate_steamdb_document(document, expected_count=expected_count)

    save_steamdb_to_disk(
        refresh=refresh,
        timeout=timeout,
        session=session,
        file_name=path,
        validator=validator,
    )
    document = path.read_text(encoding='utf8')
    steamdb_ranking = validate_steamdb_document(
        document,
        expected_count=expected_count,
    )
    print(f'[SteamDB] #apps = {len(steamdb_ranking)}')
    return steamdb_ranking


def main(refresh=False):
    load_steamdb_ranking(refresh=refresh)
    return True


def cli(argv=None):
    parser = argparse.ArgumentParser(
        description='Load the SteamDB followers snapshot.'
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
