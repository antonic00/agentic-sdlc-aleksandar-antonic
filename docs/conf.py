"""Sphinx configuration file for Mars Rover Simulator documentation."""

# -- Project information -----------------------------------------------------
project = "Mars Rover Simulator"
copyright = "2026, Aleksandar Antonić"
author = "Aleksandar Antonić"
release = "1.0.0"

# -- General configuration ---------------------------------------------------
extensions = [
    "sphinx_wagtail_theme",
    "myst_parser",
    "sphinx_new_tab_link",
]

new_tab_link_show_external_link_icon = True

exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# -- Options for HTML output -------------------------------------------------
html_theme = "sphinx_wagtail_theme"

html_theme_options = {
    "project_name": "Mars Rover Simulator",
    "github_url": "https://github.com/antonic00/agentic-sdlc-aleksandar-antonic",
    "footer_links": "",
}

html_show_copyright = True
html_last_updated_fmt = "%b %d, %Y"
html_show_sphinx = False

# -- MyST Parser configuration -----------------------------------------------
myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "tasklist",
]

# Suppress heading-level warnings that originate from existing architecture and
# user-story Markdown files. Those files use heading levels that do not start
# at H1 in some sections (e.g. sub-headings used as stand-alone sections).
# Editing the content is out of scope for the docs-site task, so the warning
# is suppressed here instead.
suppress_warnings = ["myst.header"]
