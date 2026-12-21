"""Place a handwritten signature image on a PDF page."""

import argparse
import math
from pathlib import Path

import pymupdf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Source PDF")
    parser.add_argument("signature", type=Path, help="Signature PNG")
    parser.add_argument("output", type=Path, help="Path for a new PDF")
    parser.add_argument("--page", type=int, help="Page number, starting at 1 (default: last page)")
    parser.add_argument("--x", type=float, required=True, help="Left edge in points from the visible page origin")
    parser.add_argument("--y", type=float, required=True, help="Top edge in points from the visible page origin")
    parser.add_argument("--width", type=float, default=97, help="Image width in points (default: 97)")
    args = parser.parse_args()

    if not all(math.isfinite(value) for value in (args.x, args.y, args.width)):
        parser.error("x, y, and width must be finite numbers")
    if args.width <= 0:
        parser.error("width must be positive")

    try:
        signature = pymupdf.Pixmap(args.signature)
        with pymupdf.open(args.source) as document:
            if not document.is_pdf or document.needs_pass:
                parser.error("the source must be a PDF that can be opened without a password")
            page_number = document.page_count if args.page is None else args.page
            if not 1 <= page_number <= document.page_count:
                parser.error(f"page must be between 1 and {document.page_count}")

            page = document[page_number - 1]
            height = args.width * signature.height / signature.width
            position = pymupdf.Rect(args.x, args.y, args.x + args.width, args.y + height)
            if not page.rect.contains(position):
                parser.error("the signature rectangle must fit on the selected page")

            page.insert_image(
                position * page.derotation_matrix,
                pixmap=signature,
                rotate=page.rotation,
            )
            data = document.tobytes(garbage=3, deflate=True)

        output = args.output.open("xb")
        try:
            with output:
                output.write(data)
        except OSError:
            args.output.unlink(missing_ok=True)
            raise
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")

    print(f"Saved {args.output} (page {page_number})")


if __name__ == "__main__":
    main()
