"""Exercise an isolated CloudStock demo and retain the observed HTTP responses."""
import argparse
import json
import time
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4


def request(base, method, path, expected, data=None):
    payload = None if data is None else json.dumps(data).encode()
    req = Request(base + path, data=payload, method=method,
                  headers={"Content-Type": "application/json"})
    try:
        response = urlopen(req, timeout=10)
    except HTTPError as error:
        response = error
    with response:
        status, body = response.status, json.load(response)
    print(method, path, "->", status, json.dumps(body, ensure_ascii=False), flush=True)
    if status != expected:
        raise RuntimeError(f"Expected {expected}, received {status}")
    return body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://127.0.0.1:8080")
    parser.add_argument("--docker-recovery", action="store_true",
                        help="Stop and restart cloudstock-db on this demo host.")
    args = parser.parse_args()
    if args.docker_recovery and args.base != "http://127.0.0.1:8080":
        parser.error("Docker recovery targets the local deployment only.")
    verify(args.base, docker_recovery if args.docker_recovery else None)


def docker_recovery(action):
    import subprocess
    subprocess.run(["sudo", "docker", action, "cloudstock-db"], check=True)


def verify(base, control):
    print(datetime.now(timezone.utc).isoformat(), base, flush=True)
    request(base, "GET", "/health", 200)
    item = {"name": "Demo-" + uuid4().hex[:8], "quantity": 7, "location": "Rak A"}
    created = request(base, "POST", "/items", 201, item)
    path = "/items/" + str(created["id"])
    try:
        assert created in request(base, "GET", "/items", 200)
        item.update(quantity=12, location="Rak B")
        updated = request(base, "PUT", path, 200, item)
        assert updated == {**item, "id": created["id"]}
        request(base, "POST", "/items", 400, {**item, "quantity": -1})
        request(base, "PUT", path, 400, {**item, "name": ""})
        if control:
            try:
                control("stop")
                request(base, "GET", "/health", 503)
                request(base, "GET", "/items", 503)
            finally:
                control("start")
            for attempt in range(30):
                try:
                    request(base, "GET", "/health", 200)
                    break
                except (RuntimeError, OSError):
                    if attempt == 29:
                        raise
                    time.sleep(1)
            assert updated in request(base, "GET", "/items", 200)
            print("PASS recovery and persistence: same ID, quantity and location")
    finally:
        request(base, "DELETE", path, 200)
    assert not any(row["id"] == created["id"] for row in request(base, "GET", "/items", 200))
    request(base, "DELETE", path, 404)
    print("PASS CRUD, input validation and missing ID")


if __name__ == "__main__":
    main()
