import argparse

from scipy import stats

from convert_ranking import (
    convert_ranking_to_vector_of_ranks,
    convert_ranking_to_vector_of_scores,
    list_app_ids,
)
from download_utils import DEFAULT_TIMEOUT
from parse_steam import load_steam_ranking
from parse_steamdb import load_steamdb_ranking
from rbo import average_overlap, rbo
from utils import load_manual_wishlist_snapshot, sort_by_followers


def trim_rankings(ranking_A, ranking_B, depth=None, verbose=True):
    if depth is None:
        depth = min(len(ranking_A), len(ranking_B))

    ranking_A = ranking_A[:depth]
    ranking_B = ranking_B[:depth]

    if verbose:
        print(f'\nTrimming rankings to depth = {depth}.')

    return ranking_A, ranking_B


def compute_rho(ranking_A, ranking_B):
    app_ids = list_app_ids(ranking_A, ranking_B, verbose=True)
    x = convert_ranking_to_vector_of_ranks(ranking_A, app_ids=app_ids)
    y = convert_ranking_to_vector_of_ranks(ranking_B, app_ids=app_ids)

    rho, p_value = stats.spearmanr(x, y)

    print(f'Spearman rank-order correlation coefficient: {rho:.4f}')
    print(f'p-value to test for non-correlation: {p_value:.4f}')

    return rho, p_value


def compute_tau(ranking_A, ranking_B):
    app_ids = list_app_ids(ranking_A, ranking_B)
    x = convert_ranking_to_vector_of_ranks(ranking_A, app_ids=app_ids)
    y = convert_ranking_to_vector_of_ranks(ranking_B, app_ids=app_ids)

    tau, p_value = stats.kendalltau(x, y)

    print(f'Kendall rank-order correlation coefficient: {tau:.4f}')
    print(f'p-value to test for non-correlation: {p_value:.4f}')

    return tau, p_value


def compute_weighted_tau(ranking_A, ranking_B):
    app_ids = list_app_ids(ranking_A, ranking_B)
    x = convert_ranking_to_vector_of_scores(ranking_A, app_ids=app_ids)
    y = convert_ranking_to_vector_of_scores(ranking_B, app_ids=app_ids)

    weighted_tau, p_value = stats.weightedtau(x, y)

    print(
        'Weighted Kendall rank-order correlation coefficient: {:.4f}'.format(
            weighted_tau,
        ),
    )
    print(f'p-value to test for non-correlation: {p_value:.4f}')

    return weighted_tau, p_value


def compute_rank_biased_overlap(ranking_A, ranking_B, rbo_parameter=0.99):
    rbo_output = rbo(ranking_A, ranking_B, p=rbo_parameter)

    rbo_estimate = rbo_output.ext
    reference_overlap = average_overlap(ranking_A, ranking_B)

    print(f'Rank-biased overlap estimate: {rbo_estimate:.4f}')
    print(f'Average overlap = {reference_overlap:.4f}')

    return rbo_estimate, reference_overlap


def compute_several_rank_correlations(ranking_A, ranking_B, rbo_parameter=0.99):
    compute_rho(ranking_A, ranking_B)
    compute_tau(ranking_A, ranking_B)
    compute_weighted_tau(ranking_A, ranking_B)
    compute_rank_biased_overlap(
        ranking_A,
        ranking_B,
        rbo_parameter=rbo_parameter,
    )

    return True


def load_data_v1():
    top_follows = sort_by_followers()
    top_wishlists = load_manual_wishlist_snapshot()

    return top_follows, top_wishlists


def load_data_v2(
    refresh=False,
    timeout=DEFAULT_TIMEOUT,
    session=None,
):
    top_follows = load_steamdb_ranking(
        refresh=refresh,
        timeout=timeout,
        session=session,
    )
    top_wishlists = load_steam_ranking(
        refresh=refresh,
        timeout=timeout,
        session=session,
    )

    return top_follows, top_wishlists


def run_statistical_analysis(top_follows, top_wishlists, verbose=False):
    if verbose:
        print(f'Top follows: {top_follows}')
        print(f'Top wishlists: {top_wishlists}')

    top_follows, top_wishlists = trim_rankings(
        top_follows,
        top_wishlists,
        depth=None,
        verbose=verbose,
    )

    compute_several_rank_correlations(
        top_follows,
        top_wishlists,
        rbo_parameter=0.99,
    )
    return True


def main(
    version=1,
    verbose=True,
    refresh=False,
    timeout=DEFAULT_TIMEOUT,
    session=None,
):
    if version <= 1 and refresh:
        raise ValueError('refresh is only available for version 2 data.')

    if version > 1:
        top_follows, top_wishlists = load_data_v2(
            refresh=refresh,
            timeout=timeout,
            session=session,
        )
    else:
        top_follows, top_wishlists = load_data_v1()

    run_statistical_analysis(top_follows, top_wishlists, verbose=verbose)

    return True


def cli(argv=None):
    parser = argparse.ArgumentParser(
        description='Compare Steam followers and wishlist rankings.'
    )
    parser.add_argument(
        '--data-version',
        type=int,
        choices=(1, 2),
        default=2,
        help='use Steam/SteamDB snapshots (2) or legacy data (1)',
    )
    parser.add_argument(
        '--refresh',
        action='store_true',
        help='replace version 2 snapshots with validated live data',
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='hide rankings and trimming details',
    )
    args = parser.parse_args(argv)

    if args.data_version == 1 and args.refresh:
        parser.error('--refresh is only available with --data-version 2.')

    return main(
        version=args.data_version,
        verbose=not args.quiet,
        refresh=args.refresh,
    )


if __name__ == '__main__':
    cli()
