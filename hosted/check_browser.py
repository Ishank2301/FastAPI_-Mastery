"""Check the private app in Docker against disposable PostgreSQL."""
import os
import subprocess
from playwright.sync_api import sync_playwright, expect

url = "http://127.0.0.1:8000"
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.goto(url)
    assert page.request.get(url + "/view").status == 401
    schema = page.request.get(url + "/openapi.json").json()["paths"]
    assert "201" in schema["/entries"]["post"]["responses"]
    assert "/entries/{entry_id}" in schema
    page.fill("#access", os.environ["PRACTICE_KEY"])
    page.fill("#label", "temporary browser record")
    page.locator("#form button").click()
    expect(page.locator("#items")).to_contain_text("temporary browser record")
    subprocess.run(["docker", "compose", "restart", "app"], check=True)
    subprocess.run(["docker", "compose", "up", "--wait", "app"], check=True)
    page.reload()
    page.fill("#access", os.environ["PRACTICE_KEY"])
    page.click("#load")
    page.locator("#items button").click()
    expect(page.locator("#items li")).to_have_count(0)
    browser.close()
