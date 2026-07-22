import requests
import json


async def fetch_busy(base_url):
    url = f"{base_url.rstrip('/')}/cgi/getBusy"
    response = requests.post(url, headers={"Referer": f"{base_url.rstrip('/')}/"}, verify=False)
    response.raise_for_status()

    js = response.text

    try:
        payload = json.loads(js)
        return {
            "is_logged_in": bool(int(payload.get("isLogined", 0))),
            "is_busy": bool(int(payload.get("isBusy", 0))),
        }
    except json.JSONDecodeError:
        # Legacy firmware fallback.
        is_logged_in_line, is_busy_line, _ = [line.strip() for line in js.split("\n") if line.strip()]

        return {
            "is_logged_in": bool(int(is_logged_in_line[14:-1])),
            "is_busy": bool(int(is_busy_line[11:-1])),
        }