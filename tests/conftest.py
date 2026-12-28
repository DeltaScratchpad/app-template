"""The tests write to the database, so they only use the one in TEST_DATABASE_URL, never the app's own."""

import os

import pytest

if "TEST_DATABASE_URL" not in os.environ:
    pytest.exit("Set TEST_DATABASE_URL first. See the README.", returncode=1)
os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]  # before app.py reads it
