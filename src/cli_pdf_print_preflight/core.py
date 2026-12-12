"""Print-readiness checks for PDF files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

POINTS_PER_INCH = 72.0
MM_PER_INCH = 25.4


def _box_size(box):
    width = float(box.width)
    height = float(box.height)
    return {
        "width_pt": round(width, 2),
        "height_pt": round(height, 2),
        "width_mm": round(width / POINTS_PER_INCH * MM_PER_INCH, 2),
        "height_mm": round(height / POINTS_PER_INCH * MM_PER_INCH, 2),
        "width_in": round(width / POINTS_PER_INCH, 3),
        "height_in": round(height / POINTS_PER_INCH, 3),
    }


def _font_embedded(font):
    descriptor = font.get("/FontDescriptor")
    if descriptor:
        return True
    descendants = font.get("/DescendantFonts") or []
    return any(child.get("/FontDescriptor") for child in descendants)


def _page_fonts(page):
    resources = page.get("/Resources") or {}
    fonts = resources.get("/Font") or {}
    result = []
    for name, ref in fonts.items():
        font = ref.get_object() if hasattr(ref, "get_object") else ref
        result.append(
            {
                "name": str(name),
                "base_font": str(font.get("/BaseFont", "unknown")),
                "embedded": _font_embedded(font),
            }
        )
    return result


def _page_images(page, min_pixels=1200):
    images = []
    try:
        for image in page.images:
            width = int(getattr(image, "width", 0) or 0)
            height = int(getattr(image, "height", 0) or 0)
            images.append(
                {
                    "name": str(getattr(image, "name", "image")),
                    "width_px": width,
                    "height_px": height,
                    "low_resolution": min(width, height) < 300 if width and height else False,
                    "estimated_dpi_note": (
                        "pixel dimensions only; placement transform not evaluated"
                    ),
                }
            )
    except Exception:
        return images
    return images


@dataclass(frozen=True, slots=True)
class PreflightReport:
    path: str
    page_count: int
    pages: tuple[dict, ...]
    issues: tuple[str, ...]

    @property
    def ok(self):
        return not self.issues

    def to_dict(self):
        return {
            "path": self.path,
            "page_count": self.page_count,
            "ok": self.ok,
            "issues": list(self.issues),
            "pages": list(self.pages),
        }


def inspect_pdf(path, min_bleed_mm=3.0):
    pdf_path = Path(path)
    reader = PdfReader(str(pdf_path))
    pages = []
    issues = []
    sizes = set()
    for index, page in enumerate(reader.pages, 1):
        mediabox = page.mediabox
        cropbox = page.cropbox if page.cropbox else mediabox
        size = _box_size(mediabox)
        sizes.add((size["width_mm"], size["height_mm"]))
        bleed_w = round(
            max(
                0.0, (float(mediabox.width) - float(cropbox.width)) / POINTS_PER_INCH * MM_PER_INCH
            ),
            2,
        )
        bleed_h = round(
            max(
                0.0,
                (float(mediabox.height) - float(cropbox.height)) / POINTS_PER_INCH * MM_PER_INCH,
            ),
            2,
        )
        fonts = _page_fonts(page)
        images = _page_images(page)
        pages.append(
            {
                "page": index,
                "media_size": size,
                "trim_size": _box_size(cropbox),
                "bleed_mm": {"width_total": bleed_w, "height_total": bleed_h},
                "fonts": fonts,
                "images": images,
            }
        )
        if bleed_w < min_bleed_mm or bleed_h < min_bleed_mm:
            issues.append(f"page {index}: bleed below {min_bleed_mm}mm ({bleed_w}x{bleed_h}mm)")
        for font in fonts:
            if not font["embedded"]:
                issues.append(f"page {index}: font not embedded: {font['base_font']}")
        for image in images:
            if image["low_resolution"]:
                issues.append(
                    f"page {index}: low-resolution image {image['name']} "
                    f"({image['width_px']}x{image['height_px']})"
                )
    if len(sizes) > 1:
        issues.append("inconsistent page sizes detected")
    return PreflightReport(str(pdf_path), len(reader.pages), tuple(pages), tuple(issues))
