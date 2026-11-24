"""IBM Quantum Platform diagnostic for GitHub Actions.

Uses the official Qiskit IBM Runtime client for Quantum Platform access.
Never prints API keys or IAM bearer tokens.
"""

import os
import re
import sys

import requests

API_KEY = os.environ.get("IQP_API_KEY", "").strip()
INSTANCE_CRN = os.environ.get("IQP_INSTANCE_CRN", "").strip()


def redact(value):
    text = str(value)
    for secret in (API_KEY,):
        if secret:
            text = text.replace(secret, "[REDACTED]")
    return text


def report_cloudflare_details(message):
    """Extract useful Cloudflare diagnostics without retrying blocked requests."""
    text = str(message)
    ray_ids = sorted(set(re.findall(r"\b[0-9a-f]{16,32}\b", text, re.IGNORECASE)))
    if "1010" in text or "browser_signature_banned" in text:
        print("Cloudflare Error 1010 detected: browser signature rejected.")
        print("This is an access-control block, not an IAM credential failure.")
        print("Do not retry or rotate User-Agent strings to bypass the block.")
    for ray_id in ray_ids:
        print("Cloudflare/Ray identifier:", ray_id)


def main():
    print("=" * 64)
    print("IBM QUANTUM PLATFORM DIAGNOSTIC")
    print("=" * 64)

    if not API_KEY or not INSTANCE_CRN:
        print("FAIL: Missing GitHub Actions secret(s).")
        print("Expected existing secrets: IQP_API_KEY and IQP_INSTANCE_CRN.")
        return 1

    # 1. Verify dependencies.
    print("\n[1/4] Checking Qiskit IBM Runtime installation...")
    try:
        import qiskit_ibm_runtime
        from qiskit_ibm_runtime import QiskitRuntimeService
        print("PASS: qiskit-ibm-runtime", qiskit_ibm_runtime.__version__)
    except ImportError as exc:
        print("FAIL: Qiskit Runtime import:", redact(exc))
        return 1

    # 2. Independently verify that the IBM API key can obtain an IAM token.
    print("\n[2/4] Testing IBM IAM authentication...")
    try:
        response = requests.post(
            "https://iam.cloud.ibm.com/identity/token",
            headers={
                "Accept": "application/json",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={
                "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                "apikey": API_KEY,
            },
            timeout=20,
        )
        if response.status_code != 200:
            print("FAIL: IBM IAM returned HTTP", response.status_code)
            print(redact(response.text[:800]))
            return 1
        iam_token = response.json().get("access_token")
        if not iam_token:
            print("FAIL: IAM response did not contain an access token.")
            return 1
        print("PASS: IBM IAM authentication. Token was not displayed.")
        del iam_token
    except requests.RequestException as exc:
        print("FAIL: IAM network request:", redact(exc))
        return 1
    except ValueError:
        print("FAIL: IAM returned a response that was not valid JSON.")
        return 1

    # 3. Initialize the official IBM Quantum Platform client.
    print("\n[3/4] Initializing QiskitRuntimeService...")
    try:
        service = QiskitRuntimeService(
            channel="ibm_quantum_platform",
            token=API_KEY,
            instance=INSTANCE_CRN,
        )
        print("PASS: Qiskit Runtime service initialized.")
    except Exception as exc:
        detail = redact(exc)
        print("FAIL: Quantum service initialization.")
        print("Error type:", type(exc).__name__)
        print("Error detail:", detail[:1600])
        report_cloudflare_details(detail)
        print("If this is HTTP 403 / Cloudflare 1010, IBM support must investigate the block.")
        return 1

    # 4. Read the official usage balance. This is a usage query only and
    # does not submit a quantum job or consume QPU runtime.
    print("\\n[4/5] Reading IBM Quantum usage balance...")
    try:
        usage = service.usage()
        if isinstance(usage, dict):
            remaining = usage.get("usage_remaining_seconds")
            used = usage.get("usage_seconds")
        else:
            remaining = getattr(usage, "usage_remaining_seconds", None)
            used = getattr(usage, "usage_seconds", None)

        if remaining is None:
            print("WARN: IBM returned usage data without usage_remaining_seconds.")
            print("Usage response type:", type(usage).__name__)
        else:
            remaining = float(remaining)
            print("IBM-reported remaining runtime: {:.0f} seconds ({:.2f} minutes/RUs)".format(
                remaining, remaining / 60.0
            ))
        if used is not None:
            used = float(used)
            print("IBM-reported used runtime: {:.0f} seconds ({:.2f} minutes/RUs)".format(
                used, used / 60.0
            ))
    except Exception as exc:
        detail = redact(exc)
        print("WARN: Could not retrieve IBM usage balance.")
        print("Error type:", type(exc).__name__)
        print("Error detail:", detail[:1200])
        print("No quantum job was submitted.")

    # 5. Ask the supported client to discover backends.
    print("\\n[5/5] Discovering available quantum backends...")
    try:
        backends = service.backends()
        print("PASS: Backend discovery completed.")
        print("Backends visible:", len(backends))
        for backend in backends:
            print(" -", backend.name)
    except Exception as exc:
        detail = redact(exc)
        print("FAIL: Backend discovery.")
        print("Error type:", type(exc).__name__)
        print("Error detail:", detail[:1600])
        report_cloudflare_details(detail)
        print("Check IBM instance access and the IAM actions required by your plan.")
        return 1

    print("\n" + "=" * 64)
    print("SUCCESS: IAM authentication, Quantum service, and backend discovery passed (usage balance checked when permitted).")
    print("=" * 64)
    return 0


if __name__ == "__main__":
    sys.exit(main())
