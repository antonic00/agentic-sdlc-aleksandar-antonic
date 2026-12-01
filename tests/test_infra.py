"""Infrastructure constraint tests (docs/user-stories/navigation.md)."""

import pathlib

ROOT = pathlib.Path("/app")


def test_nav_infra_001_1_s3_given_repo_when_inspected_then_portability_files():
    # GIVEN the repository has been cloned from version control

    # WHEN the root of the repository is inspected for the three portability files
    dockerignore = ROOT / ".dockerignore"
    gitattributes = ROOT / ".gitattributes"
    requirements = ROOT / "requirements.txt"

    # THEN .dockerignore exists and contains a line excluding .git
    assert dockerignore.exists(), ".dockerignore must exist"
    di_lines = dockerignore.read_text().splitlines()
    assert ".git" in di_lines, ".dockerignore must contain a '.git' line"

    # THEN .gitattributes contains the line '* text=auto eol=lf'
    assert gitattributes.exists(), ".gitattributes must exist"
    ga_lines = gitattributes.read_text().splitlines()
    assert "* text=auto eol=lf" in ga_lines

    # THEN requirements.txt contains exactly pytest==9.2.0 and no other packages
    req_lines = [
        ln.strip() for ln in requirements.read_text().splitlines() if ln.strip()
    ]
    assert req_lines == ["pytest==9.2.0"]


def test_nav_infra_001_4_s1_given_navigation_py_when_inspected_then_no_io_calls():
    # GIVEN the file src/navigation.py exists
    source = pathlib.Path("src/navigation.py").read_text()

    # WHEN its source is inspected for I/O call strings
    # THEN none of those strings appear anywhere in src/navigation.py
    assert "print(" not in source
    assert "open(" not in source
    assert "sys.exit(" not in source
