"""Tiny Kie.ai client. The API key is injected by the session proxy."""
import json, sys, time, urllib.request, urllib.error, os, ssl

BASE = "https://api.kie.ai/api/v1"

def _req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method,
                               headers={"Content-Type": "application/json", "Authorization": "Bearer proxy-injected"})
    try:
        with urllib.request.urlopen(r, timeout=60) as f:
            return json.loads(f.read().decode())
    except urllib.error.HTTPError as e:
        return {"http": e.code, "body": e.read().decode()[:600]}

def create(model, inp):
    return _req("POST", "/jobs/createTask", {"model": model, "input": inp})

def info(task_id):
    return _req("GET", f"/jobs/recordInfo?taskId={task_id}")

def wait(task_ids, timeout=420):
    t0, out, pending = time.time(), {}, list(task_ids)
    while pending and time.time() - t0 < timeout:
        for t in list(pending):
            d = (info(t).get("data") or {})
            if d.get("state") in ("success", "fail"):
                out[t] = d; pending.remove(t)
        if pending: time.sleep(6)
    for t in pending: out[t] = {"state": "timeout"}
    return out

if __name__ == "__main__":
    print(json.dumps(create(sys.argv[1], json.loads(sys.argv[2])), indent=1))
