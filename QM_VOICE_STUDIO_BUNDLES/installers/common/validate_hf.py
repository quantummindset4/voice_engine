#!/usr/bin/env python3

import sys
import urllib.request
import urllib.error
import re

token = sys.stdin.readline().strip()

if not re.fullmatch(r"hf_[A-Za-z0-9]+", token):
    print("Invalid Hugging Face token format.")
    sys.exit(1)

def check(url, method="GET"):
    request = urllib.request.Request(
        url,
        headers={"Authorization": "Bearer " + token},
        method=method
    )

    with urllib.request.urlopen(request, timeout=30):
        pass

try:
    check("https://huggingface.co/api/whoami-v2")
except urllib.error.HTTPError as exc:
    print(f"Account authentication failed (HTTP {exc.code}).")
    sys.exit(2)
except (OSError, TimeoutError):
    print("Cannot connect to Hugging Face. Check your internet.")
    sys.exit(3)

try:
    check(
        "https://huggingface.co/ai4bharat/IndicF5/"
        "resolve/fb652a96e508091045890dae5bb99fe511facbcf/config.json",
        method="HEAD"
    )
except urllib.error.HTTPError as exc:
    print(
        f"IndicF5 access failed (HTTP {exc.code}). "
        "Check model authorization and token permissions."
    )
    sys.exit(4)
except (OSError, TimeoutError):
    print("Cannot verify model access. Check your internet.")
    sys.exit(3)

print("Hugging Face authentication and IndicF5 access verified.")
