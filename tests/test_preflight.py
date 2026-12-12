from pypdf import PdfWriter

from cli_pdf_print_preflight import inspect_pdf
from cli_pdf_print_preflight.cli import main


def make_pdf(path, width=612, height=792):
    writer = PdfWriter()
    writer.add_blank_page(width=width, height=height)
    with open(path, "wb") as handle:
        writer.write(handle)
    return path


def test_inspect_blank_pdf(tmp_path):
    pdf = make_pdf(tmp_path / "a.pdf")
    report = inspect_pdf(pdf, min_bleed_mm=0)
    assert report.page_count == 1
    assert report.pages[0]["media_size"]["width_mm"] == 215.9
    assert report.pages[0]["media_size"]["height_mm"] == 279.4


def test_bleed_issue(tmp_path):
    pdf = make_pdf(tmp_path / "a.pdf")
    report = inspect_pdf(pdf, min_bleed_mm=3)
    assert not report.ok
    assert any("bleed below" in issue for issue in report.issues)


def test_cli_json(tmp_path, capsys):
    pdf = make_pdf(tmp_path / "a.pdf")
    assert main([str(pdf), "--format", "json", "--min-bleed-mm", "3", "--fail-on-issues"]) == 1
    assert '"page_count": 1' in capsys.readouterr().out
