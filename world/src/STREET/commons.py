import json, urllib.request, urllib.parse, urllib.error, time
UA = {"User-Agent": "reference-photo-lookup/1.0"}
def get(u, n=4):
    """one request at a time, waits as long as the server asks"""
    for i in range(n):
        try: r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read(); time.sleep(1.2); return r
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            w = int(e.headers.get("Retry-After") or 15); print("wait", w, flush=True); time.sleep(min(w, 40))
    raise SystemExit("still throttled")
def api(**k): k.update(format="json", action="query"); return json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(k)))
