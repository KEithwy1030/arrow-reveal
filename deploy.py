#!/usr/bin/env python3
"""Deploy Arrow Reveal: source -> main, index.html -> gh-pages, enable Pages.
Auth via vault PAT surrogate (custom.github-pat), same pattern as cozy-cat-cafe.
Also regenerates crazygames-single/index.html (forced English) before pushing.
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response  # noqa: E402

CRED = "custom.github-pat"
HOSTS = ["api.github.com"]
BASE = "https://api.github.com"
ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = "arrow-reveal"


def call(method, path, payload=None, ok_codes=()):
    import http.client
    import time

    url = BASE + path
    data = json.dumps(payload).encode() if payload is not None else None
    last_err = None
    for attempt in range(4):
        req = urllib.request.Request(url, data=data, method=method.upper())
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        if data:
            req.add_header("Content-Type", "application/json")
        add_surrogate_to_request(req, CRED, allowed_hosts=HOSTS)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                if resp.status == 204:
                    return {"ok": True, "status": 204}
                return read_json_response(resp)
        except urllib.error.HTTPError as e:
            if e.code in ok_codes:
                return {"ok": False, "status": e.code}
            if e.code >= 500 and attempt < 3:
                last_err = e
                time.sleep(2 * (attempt + 1))
                continue
            body = e.read().decode("utf-8", "replace")[:500]
            raise SystemExit(f"error: {method} {path} HTTP {e.code}: {body}")
        except (http.client.RemoteDisconnected, urllib.error.URLError, TimeoutError) as e:
            last_err = e
            if attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            raise SystemExit(f"error: {method} {path} network: {e}")
    raise SystemExit(f"error: {method} {path} retries exhausted: {last_err}")


def collect(base, skip_dirs=(), skip_files=()):
    out = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, base)
            if rel in skip_files or fn.endswith(".zip"):
                continue
            out.append((rel.replace(os.sep, "/"), full))
    return sorted(out)


def push_tree(owner, files, branch, message):
    tree_items = []
    for rel, full in files:
        with open(full, "rb") as f:
            content = base64.b64encode(f.read()).decode()
        blob = call("POST", f"/repos/{owner}/{REPO}/git/blobs",
                    {"content": content, "encoding": "base64"})
        tree_items.append({"path": rel, "mode": "100644",
                           "type": "blob", "sha": blob["sha"]})
    tree = call("POST", f"/repos/{owner}/{REPO}/git/trees",
                {"tree": tree_items})
    ref = call("GET", f"/repos/{owner}/{REPO}/git/ref/heads/{branch}",
               ok_codes=(404,))
    parents = [ref["object"]["sha"]] if ref.get("object") else []
    commit = call("POST", f"/repos/{owner}/{REPO}/git/commits",
                  {"message": message, "tree": tree["sha"], "parents": parents})
    if parents:
        call("PATCH", f"/repos/{owner}/{REPO}/git/refs/heads/{branch}",
             {"sha": commit["sha"], "force": True})
    else:
        call("POST", f"/repos/{owner}/{REPO}/git/refs",
             {"ref": f"refs/heads/{branch}", "sha": commit["sha"]})
    print(f"{branch}: {len(files)} files -> {commit['sha'][:10]}")
    return commit["sha"]


def build_crazygames():
    with open(os.path.join(ROOT, "index.html")) as f:
        s = f.read()
    needle = 'const FORCE_DEFAULT_LANG = ""; /*__FORCE_LANG__*/'
    assert needle in s, "FORCE_LANG marker missing"
    s = s.replace(needle, 'const FORCE_DEFAULT_LANG = "en"; /*__FORCE_LANG__*/')
    import re as _re  # CrazyGames包不带自站GA4
    s = _re.sub(r"<!-- Google tag.*?gtag\('config'.*?</script>\n", "", s, flags=_re.S)
    out = os.path.join(ROOT, "crazygames-single")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w") as f:
        f.write(s)
    print("crazygames-single regenerated (forced en)")


def main():
    build_crazygames()
    owner = call("GET", "/user")["login"]
    print("owner:", owner)
    r = call("POST", "/user/repos",
             {"name": REPO, "private": False, "auto_init": True,
              "description": "Arrow Reveal - tap arrows, reveal the picture (120 levels, 36 collectible pictures)"},
             ok_codes=(422,))
    print("repo:", "created" if r.get("id") else "already exists")

    source = collect(ROOT, skip_dirs=("shots", "__pycache__"),
                     skip_files=("verify-result.json",))
    push_tree(owner, source, "main", "Arrow Reveal source")

    pages_files = [("index.html", os.path.join(ROOT, "index.html"))]
    push_tree(owner, pages_files, "gh-pages", "Arrow Reveal build")

    pages = call("POST", f"/repos/{owner}/{REPO}/pages",
                 {"source": {"branch": "gh-pages", "path": "/"}},
                 ok_codes=(409,))
    print("pages:", pages.get("html_url") or pages)
    print(f"URL: https://{owner.lower()}.github.io/{REPO}/")


if __name__ == "__main__":
    main()
