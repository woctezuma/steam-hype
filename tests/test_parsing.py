import json
from pathlib import Path

import pytest

import download_steam
import download_steamdb
from parse_steam import (
    load_steam_ranking,
    parse_steam_document,
    validate_steam_document,
)
from parse_steamdb import (
    load_steamdb_ranking,
    parse_steamdb_document,
    validate_steamdb_document,
)
from utils import validate_app_ids

FIXTURES = Path(__file__).parent / 'fixtures'
REPOSITORY_ROOT = Path(__file__).parents[1]


def test_parse_steam_document():
    document = (FIXTURES / 'steam.html').read_text(encoding='utf8')

    assert parse_steam_document(document) == [1091500, 534380]
    assert validate_steam_document(document, expected_count=2) == [
        1091500,
        534380,
    ]


def test_parse_steam_rejects_invalid_app_id():
    with pytest.raises(ValueError, match='Invalid Steam app ID'):
        parse_steam_document('<div data-ds-appid="invalid"></div>')


def test_parse_steamdb_ignores_external_store_links():
    document = (FIXTURES / 'steamdb.html').read_text(encoding='utf8')

    assert parse_steamdb_document(document) == [1091500, 534380]
    assert validate_steamdb_document(document, expected_count=2) == [
        1091500,
        534380,
    ]


def test_validate_app_ids_rejects_empty_ranking():
    with pytest.raises(ValueError, match='No app IDs'):
        validate_app_ids([], source='test')


def test_validate_app_ids_rejects_duplicates():
    with pytest.raises(ValueError, match='Duplicate app IDs'):
        validate_app_ids([1, 2, 1], source='test')


def test_validate_app_ids_rejects_unexpected_count():
    with pytest.raises(ValueError, match='Expected 3 app IDs'):
        validate_app_ids([1, 2], source='test', expected_count=3)


def test_load_steam_ranking_uses_existing_snapshot_without_network(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / 'steam.txt'
    path.write_text((FIXTURES / 'steam.html').read_text(encoding='utf8'))
    download = MockFailsOnCall()
    monkeypatch.setattr(download_steam, 'download_steam', download)

    ranking = load_steam_ranking(file_name=path, expected_count=2)

    assert ranking == [1091500, 534380]
    assert download.calls == 0


def test_load_steamdb_ranking_uses_existing_snapshot_without_network(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / 'steamdb.txt'
    path.write_text((FIXTURES / 'steamdb.html').read_text(encoding='utf8'))
    download = MockFailsOnCall()
    monkeypatch.setattr(download_steamdb, 'download_steamdb', download)

    ranking = load_steamdb_ranking(file_name=path, expected_count=2)

    assert ranking == [1091500, 534380]
    assert download.calls == 0


def test_invalid_steam_refresh_preserves_previous_snapshot(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / 'steam.txt'
    path.write_text('original snapshot', encoding='utf8')
    monkeypatch.setattr(
        download_steam,
        'download_steam',
        lambda *args, **kwargs: '<html></html>',
    )

    with pytest.raises(ValueError, match='No app IDs'):
        load_steam_ranking(
            refresh=True,
            num_pages=1,
            file_name=path,
        )

    assert path.read_text(encoding='utf8') == 'original snapshot'
    assert not (tmp_path / 'metadata.json').exists()


def test_valid_steamdb_refresh_replaces_snapshot_and_writes_metadata(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / 'steamdb.txt'
    document = (FIXTURES / 'steamdb.html').read_text(encoding='utf8')
    path.write_text('original snapshot', encoding='utf8')
    monkeypatch.setattr(
        download_steamdb,
        'download_steamdb',
        lambda *args, **kwargs: document,
    )

    ranking = load_steamdb_ranking(
        refresh=True,
        expected_count=2,
        file_name=path,
    )

    assert ranking == [1091500, 534380]
    assert path.read_text(encoding='utf8') == document
    metadata = json.loads((tmp_path / 'metadata.json').read_text())
    snapshot = metadata['snapshots']['steamdb']
    assert snapshot['file'] == 'steamdb.txt'
    assert snapshot['source_url'] == download_steamdb.get_steamdb_url()
    assert snapshot['retrieved_at'].endswith('+00:00')


def test_checked_in_snapshots_remain_valid():
    steam_document = (REPOSITORY_ROOT / 'data_v2/steam.txt').read_text(
        encoding='utf8'
    )
    steamdb_document = (REPOSITORY_ROOT / 'data_v2/steamdb.txt').read_text(
        encoding='utf8'
    )

    assert len(validate_steam_document(steam_document, expected_count=250)) == 250
    assert (
        len(validate_steamdb_document(steamdb_document, expected_count=250))
        == 250
    )


class MockFailsOnCall:
    def __init__(self):
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        raise AssertionError('Network access was not expected.')
