"""Check the running container from the outside: python scripts/check_container.py

Start it first with: docker compose up -d --build --wait
"""

import json
import subprocess
import sys
import urllib.error
import urllib.request

URL = "http://127.0.0.1:8000"


def inside(command: str) -> subprocess.CompletedProcess:
    parts = ["docker", "compose", "exec", "-T", "api", "sh", "-c", command]
    return subprocess.run(parts, capture_output=True, text=True, check=False)


def predict(text: str) -> tuple[int, dict]:
    request = urllib.request.Request(
        f"{URL}/predict",
        data=json.dumps({"text": text}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, {}


def main() -> None:
    logs_command = ["docker", "compose", "logs", "api"]
    scam = "Your parcel could not be delivered. Pay the fee to reschedule: http://post-redelivery.info/a1"
    checks = {
        "a scam is called spam": predict(scam)[1].get("label") == "spam",
        "a login code is let through": predict("Your verification code is 482913")[1].get("label")
        == "ham",
        "an empty message is refused": predict("")[0] == 422,
        "a huge request is refused": predict("a" * 3_000_001)[0] == 413,
        "the server does not run as root": inside("id -u").stdout.strip() not in ("", "0"),
        "nobody can change files in the container": inside("touch /app/x").returncode != 0,
        "messages do not appear in the logs": "parcel"
        not in subprocess.run(logs_command, capture_output=True, text=True, check=True).stdout,
    }
    for name, passed in checks.items():
        print(f"{'ok  ' if passed else 'FAIL'}  {name}")
    if not all(checks.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
