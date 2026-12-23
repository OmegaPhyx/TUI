# Gagan Gowda: terminal profile

Live at [omegaphyx.github.io](https://omegaphyx.github.io/).

A personal profile that runs in the terminal and in the browser, in English and German.
Built with Python and [Textual](https://textual.textualize.io/). The browser version uses
[textual-wasm](https://github.com/KaiErikNiermann/textual-wasm), so it needs no server.

## Run it in a terminal

    uv run tui-profile

Use the arrow keys and Enter to look around, Esc to go back and `l` to switch language.

## Change the content

All text is in `profile_app/content.py`, in both languages. The terminal and the web pages
are both built from it. The file is public, so keep private details out.

## Change the portrait

    uv run --with pillow python scripts/portrait.py

This rewrites `profile_app/portrait.py` from `private/profile.jpg`. For a new photo, adjust the crops
in `SIZES` at the top of the script. Git ignores the `private` folder, so the photo is not published.

## Change the link preview

    uv run python scripts/card.py

This redraws the pictures shown when someone shares a link. The text is at the top of the script.

## Build the website

    uv run pytest
    uv run python scripts/build.py   # also downloads Python 3.14 once, to compile the browser version
    uv run python -m http.server 8000 --directory dist

Every push to `main` tests, builds and publishes the site with GitHub Actions. This needs
Settings > Pages > Source set to "GitHub Actions".
