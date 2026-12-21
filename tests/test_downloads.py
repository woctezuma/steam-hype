import json
from unittest.mock import Mock

import pytest
import requests

import download_hype
import download_steam
import download_steamdb
from download_utils import create_session, get_response


def make_response(text='', json_data=None):
    response = Mock()
    response.text = text
    response.json.return_value = json_data
    response.raise_for_status.return_value = None
    return response


def test_create_session_configures_bounded_get_retries():
    session = create_session(retries=5)

    try:
        retry = session.get_adapter('https://example.com').max_retries
        assert retry.total == 5
        assert retry.allowed_methods == frozenset({'GET'})
        assert 429 in retry.status_forcelist
    finally:
        session.close()


def test_get_response_uses_timeout_and_checks_status():
    session = Mock()
    response = make_response(text='ok')
    session.get.return_value = response

    result = get_response(
        'https://example.com',
        params={'page': 1},
        headers={'user-agent': 'test'},
        timeout=7,
        session=session,
    )

    assert result is response
    session.get.assert_called_once_with(
        'https://example.com',
        params={'page': 1},
        headers={'user-agent': 'test'},
        timeout=7,
    )
    response.raise_for_status.assert_called_once_with()


def test_get_response_propagates_http_errors():
    session = Mock()
    response = make_response()
    response.raise_for_status.side_effect = requests.HTTPError('failed')
    session.get.return_value = response

    with pytest.raises(requests.HTTPError, match='failed'):
        get_response('https://example.com', session=session)


def test_download_steam_rejects_invalid_page_count():
    with pytest.raises(ValueError, match='num_pages'):
        download_steam.download_steam(num_pages=0)


def test_download_steam_does_not_return_partial_results():
    first = make_response(text='first')
    second = make_response(text='second')
    second.raise_for_status.side_effect = requests.HTTPError('failed')
    session = Mock()
    session.get.side_effect = [first, second]

    with pytest.raises(requests.HTTPError, match='failed'):
        download_steam.download_steam(num_pages=2, session=session)

    assert session.get.call_count == 2


def test_download_steamdb_uses_headers_and_timeout():
    session = Mock()
    session.get.return_value = make_response(text='steamdb')

    result = download_steamdb.download_steamdb(timeout=9, session=session)

    assert result == 'steamdb'
    session.get.assert_called_once_with(
        download_steamdb.get_steamdb_url(),
        params=None,
        headers=download_steamdb.get_headers(),
        timeout=9,
    )


def test_save_steam_uses_existing_snapshot_without_network(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / 'steam.txt'
    path.write_text('cached', encoding='utf8')
    download = Mock()
    monkeypatch.setattr(download_steam, 'download_steam', download)

    assert download_steam.save_steam_to_disk(file_name=path)

    download.assert_not_called()
    assert path.read_text(encoding='utf8') == 'cached'


def test_save_steam_refresh_writes_snapshot_and_metadata(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / 'steam.txt'
    path.write_text('old', encoding='utf8')
    monkeypatch.setattr(
        download_steam,
        'download_steam',
        Mock(return_value='<html>new</html>'),
    )
    validator = Mock()

    assert download_steam.save_steam_to_disk(
        refresh=True,
        file_name=path,
        validator=validator,
    )

    validator.assert_called_once_with('<html>new</html>')
    assert path.read_text(encoding='utf8') == '<html>new</html>'
    assert not (tmp_path / '.steam.txt.tmp').exists()
    metadata = json.loads((tmp_path / 'metadata.json').read_text())
    assert metadata['snapshots']['steam']['file'] == 'steam.txt'


def test_invalid_steam_refresh_preserves_snapshot_and_metadata(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / 'steam.txt'
    path.write_text('old', encoding='utf8')
    metadata_path = tmp_path / 'metadata.json'
    original_metadata = {'snapshots': {'steam': {'retrieved_at': 'old'}}}
    metadata_path.write_text(json.dumps(original_metadata), encoding='utf8')
    monkeypatch.setattr(
        download_steam,
        'download_steam',
        Mock(return_value='new'),
    )
    validator = Mock(side_effect=ValueError('invalid document'))

    with pytest.raises(ValueError, match='invalid document'):
        download_steam.save_steam_to_disk(
            refresh=True,
            file_name=path,
            validator=validator,
        )

    assert path.read_text(encoding='utf8') == 'old'
    assert json.loads(metadata_path.read_text()) == original_metadata


def test_save_steamdb_rejects_empty_download(tmp_path, monkeypatch):
    path = tmp_path / 'steamdb.txt'
    monkeypatch.setattr(
        download_steamdb,
        'download_steamdb',
        Mock(return_value=''),
    )

    with pytest.raises(ValueError, match='empty document'):
        download_steamdb.save_steamdb_to_disk(file_name=path)

    assert not path.exists()


def test_request_data_rejects_unexpected_json(monkeypatch):
    response = make_response(json_data={'unexpected': True})
    monkeypatch.setattr(download_hype, 'get_response', Mock(return_value=response))

    with pytest.raises(ValueError, match='unexpected JSON'):
        download_hype.request_data(params={})


def test_batch_request_data_stops_on_empty_page_without_mutating_params(
    monkeypatch,
):
    request = Mock(side_effect=[[{'id': 1, 'title': 'One'}], []])
    monkeypatch.setattr(download_hype, 'request_data', request)
    params = {'current': 0}

    results = download_hype.batch_request_data(
        params,
        save_results_to_disk=False,
    )

    assert results == {1: {'id': 1, 'title': 'One'}}
    assert params == {'current': 0}
    assert request.call_count == 2


def test_batch_request_data_enforces_page_limit(monkeypatch):
    monkeypatch.setattr(
        download_hype,
        'request_data',
        Mock(return_value=[{'id': 1}]),
    )

    with pytest.raises(RuntimeError, match='within 2 pages'):
        download_hype.batch_request_data(
            {'current': 0},
            save_results_to_disk=False,
            max_pages=2,
        )
