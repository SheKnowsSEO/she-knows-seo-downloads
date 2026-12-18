"""Exercise only the public student ZIP with isolated synthetic projects."""
import argparse
import hashlib
import json
import os
import platform
import re
import signal
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("zip", type=Path)
parser.add_argument("--skip-browser", action="store_true")
parser.add_argument("--skip-live-crawl", action="store_true")
args = parser.parse_args()
assert hashlib.sha256(args.zip.read_bytes()).hexdigest() == "80912fe080414be33f64ac52967b673c999d7f21db70a251e84219943fc8c658"
print(f"Verified student ZIP on {platform.platform()} / Python {platform.python_version()}", flush=True)

def stop(proc):
    if proc.poll() is None:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True, check=False)
        else:
            os.killpg(proc.pid, signal.SIGTERM)
        proc.wait(timeout=20)

with tempfile.TemporaryDirectory(prefix="Studio QA ") as temp:
    temp = Path(temp)
    with zipfile.ZipFile(args.zip) as z:
        z.extractall(temp)
    root = temp / "Intentional-Internal-Linking-Studio"
    assert not (root / "data").exists(), "Student ZIP contains data"
    bridge = root / "skill" / "intentional-internal-linking" / "scripts"
    sys.path.insert(0, str(bridge))
    from studio_agent import Studio
    port = 8765

    def start(launcher):
        log = (temp / "studio.log").open("ab")
        if launcher and os.name == "nt":
            cmd = ["cmd.exe", "/d", "/c", "Start Studio (Windows).bat"]
        elif launcher and sys.platform.startswith("linux"):
            cmd = ["sh", "Start Studio (Linux).sh"]
        else:
            cmd = [sys.executable, "studio/server.py", "--no-browser", "--port", str(port)]
        proc = subprocess.Popen(cmd, cwd=root, stdout=log, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, start_new_session=os.name != "nt",
                                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0)
        log.close()
        try:
            for _ in range(60):
                try:
                    return proc, Studio(port)
                except Exception:
                    if proc.poll() is not None:
                        break
                    time.sleep(.5)
            raise RuntimeError((temp / "studio.log").read_text(errors="replace"))
        except Exception:
            stop(proc)
            raise

    def cli(*argv):
        return json.loads(subprocess.check_output([sys.executable, str(bridge / "studio_agent.py"),
                          "--port", str(port), *argv], cwd=root, text=True))

    def nav(page, group, view):
        button = page.locator(f'[data-action="nav-group"][data-value="{group}"]')
        if button.get_attribute("aria-expanded") != "true":
            button.click()
        page.locator(f'#nav [data-action="nav"][data-value="{view}"]').click()

    proc, s = start(True)
    try:
        assert cli("projects") == []
        print("PASS: launcher and AI bridge, clean initial project list", flush=True)
        if args.skip_browser:
            demo = s.request("/api/demo", {})["id"]
        else:
            from playwright.sync_api import sync_playwright, expect
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                page = browser.new_page(viewport={"width": 1280, "height": 900})
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                page.goto(f"http://127.0.0.1:{port}/")
                page.locator('[data-action="demo"]').first.click()
                expect(page.locator("#view").get_by_text("Demo: Nordic Travel Notes", exact=True)).to_be_visible(timeout=20000)
                demo = cli("projects")[0]["id"]
                nav(page, "understand", "map")
                expect(page.get_by_text("Explore your connections", exact=True)).to_be_visible()
                assert page.locator("#view svg").count() > 0, "Expected rendered map"
                nav(page, "improve", "opportunities")
                expect(page.locator("#view")).not_to_be_empty()
                assert not errors, errors
                browser.close()
            print("PASS: Chromium dashboard, demo creation, rendered map, opportunities", flush=True)
        initial = cli("show", "--project", demo)
        assert len(initial["scan"]["pages"]) == 7
        assert len(initial["analysis"]["edges"]) > 0
        review = temp / "review.json"
        review.write_text(json.dumps({"tags": {}, "plan": [{"source":"https://example.com/packing/",
            "target":"https://example.com/winter/", "action":"Add link", "anchor":"winter activities",
            "reason":"Fictional QA task", "priority":"High"}]}), encoding="utf-8")
        assert cli("import-review", "--project", demo, "--file", str(review))["added"] == 1
        saved = cli("show", "--project", demo)["project"]["plan"]
        assert len(saved) == 1 and saved[0]["status"] == "Planned"
        out = temp / "backup.json"
        cli("backup", "--project", demo, "--out", str(out))
        assert json.loads(out.read_text(encoding="utf-8"))["project"]["plan"][0]["id"] == saved[0]["id"]
        print("PASS: link plan import, saved task, backup export", flush=True)
    finally:
        stop(proc)

    # Same extracted folder and default data directory; new process and new session token.
    proc, s = start(False)
    try:
        after = cli("show", "--project", demo)
        assert len(after["scan"]["pages"]) == 7
        assert after["project"]["plan"][0]["id"] == saved[0]["id"]
        assert after["project"]["plan"][0]["status"] == "Planned"
        print("PASS: persistence across complete server restart", flush=True)
        if not args.skip_browser:
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                page = browser.new_page(viewport={"width":1280, "height":900})
                page.goto(f"http://127.0.0.1:{port}/")
                expect(page.locator("#view").get_by_text("Demo: Nordic Travel Notes", exact=True)).to_be_visible(timeout=20000)
                nav(page, "improve", "maintenance")
                expect(page.locator(".plan-card").get_by_text("Fictional QA task", exact=True)).to_be_visible()
                browser.close()
            print("PASS: browser reopened saved project and link plan", flush=True)
        if not args.skip_live_crawl:
            live = cli("create", "--url", "https://sheknowsseo.co/", "--name", "Public site read-only QA")["id"]
            cli("crawl", "--project", live, "--max-pages", "2", "--confirmed")
            for _ in range(180):
                status = cli("progress", "--project", live)
                if status["state"] in ("done", "error"):
                    break
                time.sleep(1)
            assert status["state"] == "done", status
            scan = cli("show", "--project", live)["scan"]
            assert scan and any(p.get("status") == 200 for p in scan["pages"]), "No successful public page; host may block CI"
            print("PASS: actual read-only public crawl", flush=True)
    finally:
        stop(proc)
print("PASS: cross-platform checks complete", flush=True)
