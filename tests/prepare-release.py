"""Validate the signed Android release and optionally stage the APK + update metadata.

Run from the release worktree. Requires Android SDK build-tools (aapt2, apksigner).
Never puts signing credentials in source control. Does not publish or push anything.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"

def require(condition, message):
    if not condition:
        raise SystemExit("RELEASE BLOCKED: " + message)

def run_tool(command):
    result = subprocess.run(command, text=True, capture_output=True)
    require(result.returncode == 0, f"{command[0]} failed: {result.stderr.strip()}")
    return result.stdout

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path, help="New APK signed by the existing release signer")
    parser.add_argument("--apksigner", default="apksigner")
    parser.add_argument("--aapt2", default="aapt2")
    parser.add_argument("--stage", action="store_true", help="Replace local APK and metadata after every check passes")
    args = parser.parse_args()
    apk = args.apk.resolve()
    html = (ROOT / "index.html").read_bytes()
    version = int(re.search(rb"var APP_VERSION = (\d+);", html).group(1))
    manifest = ET.parse(ROOT / "android/AndroidManifest.xml").getroot()
    require(manifest.get(ANDROID_NS + "versionCode") == str(version), "source versionCode mismatch")
    require(manifest.get(ANDROID_NS + "versionName") == str(version), "source versionName mismatch")
    require(f'"khasrana-v{version}"' in (ROOT / "sw.js").read_text(), "service-worker cache version mismatch")
    previous = json.loads((ROOT / "version.json").read_text())
    require(version > previous["version"], "version must exceed the current published update manifest")
    require(apk.is_file(), "new APK file missing")
    with zipfile.ZipFile(apk) as z:
        require(z.read("assets/www/index.html") == html, "APK HTML differs from release website HTML")
    require(shutil.which(args.apksigner) is not None, "Android SDK apksigner not installed")
    require(shutil.which(args.aapt2) is not None, "Android SDK aapt2 not installed")
    signature = run_tool([args.apksigner, "verify", "--verbose", "--print-certs", str(apk)])
    actual = set(re.findall(r"Signer #\d+ certificate SHA-256 digest:\s*([0-9a-fA-F]+)", signature))
    associations = json.loads((ROOT / ".well-known/assetlinks.json").read_text())
    expected = {s.replace(":", "").lower() for item in associations if item["target"]["package_name"] == manifest.get("package") for s in item["target"]["sha256_cert_fingerprints"]}
    require(bool(actual) and {s.lower() for s in actual} == expected, "signing certificate differs from existing Android release")
    badging = run_tool([args.aapt2, "dump", "badging", str(apk)])
    package_line = next((l for l in badging.splitlines() if l.startswith("package:")), "")
    values = dict(re.findall(r"(\w+)='([^']*)'", package_line))
    require(values.get("name") == manifest.get("package"), "APK applicationId mismatch")
    require(values.get("versionCode") == str(version) and values.get("versionName") == str(version), "APK version mismatch")
    payload = apk.read_bytes()
    metadata = {
        "version": version,
        "apk_url": "https://khasrana.com/khasrana.apk",
        "apkUrl": "https://khasrana.com/khasrana.apk",
        "apkBytes": len(payload),
        "apkSha256": hashlib.sha256(payload).hexdigest(),
        "notes": "إصلاح استرجاع التصميم القديم بعد التحديث وتسجيل الدخول، وتفعيل هوية المقهى المعتمدة تلقائياً مع الحفاظ على التصميمات الخاصة المختارة وإتاحة التصميم الافتراضي في الإعدادات."
    }
    if args.stage:
        (ROOT / "khasrana.apk").write_bytes(payload)
        (ROOT / "version.json").write_text(json.dumps(metadata, ensure_ascii=False) + "\n")
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    print("Validated release; " + ("replaced local APK and version.json" if args.stage else "no files changed"))

if __name__ == "__main__":
    main()
