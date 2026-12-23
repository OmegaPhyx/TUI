"""Navigation and drawing. One screen of text, driven by the arrow keys."""

import sys

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Vertical, VerticalScroll
from textual.content import Content
from textual.events import Resize
from textual.theme import Theme
from textual.widgets import Static

from profile_app import content, portrait
from profile_app.content import PAGES, PROFILES, Job, Profile, Project
from profile_app.styles import CSS as APP_CSS

IN_BROWSER = sys.platform == "emscripten"
WIDE = 90
BLACK = Theme(
    name="black",
    primary="#5fd7d7",
    accent="#5fd7d7",
    foreground="#f0f0f0",
    background="#000000",
    surface="#000000",
    panel="#000000",
    dark=True,
)
TITLE = "bold $accent"
DIM = "#a0a0a0"
# Positions (column, row) and shapes of the sparkles around the name.
SPARKLES = ((3, 0, "+"), (17, 0, "·"), (27, 0, "+"), (8, 6, "·"), (22, 6, "+"))


def bullets(points: tuple[str, ...]) -> str:
    return "\n".join(f"• {point}" for point in points)


def entries(jobs: tuple[Job, ...]) -> Content:
    return Content("\n\n").join(
        Content.assemble(
            (job.role, "bold"),
            (f"\n{job.employer}\n{job.period}", DIM),
            f"\n{bullets(job.points)}" if job.points else "",
        )
        for job in jobs
    )


def titled(title: str, text: str) -> Content:
    return Content.assemble((title, "bold"), (f"\n{text}", DIM))


def name_art(frame: int) -> Content:
    """The name with sparkles, of which a different one is dark in every frame."""
    rows = ["", *content.BANNER.splitlines(), ""]
    grid = [list(row.ljust(36)) for row in rows]
    for index, (x, y, shape) in enumerate(SPARKLES):
        if index != frame % len(SPARKLES):
            grid[y][x] = shape
    lines = ["".join(row).rstrip() for row in grid]
    return Content.assemble(lines[0], ("\n" + "\n".join(lines[1:-1]) + "\n", "$accent"), lines[-1])


class ProfileApp(App[None]):
    TITLE = content.NAME
    CSS = APP_CSS
    ENABLE_COMMAND_PALETTE = False
    AUTO_FOCUS = None
    HORIZONTAL_BREAKPOINTS = [(0, "-narrow"), (WIDE, "-wide")]
    BINDINGS = [
        Binding("left", "move(-1)", "Previous"),
        Binding("right", "move(1)", "Next"),
        Binding("up", "up_down(-1)", "Up"),
        Binding("down", "up_down(1)", "Down"),
        Binding("pageup", "scroll(-10)", "Page up"),
        Binding("pagedown,space", "scroll(10)", "Page down"),
        Binding("enter", "choose", "Open"),
        Binding("escape,backspace", "back", "Back"),
        Binding("l", "next_language", "Language"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.lang = "en"
        self.page = "home"
        self.project: int | None = None  # The project being read, if any.
        self.chosen = {"home": 0, "projects": 0, "contact": 0}
        self.frame = 0
        self.bio_length = 4

    @property
    def profile(self) -> Profile:
        return PROFILES[self.lang]

    @property
    def items(self) -> list[str]:
        """What the arrow keys can choose from on the current page."""
        if self.page == "home":
            return [self.profile.ui[page] for page in PAGES]
        if self.page == "projects" and self.project is None:
            return [project.name for project in self.profile.projects]
        if self.page == "contact":
            return [label for _key, label, _url, _shown in content.LINKS]
        return []

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="home", can_focus=False):
            with Container(id="hero"):
                yield Static(id="portrait", markup=False)
                with Vertical(id="intro"):
                    yield Static(id="name")
                    yield Static(id="bio")
                    yield Static(id="menu")
            yield Static(id="home-keys", classes="keys")
        with VerticalScroll(id="page", can_focus=False):
            yield Static(id="page-text")
            yield Static(id="page-keys", classes="keys")

    def on_mount(self) -> None:
        self.register_theme(BLACK)
        self.theme = BLACK.name
        for text in self.query(Static):
            text.auto_links = False  # Link colours would hide which item is chosen.
        self.fit(self.size.width, self.size.height)
        self.set_interval(0.8, self.twinkle)

    def on_resize(self, event: Resize) -> None:
        # self.size still holds the old size at this point.
        self.fit(event.size.width, event.size.height)

    def check_action(self, action: str, parameters: tuple[object, ...]) -> bool | None:
        # Quitting in a browser would leave the visitor on a blank page.
        return not (IN_BROWSER and action == "quit")

    # Drawing

    def fit(self, width: int, height: int) -> None:
        """Pick a portrait and a bio that leave the menu in view."""
        if width >= 148 and height >= 55:
            art = portrait.HUGE
        elif width >= 118 and height >= 37:
            art = portrait.LARGE
        elif width >= WIDE:
            art = portrait.MEDIUM
        else:
            art = portrait.SMALL
        self.query_one("#portrait", Static).update(art)
        self.bio_length = 2 if width < 49 else 3 if width < 110 else 4
        # On a phone the bio would push the menu out of view, so the menu goes first.
        menu, bio = self.query_one("#menu"), self.query_one("#bio")
        if height < (46 if width < WIDE else 28):
            self.query_one("#intro").move_child(menu, before=bio)
        else:
            self.query_one("#intro").move_child(menu, after=bio)
        self.render_all()

    def twinkle(self) -> None:
        self.frame += 1
        if self.page == "home":
            self.query_one("#name", Static).update(name_art(self.frame))

    def render_all(self) -> None:
        at_home = self.page == "home"
        self.query_one("#home").display = at_home
        self.query_one("#page").display = not at_home
        if at_home:
            bio = self.profile.bio
            # The last paragraph says when I can start, so shorten from the middle.
            dim = {2: (), 3: bio[3:], 4: bio[2:]}[self.bio_length]
            self.query_one("#name", Static).update(name_art(self.frame))
            self.query_one("#bio", Static).update(
                Content.assemble(
                    ("\n\n".join(bio[:2]), "bold"), *((f"\n\n{text}", DIM) for text in dim)
                )
            )
            self.query_one("#menu", Static).update(self.choices("   "))
        else:
            self.query_one("#page-text", Static).update(
                Content.assemble(
                    (self.profile.ui[self.page], TITLE), (f"\n{'─' * 24}\n\n", DIM), self.page_body()
                )
            )
        self.query_one("#home-keys" if at_home else "#page-keys", Static).update(self.key_hints())

    def choices(self, separator: str, details: list[str] | None = None) -> Content:
        """A clickable list in which the chosen item is marked."""
        rows = []
        for index, label in enumerate(self.items):
            active = index == self.chosen[self.page]
            # A no-break space keeps the mark on the same line as its label.
            mark = "♦\u00a0" if active else ""
            style = "b $accent" if active else "b"
            row = Content.from_markup(
                f"[@click=app.choose({index})][{style}]$label[/][/]", label=mark + label
            )
            if details:
                row = Content.assemble(row, (f"\n{details[index]}", DIM))
            rows.append(row)
        return Content(separator).join(rows)

    def page_body(self) -> Content:
        profile, ui = self.profile, self.profile.ui
        if self.page == "experience":
            return entries(profile.jobs)
        if self.page == "projects":
            if self.project is None:
                return self.choices("\n\n", [f"{p.period} · {p.summary}" for p in profile.projects])
            return self.project_text(profile.projects[self.project])
        if self.page == "skills":
            return Content("\n\n").join(titled(name, items) for name, items in profile.skills)
        if self.page == "education":
            return Content("\n\n").join(
                (
                    entries(profile.education),
                    titled(ui["certifications"], "\n".join(profile.certifications)),
                    titled(ui["languages"], "\n".join(profile.languages)),
                )
            )
        shown = [shown for _key, _label, _url, shown in content.LINKS]
        return Content.assemble(f"{profile.contact}\n\n", self.choices("\n\n", shown))

    def project_text(self, project: Project) -> Content:
        text = Content.assemble(
            (project.name, "bold"),
            (f"\n{project.period}\n\n{project.summary}\n\n", DIM),
            f"{bullets(project.points)}\n\n",
            (" · ".join(project.tags), DIM),
        )
        if project.url:
            link = Content.from_markup(
                "[@click=app.choose][b $accent]$label →[/] $url[/]",
                label=self.profile.ui["open"],
                url=project.url.removeprefix("https://"),
            )
            text = Content.assemble(text, "\n\n", link)
        return text

    def key_hints(self) -> Content:
        ui = self.profile.ui
        hints: list[tuple[str | None, str]] = []
        if self.page != "home":
            hints.append(("app.back", f"esc {ui['back']}"))
        if self.items:
            hints.append((None, f"{'← →' if self.page == 'home' else '↑ ↓'} {ui['select']}"))
            hints.append(("app.choose", f"enter {ui['enter']}"))
        hints.append(("app.next_language", f"l {ui['language']}"))
        if not IN_BROWSER:
            hints.append(("app.quit", f"q {ui['quit']}"))
        parts = [
            Content.from_markup(f"[@click={action}]$text[/]" if action else "$text", text=text)
            for action, text in hints
        ]
        return Content.assemble("[", Content(" · ").join(parts), "]")

    # Actions

    def action_move(self, step: int) -> None:
        if self.items:
            self.chosen[self.page] = (self.chosen[self.page] + step) % len(self.items)
            self.render_all()

    def action_up_down(self, step: int) -> None:
        if self.items:
            self.action_move(step)
        else:
            self.action_scroll(step)

    def action_scroll(self, lines: int) -> None:
        self.query_one("#home" if self.page == "home" else "#page").scroll_relative(
            y=lines, animate=False
        )

    def action_choose(self, index: int | None = None) -> None:
        """Open the chosen item, or the one that was clicked."""
        if index is not None:
            self.chosen[self.page] = index
        if self.page == "contact":
            self.open_url(content.LINKS[self.chosen["contact"]][2])
            self.render_all()
        elif self.page == "home":
            self.page = PAGES[self.chosen["home"]]
            self.show_from_top()
        elif self.page == "projects" and self.project is None:
            self.project = self.chosen["projects"]
            self.show_from_top()
        elif self.project is not None and (url := self.profile.projects[self.project].url):
            self.open_url(url)

    def action_back(self) -> None:
        if self.project is not None:
            self.project = None
        else:
            self.page = "home"
        self.show_from_top()

    def show_from_top(self) -> None:
        self.render_all()
        self.query_one("#page").scroll_home(animate=False)

    def action_next_language(self) -> None:
        self.lang = "de" if self.lang == "en" else "en"
        self.render_all()


def main() -> None:
    ProfileApp().run()


if __name__ == "__main__":
    main()
