#!/usr/bin/env python3
"""Urgram new: write the build configuration and rewrite the repo's placeholder
(self-signed) provisioning profiles for our own bundle id. The IPA is meant to
be re-signed on the device, so none of this is a real Apple identity."""
import json, os, subprocess, sys, tempfile

BUNDLE_ID = "io.github.o87l.urgramnew"
UPSTREAM_ID = "ph.telegra.Telegraph"

api_id = os.environ.get("URGRAM_API_ID", "").strip()
api_hash = os.environ.get("URGRAM_API_HASH", "").strip()
real = bool(api_id and api_hash)
if not real:
    print("::warning::No URGRAM_API_ID / URGRAM_API_HASH secrets: compile test only, login will NOT work.")
    api_id, api_hash = "1", "0" * 32

out = "build-input/urgram"
os.makedirs(out + "/profiles", exist_ok=True)
os.makedirs(out + "/certs", exist_ok=True)

with open(out + "/configuration.json", "w") as f:
    json.dump({
        "bundle_id": BUNDLE_ID, "api_id": api_id, "api_hash": api_hash,
        "team_id": "C67CF9S4VU", "is_internal_build": "false", "is_appstore_build": "false",
        "appstore_id": "0", "app_specific_url_scheme": "urgramnew",
        "premium_iap_product_id": "", "enable_siri": False, "enable_icloud": False,
    }, f)

source = "build-system/fake-codesigning"
for name in os.listdir(source + "/certs"):
    with open(f"{source}/certs/{name}", "rb") as a, open(f"{out}/certs/{name}", "wb") as b:
        b.write(a.read())

with tempfile.TemporaryDirectory() as tmp:
    key, cert = tmp + "/key.pem", tmp + "/cert.pem"
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "30",
                    "-subj", "/CN=urgram-placeholder", "-keyout", key, "-out", cert],
                   check=True, capture_output=True)
    for name in os.listdir(source + "/profiles"):
        if not name.endswith(".mobileprovision"):
            continue
        plist = subprocess.run(["openssl", "smime", "-inform", "der", "-verify", "-noverify",
                                "-in", f"{source}/profiles/{name}"],
                               check=True, capture_output=True).stdout
        plist = plist.replace(UPSTREAM_ID.encode(), BUNDLE_ID.encode())
        subprocess.run(["openssl", "smime", "-sign", "-binary", "-nodetach", "-outform", "der",
                        "-signer", cert, "-inkey", key, "-out", f"{out}/profiles/{name}"],
                       input=plist, check=True)

with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as f:
    f.write("kind={}\n".format("app" if real else "compile-test"))
