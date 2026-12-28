"""Unit tests write to the database and only use TEST_DATABASE_URL; E2E tests target E2E_BASE_URL."""

import os

import pytest

if "TEST_DATABASE_URL" in os.environ:
    os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]  # before app.py reads it
elif "E2E_BASE_URL" not in os.environ:
    pytest.exit("Set TEST_DATABASE_URL (unit tests) or E2E_BASE_URL (E2E tests). See README.md.", returncode=1)
