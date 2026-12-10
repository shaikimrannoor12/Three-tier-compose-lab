import sys
from pathlib import Path
from unittest.mock import patch

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "api"))

from app import app


def test_health_endpoint():
    client = app.test_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}


def test_db_check_endpoint_success():
    with (
        patch.dict("os.environ", {"POSTGRES_PASSWORD": "test-password"}),
        patch("app.psycopg.connect") as mock_connect,
    ):
        mock_conn = mock_connect.return_value.__enter__.return_value
        mock_cur = mock_conn.cursor.return_value.__enter__.return_value

        mock_cur.fetchone.return_value = ("appdb", "appuser")

        client = app.test_client()
        response = client.get("/api/db-check")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "connected",
        "database": "appdb",
        "user": "appuser",
    }


def test_db_check_endpoint_failure():
    with (
        patch.dict("os.environ", {"POSTGRES_PASSWORD": "test-password"}),
        patch("app.psycopg.connect") as mock_connect,
    ):
        mock_connect.side_effect = psycopg.OperationalError(
            "Database connection failed"
        )

        client = app.test_client()
        response = client.get("/api/db-check")

    assert response.status_code == 503
    assert response.get_json() == {"status": "unavailable"}
