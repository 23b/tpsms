import requests
import re
import time
import json

def _extract_variables(js):
    result = {"exponent": None, "modulus": None, "sequence": None}

    ee = re.search(r'var\s+ee\s*=\s*"([0-9a-fA-F]+)"', js)
    nn = re.search(r'var\s+nn\s*=\s*"([0-9a-fA-F]+)"', js)
    seq = re.search(r'var\s+seq\s*=\s*"?(\d+)"?', js)

    if ee:
        result["exponent"] = ee.group(1)
    if nn:
        result["modulus"] = nn.group(1)
    if seq:
        result["sequence"] = seq.group(1)

    return result


def _parse_response_payload(payload):
    # Newer firmware returns JSON; older variants may return JS var assignments.
    try:
        parsed = json.loads(payload)
        return {
            "exponent": parsed.get("ee"),
            "modulus": parsed.get("nn"),
            "sequence": parsed.get("seq"),
        }
    except json.JSONDecodeError:
        return _extract_variables(payload)

async def fetch_public_key(base_url):
    cache_buster = int(time.time() * 1000)
    base = base_url.rstrip('/')
    referer = f"{base}/"

    # Match firmware login flow: pre-login call is typically POST /cgi/getParm.
    response = requests.post(f"{base}/cgi/getParm", headers={"Referer": referer}, verify=False)
    if response.status_code != 200:
        # Fallback used by post-login traffic and some variants.
        url = f"{base}/cgi/getParm?_={cache_buster}"
        response = requests.get(url, headers={"Referer": referer}, verify=False)
    response.raise_for_status()

    variables = _parse_response_payload(response.text)
    #
    # print("Modulus:", variables["modulus"])
    # print("Exponent:", variables["exponent"])
    # print("Sequence:", variables["sequence"])

    if not variables["exponent"] or not variables["modulus"] or not variables["sequence"]:
        raise ValueError("Router public key response format changed or is invalid.")

    return {
        "exponent": bytes.fromhex(variables["exponent"]),
        "modulus": bytes.fromhex(variables["modulus"]),
        "sequence": int(variables["sequence"]),
    }