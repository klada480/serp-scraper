import csv
import json

import requests
from django.http import Http404, HttpResponse
from django.shortcuts import render

from .services import extract_organic, fetch_results

ERROR_MESSAGE = "Nepodařilo se načíst výsledky. Zkuste to prosím znovu."


def index(request):
    query = request.GET.get("q", "").strip()
    results = []
    error = None

    if query:
        try:
            data = fetch_results(query)
            results = extract_organic(data)
        except requests.RequestException:
            error = ERROR_MESSAGE

    context = {"query": query, "results": results, "error": error}
    return render(request, "search/index.html", context)


def export(request, fmt):
    query = request.GET.get("q", "").strip()
    if not query or fmt not in ("json", "csv"):
        raise Http404

    try:
        data = fetch_results(query)
        results = extract_organic(data)
    except requests.RequestException:
        return HttpResponse(ERROR_MESSAGE, status=502)

    if fmt == "json":
        content = json.dumps({"query": query, "results": results}, ensure_ascii=False, indent=2)
        response = HttpResponse(content, content_type="application/json; charset=utf-8")
    else:
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response.write("\ufeff")
        writer = csv.DictWriter(response, fieldnames=["position", "title", "link", "snippet"])
        writer.writeheader()
        writer.writerows(results)

    response["Content-Disposition"] = f'attachment; filename="results.{fmt}"'
    return response