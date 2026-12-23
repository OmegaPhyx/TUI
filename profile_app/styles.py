"""Layout. Kept in Python so the browser build always includes it."""

CSS = """
Screen { background: $background; color: $foreground; }
Static { height: auto; }

#home, #page { height: 1fr; padding: 1 2; scrollbar-size-vertical: 1; }
#hero { layout: horizontal; height: auto; }
#portrait { width: auto; margin-right: 3; color: #dcdcdc; }
#intro { width: 1fr; max-width: 64; height: auto; }
#name { width: auto; margin-bottom: 1; }
#bio, #menu { margin-bottom: 1; }
.keys { color: #a0a0a0; }
#page-keys { margin-top: 1; }
#page-text { max-width: 84; }

/* Narrow windows: the portrait goes above the text. */
.-narrow #hero { layout: vertical; }
.-narrow #portrait { margin-right: 0; }
.-narrow #name { margin-bottom: 0; }
"""
