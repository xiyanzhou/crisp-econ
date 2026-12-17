"""Run with Python 3.11+, Typst and Poppler (pdfinfo, pdftotext)."""

import os
import re
import shutil
import subprocess
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = tomllib.loads((ROOT / "typst.toml").read_text())
VERSION = MANIFEST["package"]["version"]
SPEC = f"@preview/crisp-econ:{VERSION}"


def run(*args, **kwargs):
    job = subprocess.run(args, check=False, capture_output=True, text=True, **kwargs)
    if job.returncode:
        raise RuntimeError(f"{args}\n{job.stdout}\n{job.stderr}")
    if args[0] == "typst" and "warning:" in job.stderr:
        raise AssertionError(job.stderr)
    return job.stdout


def compile_pdf(source, *options, root=ROOT):
    pdf = work / "test.pdf"
    run("typst", "compile", "--root", root, "--ignore-system-fonts", *options, source, pdf)
    pages = run("pdftotext", "-layout", pdf, "-").strip("\f").split("\f")
    assert all(page.strip() for page in pages), f"Unexpected blank page for {source}"
    contents = " ".join(" ".join(pages).split())
    details = "".join(run("pdfinfo", *opt, pdf) for opt in [(), ("-meta",), ("-url",)])
    return pages, contents, details


def check_template():
    package = work / "packages" / "preview" / "crisp-econ" / VERSION
    package.mkdir(parents=True)
    for name in ("typst.toml", "lib.typ", "LICENSE", "README.md"):
        shutil.copy(ROOT / name, package)
    for name in ("src", "template"):
        shutil.copytree(ROOT / name, package / name, ignore=shutil.ignore_patterns("*.pdf"))
    paper = work / "paper"
    run("typst", "init", SPEC, paper)
    source = paper / MANIFEST["template"]["entrypoint"]
    assert SPEC in source.read_text()

    for mode, count in {
        "working-paper": 3,
        "aer": 2,
        "management-science": 2,
        "jf": 4,
        "title-page": 1,
    }.items():
        options = [] if mode == "working-paper" else ["--input", f"mode={mode}"]
        pages, text, info = compile_pdf(source, *options, root=paper)
        assert len(pages) == count, (mode, len(pages))
        assert "612 x 792" in info and "Abstract" in pages[0]
        assert len(pages[0].split("Abstract")[1].split("Keywords")[0].split()) <= 100
        if mode in ("aer", "management-science"):
            for private in (
                "Mira Chen",
                "Daniel Reyes",
                "Northbridge",
                "Lakeview",
                "mailto:",
                "December",
                "disclosure",
            ):
                assert private not in text + info, (mode, private)
            assert "A customer" in pages[0]
            assert ("I. Measuring" if mode == "aer" else "1 Measuring") in text
        else:
            assert "Mira Chen, Daniel Reyes" in info and "mailto:chen@example.org" in info
        if mode == "title-page":
            assert "A customer" not in text and "References" not in text
            continue
        if mode == "jf":
            assert "Disclosures" in pages[1] and "A customer" in pages[2]
        if mode == "working-paper":
            assert pages[1].strip().endswith("1")
        for expected in (
            "Table 1.",
            "Figure 1.",
            "Gupta (1988)",
            "(Hendel and Nevo 2006)",
            "24 12 6 6",
            "(2.70) (2.67) (3.21) (2.98)",
            "[−1.04, 13.04]",
        ):
            assert expected in text, (mode, expected)
        assert "https://doi.org/10.1177/002224378802500402" in info
    for standard in ("a-2u", "ua-1"):
        compile_pdf(source, "--pdf-standard", standard, root=paper)
    print("Template, five modes, PDF/A-2u and PDF/UA-1 passed")

    readme = (package / "README.md").read_text()
    snippets = re.findall(r"```typ(?:st)?\n(.*?)```", readme, re.DOTALL)
    assert snippets and all(SPEC in code for code in snippets)
    for code in snippets:
        (paper / "readme.typ").write_text(code)
        compile_pdf(paper / "readme.typ", root=paper)
    print("README examples passed")


def check_components():
    fixture = ROOT / "tests/features.typ"
    _, text, info = compile_pdf(fixture)
    assert "Alice Smith, Bo Jones" in info and "Keywords:" not in text
    for expected in (
        "Revised May 1, 2025",
        "Private funding",
        "Dept, Sample Lab",
        "JEL codes: C10",
        "Text1",
        "Section 1, Part 1, Equation (1), Theorem 1, Theorem 2, Proposition 1",
        "Table 1, and page 2",
        "APPENDIX",
        "mean(x)",
    ):
        assert expected in text, expected
    for arg in ("blind=yes", "mode=aer", "mode=management-science"):
        _, text, info = compile_pdf(fixture, "--input", arg)
        for private in (
            "Alice",
            "Bo Jones",
            "Sample Lab",
            "Private",
            "example.org",
            "2025",
            "mailto:",
        ):
            assert private not in text + info, (arg, private)
        assert "Body note" in text and "JEL codes: C10" in text
    print("Footnotes, references, statements, tables and anonymity passed")

    cases = [
        ("#show: econ-paper.with()\nText", 1),
        ('#show: econ-paper.with(paper: "a4", margin: 2cm, font: "New Computer Modern")\nText', 1),
        (
            (
                "#show: econ-paper.with(title: [Title], authors: range(7).map(i => (name: [Author #i], "
                "note: [Email #i])), abstract: lorem(120))\nBody"
            ),
            2,
        ),
    ]
    temp = work / "case.typ"
    for source, count in cases:
        temp.write_text(f'#import "{SPEC}": *\n{source}')
        assert len(compile_pdf(temp, root=work)[0]) == count
    temp.write_text(
        f'#import "{SPEC}": *\n#show: econ-paper.with()\n'
        "#booktabs-table(columns: 2, table.header([Row], [Value]), "
        "..range(120).map(i => ([#i], [x])).flatten())"
    )
    pages, _, _ = compile_pdf(temp, root=work)
    assert len(pages) >= 3 and all("Value" in p for p in pages)
    print("Minimal, custom, multi-author and multi-page layouts passed")


def check_bibliography():
    fixture = ROOT / "tests/citations.typ"
    _, text, info = compile_pdf(fixture)
    for expected in (
        "Miller (2021b)",
        "2021a.",
        "2021b.",
        "Kelly, Nash, Ochoa, and Brown 2022",
        "Shepherd et al. 2022",
        "GG Seven, et al.",
        "Working Paper 234",
        "edited by Anne Adams",
        "Inbook, chap. 3",
        "2nd ed.",
        "n.d.",
        "March 1, 2023",
    ):
        assert expected in text, expected
    assert "https://doi.org/10.1234/z1" in info and "unwanted" not in info + text
    compile_pdf(fixture, "--input", "style=chicago-author-date")
    print("Author-year citations, disambiguation, DOI links and style override passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        os.environ.update(
            TYPST_PACKAGE_PATH=str(work / "packages"),
            TYPST_PACKAGE_CACHE_PATH=str(work / "cache"),
            LC_ALL="C.UTF-8",
        )
        print(run("typst", "--version").strip())
        check_template()
        check_components()
        check_bibliography()
