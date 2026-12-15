"""Minimal OpenRefine 3.x API client (projects, clustering, mass edits, export).

Used to clean the bibliometric fields exactly as in the OpenRefine GUI
(Edit cells > Cluster and edit), but scripted so every step is reproducible.
"""
import json
import requests

import os
BASE = os.environ.get("OPENREFINE_URL", "http://127.0.0.1:3333")
S = requests.Session()
S.trust_env = False  # local server: never go through the proxy


def _token():
    return S.get(f"{BASE}/command/core/get-csrf-token").json()["token"]


def create_project(csv_path, name):
    opts = {"separator": ",", "headerLines": 1, "guessCellValueTypes": False,
            "processQuotes": True, "storeBlankRows": False, "encoding": "UTF-8"}
    with open(csv_path, "rb") as f:
        r = S.post(f"{BASE}/command/core/create-project-from-upload",
                   params={"csrf_token": _token()},
                   files={"project-file": (csv_path.split("/")[-1], f, "text/csv")},
                   data={"project-name": name, "format": "text/line-based/*sv",
                         "options": json.dumps(opts)},
                   allow_redirects=False)
    loc = r.headers.get("Location", "")
    if "project=" not in loc:
        raise RuntimeError(f"project creation failed: {r.status_code} {r.text[:300]}")
    return loc.split("project=")[1]


def clusters(project, column, ctype, function, params=None):
    """ctype: 'binning' (key collision) or 'knn' (nearest neighbour)."""
    clusterer = {"type": ctype, "function": function, "column": column, "params": params or {}}
    r = S.post(f"{BASE}/command/core/compute-clusters",
               params={"project": project, "csrf_token": _token()},
               data={"engine": json.dumps({"facets": [], "mode": "row-based"}),
                     "clusterer": json.dumps(clusterer)})
    r.raise_for_status()
    return r.json()  # list of clusters; each = list of {"v": value, "c": count}


def mass_edit(project, column, edits, description=""):
    """edits: list of {"from": [values...], "to": value} (same as the Cluster dialog's Merge)."""
    r = S.post(f"{BASE}/command/core/mass-edit",
               params={"project": project, "csrf_token": _token()},
               data={"columnName": column, "expression": "value",
                     "edits": json.dumps(edits),
                     "engine": json.dumps({"facets": [], "mode": "row-based"})})
    r.raise_for_status()
    return r.json()


def text_transform(project, column, expression):
    r = S.post(f"{BASE}/command/core/text-transform",
               params={"project": project, "csrf_token": _token()},
               data={"columnName": column, "expression": expression, "onError": "keep-original",
                     "repeat": "false", "repeatCount": "10",
                     "engine": json.dumps({"facets": [], "mode": "row-based"})})
    r.raise_for_status()
    return r.json()


def operations(project):
    return S.get(f"{BASE}/command/core/get-operations", params={"project": project}).json()


def export_csv(project, path):
    r = S.post(f"{BASE}/command/core/export-rows",
               params={"csrf_token": _token()},
               data={"project": project, "format": "csv",
                     "engine": json.dumps({"facets": [], "mode": "row-based"})})
    r.raise_for_status()
    with open(path, "wb") as f:
        f.write(r.content)
