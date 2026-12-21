import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def get_data_folder(version=1):
    folder_name = 'data/'

    if version > 1:
        folder_name = 'data_v2/'

    Path(folder_name).mkdir(parents=True, exist_ok=True)

    return folder_name


def get_steam_filename(version=2):
    return get_data_folder(version=version) + 'steam.txt'


def get_steamdb_filename(version=2):
    return get_data_folder(version=version) + 'steamdb.txt'


def get_output_file_name():
    file_name = get_data_folder() + 'upcoming_games.json'

    return file_name


def get_manual_wishlist_snapshot_file_name():
    file_name = get_data_folder() + 'top_wishlists.json'

    return file_name


def save_text_atomically(file_name, text):
    path = Path(file_name)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_name(f'.{path.name}.tmp')

    try:
        temporary_path.write_text(text, encoding='utf8')
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


def save_json_atomically(file_name, data):
    text = json.dumps(data, indent=2, sort_keys=True) + '\n'
    save_text_atomically(file_name, text)


def load_json(file_name=None, verbose=False):
    with open(file_name, encoding='utf8') as f:
        data = json.load(f)

    if verbose:
        print(f'Loading {len(data)} games.')

    return data


def record_snapshot(source, file_name, source_url):
    path = Path(file_name)
    metadata_path = path.parent / 'metadata.json'

    if metadata_path.exists():
        metadata = load_json(metadata_path)
    else:
        metadata = {}

    snapshots = metadata.setdefault('snapshots', {})
    snapshots[source] = {
        'file': path.name,
        'retrieved_at': datetime.now(timezone.utc).isoformat(),
        'source_url': source_url,
    }
    save_json_atomically(metadata_path, metadata)


def load_manual_wishlist_snapshot(file_name=None, verbose=True):
    if file_name is None:
        file_name = get_manual_wishlist_snapshot_file_name()

    manual_wishlist_snapshot = load_json(file_name=file_name, verbose=verbose)

    return manual_wishlist_snapshot


def load_results(file_name=None, verbose=True):
    if file_name is None:
        file_name = get_output_file_name()

    results = load_json(file_name=file_name, verbose=verbose)

    return results


def save_results(results, file_name=None, verbose=True):
    if file_name is None:
        file_name = get_output_file_name()

    save_text_atomically(file_name, json.dumps(results))

    if verbose:
        print(f'Saving {len(results)} games.')


def get_steamdb_url(app_id):
    url = 'https://steamdb.info/app/' + str(app_id) + '/'

    return url


def validate_app_ids(app_ids, source, expected_count=None):
    ranking = list(app_ids)

    if not ranking:
        raise ValueError(f'No app IDs found in the {source} document.')

    duplicates = sorted(
        app_id for app_id, count in Counter(ranking).items() if count > 1
    )
    if duplicates:
        raise ValueError(
            f'Duplicate app IDs in the {source} document: {duplicates}.'
        )

    if expected_count is not None and len(ranking) != expected_count:
        raise ValueError(
            f'Expected {expected_count} app IDs in the {source} document, '
            f'found {len(ranking)}.'
        )

    return ranking


def sort_by_followers(results=None):
    if results is None:
        results = load_results()

    sorted_app_ids = sorted(
        results.keys(),
        key=lambda x: results[x]['steam_followers'],
        reverse=True,
    )

    sorted_app_ids_as_integers = [int(app_id) for app_id in sorted_app_ids]

    return sorted_app_ids_as_integers


def print_formatted_results(results):
    sorted_app_ids = sort_by_followers(results)

    for rank, app_id in enumerate(sorted_app_ids):
        game = results[str(app_id)]
        print(
            '{:3}) {} (appID=[{}]({}) ; #followers = {})'.format(
                rank + 1,
                game['title'],
                game['id'],
                get_steamdb_url(app_id),
                game['steam_followers'],
            ),
        )


def main():
    results = load_results()

    print_formatted_results(results)

    return True


if __name__ == '__main__':
    main()
