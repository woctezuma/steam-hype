import time

from download_utils import DEFAULT_TIMEOUT, get_response
from utils import save_results


def get_steam_hype_url():
    url = 'https://steamhype-api.herokuapp.com/calendar'

    return url


def get_time_stamp():
    time_stamp = int(time.time() * 1000)

    return time_stamp


def get_steam_hype_params(num_followers=0):
    params = {}

    params['start'] = get_time_stamp()
    params['current'] = 0
    params['followers'] = num_followers
    params['includedlc'] = 'false'
    params['price'] = 100
    params['discount'] = 0
    params['reviews'] = 0
    params['score'] = 0

    return params


def request_data(
    params=None,
    timeout=DEFAULT_TIMEOUT,
    session=None,
):
    if params is None:
        params = get_steam_hype_params()

    response = get_response(
        url=get_steam_hype_url(),
        params=params,
        timeout=timeout,
        session=session,
    )
    result = response.json()

    if not isinstance(result, list):
        raise ValueError('SteamHype returned an unexpected JSON response.')

    return result


def batch_request_data(
    params,
    save_results_to_disk=True,
    verbose=False,
    timeout=DEFAULT_TIMEOUT,
    session=None,
    max_pages=1000,
):
    results = {}
    params = params.copy()

    for _ in range(max_pages):
        print(f"Request n°{params['current'] + 1}")

        result = request_data(params, timeout=timeout, session=session)

        if len(result) == 0:
            break

        for game in result:
            app_id = game['id']
            results[app_id] = game

        params['current'] += 1
    else:
        raise RuntimeError(
            f'SteamHype did not finish within {max_pages} pages.'
        )

    if verbose:
        print(results)

    if save_results_to_disk:
        save_results(results=results)

    return results


def main(
    num_followers=5000,
    save_results_to_disk=True,
    timeout=DEFAULT_TIMEOUT,
    session=None,
):
    params = get_steam_hype_params(num_followers=num_followers)

    batch_request_data(
        params,
        save_results_to_disk=save_results_to_disk,
        timeout=timeout,
        session=session,
    )

    return True


if __name__ == '__main__':
    main()
