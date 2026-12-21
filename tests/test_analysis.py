from unittest.mock import Mock

import pytest

import compare_to_top_wishlists as compare
import convert_ranking


def test_list_app_ids_returns_sorted_union():
    assert convert_ranking.list_app_ids('acbd', 'aefg') == [
        'a',
        'b',
        'c',
        'd',
        'e',
        'f',
        'g',
    ]


def test_convert_ranking_to_exact_ranks_and_scores():
    ranking = ['a', 'c', 'b', 'd']
    references = ['a', 'b', 'c', 'd', 'e']

    ranks = convert_ranking.convert_ranking_to_vector_of_ranks(
        ranking,
        references,
    )
    scores = convert_ranking.convert_ranking_to_vector_of_scores(
        ranking,
        references,
    )

    assert ranks.tolist() == [1, 3, 2, 4, 5]
    assert scores.tolist() == [4, 2, 3, 1, 0]


def test_convert_ranking_example_and_main(capsys):
    assert convert_ranking.run_example()
    assert convert_ranking.main()
    assert "'a': 1" in capsys.readouterr().out


def test_trim_rankings():
    ranking_a, ranking_b = compare.trim_rankings(
        [1, 2, 3],
        [4, 5],
        verbose=False,
    )

    assert ranking_a == [1, 2]
    assert ranking_b == [4, 5]


def test_correlations_for_identical_rankings():
    ranking = [1, 2, 3]

    rho, _ = compare.compute_rho(ranking, ranking)
    tau, _ = compare.compute_tau(ranking, ranking)
    weighted_tau, _ = compare.compute_weighted_tau(ranking, ranking)
    rbo_estimate, reference_overlap = compare.compute_rank_biased_overlap(
        ranking,
        ranking,
    )

    assert rho == pytest.approx(1)
    assert tau == pytest.approx(1)
    assert weighted_tau == pytest.approx(1)
    assert rbo_estimate == pytest.approx(1)
    assert reference_overlap == pytest.approx(1)


def test_run_statistical_analysis():
    assert compare.run_statistical_analysis([1, 2, 3], [1, 2, 3])


def test_load_data_v1(monkeypatch):
    monkeypatch.setattr(compare, 'sort_by_followers', Mock(return_value=[1]))
    monkeypatch.setattr(
        compare,
        'load_manual_wishlist_snapshot',
        Mock(return_value=[2]),
    )

    assert compare.load_data_v1() == ([1], [2])


def test_load_data_v2_forwards_refresh_options(monkeypatch):
    session = Mock()
    load_steamdb = Mock(return_value=[1])
    load_steam = Mock(return_value=[2])
    monkeypatch.setattr(compare, 'load_steamdb_ranking', load_steamdb)
    monkeypatch.setattr(compare, 'load_steam_ranking', load_steam)

    assert compare.load_data_v2(
        refresh=True,
        timeout=9,
        session=session,
    ) == ([1], [2])

    load_steamdb.assert_called_once_with(
        refresh=True,
        timeout=9,
        session=session,
    )
    load_steam.assert_called_once_with(
        refresh=True,
        timeout=9,
        session=session,
    )


def test_main_uses_legacy_data(monkeypatch):
    monkeypatch.setattr(compare, 'load_data_v1', Mock(return_value=([1], [1])))
    run_analysis = Mock()
    monkeypatch.setattr(compare, 'run_statistical_analysis', run_analysis)

    assert compare.main(version=1, verbose=False)

    run_analysis.assert_called_once_with([1], [1], verbose=False)


def test_cli_forwards_refresh_options(monkeypatch):
    main = Mock(return_value=True)
    monkeypatch.setattr(compare, 'main', main)

    assert compare.cli(['--data-version', '2', '--refresh', '--quiet'])

    main.assert_called_once_with(
        version=2,
        verbose=False,
        refresh=True,
    )


def test_main_rejects_legacy_refresh():
    with pytest.raises(ValueError, match='only available for version 2'):
        compare.main(version=1, refresh=True)


def test_cli_rejects_legacy_refresh():
    with pytest.raises(SystemExit):
        compare.cli(['--data-version', '1', '--refresh'])
