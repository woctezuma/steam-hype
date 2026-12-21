import json

import utils


def test_data_folder_and_filenames(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    assert utils.get_data_folder() == 'data/'
    assert utils.get_data_folder(version=2) == 'data_v2/'
    assert utils.get_steam_filename().endswith('data_v2/steam.txt')
    assert utils.get_steamdb_filename().endswith('data_v2/steamdb.txt')
    assert utils.get_output_file_name().endswith('data/upcoming_games.json')
    assert utils.get_manual_wishlist_snapshot_file_name().endswith(
        'data/top_wishlists.json'
    )


def test_save_and_load_results_round_trip(tmp_path):
    path = tmp_path / 'results.json'
    results = {'1': {'id': 1, 'steam_followers': 10}}

    utils.save_results(results, file_name=path, verbose=False)

    assert utils.load_results(file_name=path, verbose=False) == results
    assert not (tmp_path / '.results.json.tmp').exists()


def test_load_manual_wishlist_snapshot(tmp_path):
    path = tmp_path / 'wishlists.json'
    path.write_text(json.dumps([1, 2, 3]), encoding='utf8')

    assert utils.load_manual_wishlist_snapshot(path, verbose=False) == [1, 2, 3]


def test_record_snapshot_preserves_other_sources(tmp_path):
    steam_path = tmp_path / 'steam.txt'
    steamdb_path = tmp_path / 'steamdb.txt'

    utils.record_snapshot('steam', steam_path, 'https://example.com/steam')
    utils.record_snapshot('steamdb', steamdb_path, 'https://example.com/steamdb')

    metadata = json.loads((tmp_path / 'metadata.json').read_text())
    assert set(metadata['snapshots']) == {'steam', 'steamdb'}
    assert metadata['snapshots']['steam']['source_url'].endswith('/steam')
    assert metadata['snapshots']['steamdb']['file'] == 'steamdb.txt'


def test_sort_by_followers_and_print_formatted_results(capsys):
    results = {
        '1': {'id': 1, 'title': 'One', 'steam_followers': 10},
        '2': {'id': 2, 'title': 'Two', 'steam_followers': 20},
    }

    assert utils.sort_by_followers(results) == [2, 1]

    utils.print_formatted_results(results)

    output = capsys.readouterr().out
    assert output.index('Two') < output.index('One')
    assert utils.get_steamdb_url(2) in output


def test_get_steamdb_url():
    assert utils.get_steamdb_url('440') == 'https://steamdb.info/app/440/'
