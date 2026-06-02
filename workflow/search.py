"""Entry point invoked by Alfred to run a GIPHY search and emit grid JSON."""

from __future__ import annotations

import os
import sys
from concurrent.futures import ThreadPoolExecutor

from workflow import alfred, cache
from workflow.giphy import (
    DEFAULT_LIMIT,
    DEFAULT_RATING,
    ApiError,
    MissingConfigError,
    QuotaError,
    SearchConfig,
    search_gifs,
    validate_config,
)


def run(query, env):
    config = SearchConfig(
        api_key=(env.get("giphy_api_key") or "").strip(),
        rating=(env.get("rating") or DEFAULT_RATING).strip() or DEFAULT_RATING,
        limit=DEFAULT_LIMIT,
    )

    try:
        validate_config(config)
    except MissingConfigError:
        return [alfred.missing_config_item()]

    query = (query or "").strip()
    if not query:
        return [alfred.hint_item()]

    try:
        results = search_gifs(query, config)
    except QuotaError as exc:
        return [alfred.quota_error_item(str(exc))]
    except ApiError as exc:
        return [alfred.api_error_item(str(exc))]

    if not results:
        return [alfred.empty_results_item(query)]

    cache_dir = cache.workflow_cache_dir()
    icon_paths = _fetch_thumbnails(results, cache_dir)
    return [
        alfred.result_item(result, icon_path=icon_path)
        for result, icon_path in zip(results, icon_paths)
    ]


def main(argv=None, env=None, stdout=None):
    argv = sys.argv if argv is None else argv
    env = dict(os.environ if env is None else env)
    stdout = sys.stdout if stdout is None else stdout

    query = argv[1] if len(argv) > 1 else ""
    items = run(query, env)
    stdout.write(alfred.render(items))


def _fetch_thumbnails(results, cache_dir):
    max_workers = min(8, len(results))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(
            pool.map(
                lambda r: cache.fetch_thumbnail(r.still_url, cache_dir=cache_dir),
                results,
            )
        )


if __name__ == "__main__":
    main()
