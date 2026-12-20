import csv
import io
import json
from unittest.mock import patch

from search.services import extract_organic

SAMPLE = {
    "ads": [{"title": "Reklama", "link": "https://ad.cz"}],
    "organic": [
        {"position": 1, "title": "Kavárna Mlýn", "link": "https://mlyn.cz",
         "snippet": "Káva a dorty", "displayedLink": "mlyn.cz"},
        {"position": 2, "title": "Café Ostrava", "link": "https://cafe.cz"},
    ],
}


def test_extract_organic_returns_only_organic():
    results = extract_organic(SAMPLE)
    assert len(results) == 2
    assert results[0] == {
        "position": 1,
        "title": "Kavárna Mlýn",
        "link": "https://mlyn.cz",
        "snippet": "Káva a dorty",
    }


def test_extract_organic_missing_snippet():
    results = extract_organic(SAMPLE)
    assert results[1]["snippet"] == ""


def test_extract_organic_no_results():
    assert extract_organic({}) == []


def test_index_without_query(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.context["results"] == []


@patch("search.views.fetch_results", return_value=SAMPLE)
def test_export_json(mock_fetch, client):
    response = client.get("/export/json/?q=kavárna")
    data = json.loads(response.content)
    assert data["query"] == "kavárna"
    assert len(data["results"]) == 2
    assert data["results"][0]["title"] == "Kavárna Mlýn"


@patch("search.views.fetch_results", return_value=SAMPLE)
def test_export_csv(mock_fetch, client):
    response = client.get("/export/csv/?q=kavárna")
    text = response.content.decode("utf-8-sig")
    rows = list(csv.DictReader(io.StringIO(text)))
    assert len(rows) == 2
    assert rows[0]["link"] == "https://mlyn.cz"


def test_export_unknown_format(client):
    response = client.get("/export/xml/?q=kavárna")
    assert response.status_code == 404