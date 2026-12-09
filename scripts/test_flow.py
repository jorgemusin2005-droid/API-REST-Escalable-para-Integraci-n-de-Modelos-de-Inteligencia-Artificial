import argparse
import secrets
from typing import Any

import requests


def request_or_raise(
    method: str,
    url: str,
    *,
    expected_status: set[int],
    **kwargs: Any,
) -> requests.Response:
    response = requests.request(method, url, timeout=30, **kwargs)
    if response.status_code not in expected_status:
        raise RuntimeError(
            f"{method} {url} failed with {response.status_code}: {response.text}"
        )
    return response


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate the full API flow.")
    parser.add_argument("--base-url", default="http://localhost:8000/api/v1")
    parser.add_argument("--email", default=f"demo-{secrets.token_hex(8)}@example.com")
    parser.add_argument("--password", default=secrets.token_urlsafe(24))
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")

    print("Registering user...")
    request_or_raise(
        "POST",
        f"{base_url}/users/",
        expected_status={201, 400},
        json={
            "email": args.email,
            "full_name": "Demo User",
            "password": args.password,
        },
    )

    print("Logging in...")
    login_response = request_or_raise(
        "POST",
        f"{base_url}/auth/login/access-token",
        expected_status={200},
        data={
            "username": args.email,
            "password": args.password,
        },
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    print("Creating project...")
    project_response = request_or_raise(
        "POST",
        f"{base_url}/projects/",
        expected_status={201},
        headers=headers,
        json={
            "name": "Automated Validation Project",
            "description": "Created by scripts/test_flow.py",
        },
    )
    project_id = project_response.json()["id"]

    print("Creating document...")
    document_response = request_or_raise(
        "POST",
        f"{base_url}/projects/{project_id}/documents",
        expected_status={201},
        headers=headers,
        json={
            "title": "Validation document",
            "content": "This API validates an AI analysis workflow end to end.",
            "language": "en",
            "source": "script",
            "metadata": {"runner": "scripts/test_flow.py"},
        },
    )
    document_id = document_response.json()["id"]

    print("Running analysis...")
    analysis_response = request_or_raise(
        "POST",
        f"{base_url}/documents/{document_id}/analysis",
        expected_status={201},
        headers=headers,
    )

    print("Querying analytics...")
    sentiment_response = request_or_raise(
        "GET",
        f"{base_url}/projects/{project_id}/analytics/sentiment-distribution",
        expected_status={200},
        headers=headers,
    )
    categories_response = request_or_raise(
        "GET",
        f"{base_url}/projects/{project_id}/analytics/categories",
        expected_status={200},
        headers=headers,
    )

    print("Flow completed successfully.")
    print(
        {
            "project_id": project_id,
            "document_id": document_id,
            "analysis_id": analysis_response.json()["id"],
            "sentiment_distribution": sentiment_response.json(),
            "categories": categories_response.json(),
        }
    )


if __name__ == "__main__":
    main()
