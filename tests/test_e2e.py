import threading

import pytest
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from app import create_app


@pytest.fixture
def browser_page(tmp_path):
    app = create_app()
    app.config["TESTING"] = True

    service = app.extensions["transaction_service"]
    service.transactions.clear()
    service._save()

    server = make_server("127.0.0.1", 5001, app)
    thread = threading.Thread(target=server.serve_forever)
    thread.start()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()

        yield page

        browser.close()

    server.shutdown()
    thread.join()


def test_homepage_opens(browser_page):
    response = browser_page.goto("http://127.0.0.1:5001/")

    assert response is not None
    assert response.status == 200
    assert browser_page.locator("body").is_visible()


def test_statistics_page_opens(browser_page):
    response = browser_page.goto("http://127.0.0.1:5001/statistics")

    assert response is not None
    assert response.status == 200
    assert browser_page.locator("body").is_visible()
