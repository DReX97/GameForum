from uuid import uuid4
from urllib.parse import urlencode
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:5000"


#Test that the homepage is displayed
def test_homepage(page: Page):
    page.goto(BASE_URL)

    expect(page.get_by_role(
        "heading", name="Welcome to GameForum!"
    )).to_be_visible()


#Test searching for a discussion that does not exist
def test_search_no_results(page: Page):
    page.goto(BASE_URL)

    page.get_by_placeholder("Search posts").fill("NonexistentGame12345")
    page.get_by_role("button", name="Search").click()

    expect(page.get_by_text("No discussions found.")).to_be_visible()


#Test registration, login and logout
def test_authentication(page: Page):
    username = "BrowserUser" + uuid4().hex[:8]
    password = "ExamplePassword123!"

    page.goto(BASE_URL + "/register")

    page.locator('input[name="username"]').fill(username)
    page.locator('input[name="password"]').fill(password)
    page.get_by_role("button", name="Register").click()

    expect(page.get_by_text("Registration successful!")).to_be_visible()

    page.goto(BASE_URL + "/login")

    page.locator('input[name="username"]').fill(username)
    page.locator('input[name="password"]').fill(password)
    page.get_by_role("button", name="Login").click()

    expect(page.get_by_text("Logged in as " + username)).to_be_visible()

    page.get_by_role("button", name="Logout").click()

    expect(page.get_by_role("link", name="Login")).to_be_visible()


#Test that URL input is safely displayed as text
def test_dom_xss_prevention(page: Page):
    message = "<b>DOM test</b>"
    query = urlencode({"msg": message})

    page.goto(BASE_URL + "/?" + query)

    output = page.locator("#dom-output")

    expect(output).to_have_text("Message: " + message)
    expect(output.locator("b")).to_have_count(0)