"""Tests run against the 8 m default root (``data/nz``), whatever ``config/national.toml`` points the live
build at (``data/nz1m`` since the 1 m switch): a test that needs a 1 m root makes one (``national.using_root``)."""

import pytest

from river_finder import national


@pytest.fixture(autouse=True)
def _default_national_root(monkeypatch):
    monkeypatch.setenv(national.NZ_ENV, str(national.REPO_ROOT / national.DEFAULT_ROOT))
