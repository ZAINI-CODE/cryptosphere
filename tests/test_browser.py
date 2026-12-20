import os, threading
from app import app
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright


def test_browser(tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "DATABASE", str(tmp_path / "events.sqlite"))
    server = make_server("127.0.0.1", 0, app, threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:" + str(server.server_port)
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", headless=True)
        p = b.new_page(viewport={"width": 1440, "height": 980}, reduced_motion="reduce")
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.set_default_timeout(4500)

        def shot(name):
            if os.getenv("CAPTURE"):
                p.screenshot(path="docs/screenshots/" + name + ".png")

        p.goto(base)
        p.wait_for_selector(".hero canvas")
        shot("landing")
        p.click(".hero .primary")
        p.wait_for_selector(".welcome")
        p.wait_for_timeout(500)
        shot("overview")
        p.click(".four a")
        p.click("#run")
        p.wait_for_selector("#reuse")

        p.click('[aria-label="Next round"]')
        assert "SubBytes" in p.inner_text(".stages")
        p.click("#reuse")
        p.click("#run")
        p.wait_for_selector("pre")
        assert p.inner_text("pre") == "Meet me at noon"
        p.click("#search")
        p.fill("#query", "benchmark")
        p.click("#matches a")
        p.click("#run")
        p.wait_for_selector("progress")
        p.click("#run")
        p.wait_for_selector("progress")
        p.goto(base + "/dashboard#DES")
        p.click("#run")
        p.click('[aria-label="Next round"]')
        assert "S-boxes" in p.inner_text(".stages")
        p.goto(base + "/dashboard#X.509")
        for action in [
            "Create CA",
            "Create intermediate",
            "Create CSR",
            "Issue",
            "Validate",
            "Revoke",
            "Validate",
        ]:
            p.select_option("[name=action]", action)
            if action == "Create intermediate":
                p.fill("[name=days]", "60")
                p.fill("[name=subject]", "Department")
            if action == "Create CSR":
                p.fill("[name=subject]", "Student")
            if action == "Issue":
                p.fill("[name=days]", "10")
            p.click("#run")
            p.wait_for_selector("#out pre")
        assert p.inner_text("#out pre") == "Revoked"
        p.wait_for_selector(".shelf article:nth-of-type(4)")
        assert "PRIVATE KEY" not in p.evaluate("sessionStorage.certificates")
        p.goto(base + "/dashboard#Learning%20center")
        p.select_option("#topic", "Classical")
        assert p.locator("#guided details").count() == 1
        p.locator("#quiz button").nth(1).click()
        assert "Correct" in p.inner_text("#quiz")
        p.goto(base + "/dashboard#Reports")
        p.wait_for_selector("#trend svg")
        p.select_option("#series", index=1)
        assert "2 matching" in p.inner_text("#trend")
        with p.expect_download() as download:
            p.click("#csv")
        assert "sha256" in download.value.path().read_text()
        p.select_option("#theme", "light")
        p.reload()
        p.wait_for_selector("#events")
        assert p.get_attribute("html", "data-theme") == "light"
        p.set_viewport_size({"width": 375, "height": 812})
        for name in [
            "Overview",
            "Explorer",
            "X.509",
            "Finite field",
            "Settings",
            "Help",
            "History",
            "Course coverage",
            "Documentation",
            "Glossary",
            "Learning center",
            "About",
        ]:
            p.goto(base + "/dashboard#" + name.replace(" ", "%20"))
            p.wait_for_timeout(180)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), name
        p.goto(base)
        p.wait_for_selector(".hero")
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert not errors, errors
        b.close()
    server.shutdown()
