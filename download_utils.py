from requests import Session
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

DEFAULT_TIMEOUT = 30
DEFAULT_RETRIES = 3


def create_session(retries=DEFAULT_RETRIES):
    retry = Retry(
        total=retries,
        connect=retries,
        read=retries,
        status=retries,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
    )
    session = Session()
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def get_response(
    url,
    *,
    params=None,
    headers=None,
    timeout=DEFAULT_TIMEOUT,
    session=None,
):
    if session is None:
        with create_session() as client:
            response = client.get(
                url,
                params=params,
                headers=headers,
                timeout=timeout,
            )
    else:
        response = session.get(
            url,
            params=params,
            headers=headers,
            timeout=timeout,
        )

    response.raise_for_status()
    return response


def download_text(
    url,
    *,
    headers=None,
    timeout=DEFAULT_TIMEOUT,
    session=None,
):
    response = get_response(
        url,
        headers=headers,
        timeout=timeout,
        session=session,
    )
    return response.text
