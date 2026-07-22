import re

import requests


def _extract_js_var(html, name):
    # Match simple `var name = value` declarations used in TP-Link pages.
    match = re.search(rf"var\s+{re.escape(name)}\s*=\s*([^;]+)", html)
    if not match:
        return None

    raw = match.group(1).strip()
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
        return raw[1:-1]
    if raw.isdigit():
        return int(raw)
    if raw in {"true", "false"}:
        return raw == "true"
    return raw


async def fetch_info(base_url):
    url = f"{base_url.rstrip('/')}/"
    response = requests.get(url, headers={"Referer": url}, verify=False)
    response.raise_for_status()

    html = response.text

    # Keep compatibility by always returning authTimes.
    auth_times = _extract_js_var(html, "authTimes")
    token = _extract_js_var(html, "token")

    info = {"authTimes": auth_times if isinstance(auth_times, int) else 1}
    if token is not None:
        info["token"] = token
    return info