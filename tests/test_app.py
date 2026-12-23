import asyncio
from dataclasses import replace

import pytest
from textual.widgets import Static

from profile_app import app as app_module
from profile_app import content, portrait
from profile_app.app import ProfileApp


def drive(steps, size=(120, 41)):
    """Run the app headlessly and hand it to an async test body."""

    async def runner():
        app = ProfileApp()
        opened: list[str] = []
        app.open_url = lambda url, **_: opened.append(url)
        async with app.run_test(size=size) as pilot:
            await steps(app, pilot, opened)

    asyncio.run(runner())


def text_of(app, selector):
    return str(app.query_one(selector, Static).content)


def test_arrows_and_enter_open_every_page():
    async def steps(app, pilot, _):
        for page in content.PAGES:
            await pilot.press("enter")
            assert app.page == page
            assert content.ENGLISH.ui[page] in text_of(app, "#page-text")
            await pilot.press("escape", "right")
            assert app.page == "home"
        assert app.chosen["home"] == 0

    drive(steps)


def test_only_the_chosen_item_is_highlighted():
    async def steps(app, pilot, _):
        await pilot.press("right")
        await pilot.pause()
        accent = {
            segment.text.strip()
            for y in range(app.size.height)
            for segment in app.screen._compositor.render_strips()[y]
            if segment.style and segment.style.bold and segment.style.color
            and segment.style.color.name == "#5fd7d7"
        }
        assert accent == {"♦\u00a0Projects"}

    drive(steps)


def test_clicking_a_menu_item_opens_it():
    async def steps(app, pilot, _):
        await pilot.click("#menu", offset=(18, 0))
        assert app.page == "projects"
        await pilot.click("#page-keys", offset=(2, 0))
        assert app.page == "home"

    drive(steps)


def test_a_project_opens_and_escape_returns_one_level():
    async def steps(app, pilot, opened):
        await pilot.press("right", "enter", "down", "down", "enter")
        assert content.ENGLISH.projects[2].points[0] in text_of(app, "#page-text")
        await pilot.press("enter")
        assert opened == []
        await pilot.press("escape")
        assert app.page == "projects" and app.project is None and app.chosen["projects"] == 2
        await pilot.press("escape")
        assert app.page == "home"

    drive(steps)


def test_a_project_with_a_link_opens_it(monkeypatch):
    first = replace(content.ENGLISH.projects[0], url="https://example.com/x")
    linked = replace(content.ENGLISH, projects=(first, *content.ENGLISH.projects[1:]))
    monkeypatch.setitem(app_module.PROFILES, "en", linked)

    async def steps(app, pilot, opened):
        await pilot.press("right", "enter", "enter")
        assert "example.com/x" in text_of(app, "#page-text")
        await pilot.press("enter")
        assert opened == ["https://example.com/x"]

    drive(steps)


def test_contact_opens_the_right_links():
    async def steps(app, pilot, opened):
        await pilot.press("left", "enter")
        assert app.page == "contact"
        for _link in content.LINKS:
            await pilot.press("enter", "down")
        assert opened == [url for _key, _label, url, _shown in content.LINKS]

    drive(steps)


def test_language_switch_keeps_the_place():
    async def steps(app, pilot, _):
        await pilot.press("right", "enter", "down", "enter", "l")
        assert content.GERMAN.projects[1].summary in text_of(app, "#page-text")
        await pilot.press("escape", "escape")
        assert content.GERMAN.bio[0] in text_of(app, "#bio")

    drive(steps)


def test_long_pages_scroll_with_the_arrows():
    async def steps(app, pilot, _):
        await pilot.press("enter", "down", "down")
        await pilot.pause()
        assert app.query_one("#page").scroll_y == 2

    drive(steps, (80, 20))


def test_the_portrait_follows_the_window():
    async def steps(app, pilot, _):
        for size, art in (
            ((120, 41), portrait.LARGE),
            ((120, 30), portrait.MEDIUM),
            ((49, 44), portrait.SMALL),
            ((120, 41), portrait.LARGE),
        ):
            await pilot.resize_terminal(*size)
            await pilot.pause()
            assert text_of(app, "#portrait") == art

    drive(steps)


@pytest.mark.parametrize("lang", ["en", "de"])
@pytest.mark.parametrize("size", [(49, 46), (90, 30), (120, 30), (120, 41), (160, 50)])
def test_home_fits_without_scrolling(size, lang):
    async def steps(app, pilot, _):
        if lang == "de":
            await pilot.press("l")
        await pilot.pause()
        for selector in ("#portrait", "#name", "#bio", "#menu", "#home-keys"):
            region = app.query_one(selector).region
            assert region.right <= size[0] and region.bottom <= size[1], (selector, region)

    drive(steps, size)


@pytest.mark.parametrize("size", [(45, 38), (43, 33), (90, 20)])
def test_the_menu_is_in_view_on_a_phone(size):
    async def steps(app, pilot, _):
        await pilot.pause()
        assert app.query_one("#menu").region.bottom <= size[1]
        await pilot.resize_terminal(120, 41)
        await pilot.pause()
        assert app.query_one("#menu").region.y > app.query_one("#bio").region.y

    drive(steps, size)


def test_quit_is_only_available_outside_the_browser(monkeypatch):
    async def steps(app, pilot, _):
        assert app.check_action("quit", ())
        monkeypatch.setattr("profile_app.app.IN_BROWSER", True)
        await pilot.press("q")
        await pilot.pause()
        assert app.is_running

    drive(steps)
