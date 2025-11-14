import os
from typing import Callable, Optional
import fitz  # PyMuPDF


def extract_images(pdf_path: str, output_dir: str, progress_callback: Optional[Callable[[int, int, int], None]] = None) -> int:
    """Extract all images from a PDF using PyMuPDF.

    Args:
        pdf_path: Path to the PDF file.
        output_dir: Directory where images will be saved.
        progress_callback: Optional callable receiving (current_page, total_pages, total_images_extracted).

    Returns:
        Total number of images extracted.
    """
    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(f"PDF 파일을 찾을 수 없습니다: {pdf_path}")
    if not os.path.isdir(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    doc = fitz.open(pdf_path)
    total_pages = doc.page_count
    total_images = 0

    for page_index in range(total_pages):
        page = doc.load_page(page_index)
        image_list = page.get_images(full=True)
        # image_list entries: (xref, smask, width, height, bpc, colorspace, alt, name, ...)
        for img_number, img_info in enumerate(image_list, start=1):
            xref = img_info[0]
            try:
                pix = fitz.Pixmap(doc, xref)
            except Exception as e:
                # Skip problematic image but continue
                continue
            # Handle CMYK or alpha by converting
            if pix.n - pix.alpha >= 4:  # e.g., CMYK
                pix_converted = fitz.Pixmap(fitz.csRGB, pix)
                target_pix = pix_converted
            else:
                target_pix = pix
            filename = f"page{page_index + 1}_img{img_number}_xref{xref}.png"
            save_path = os.path.join(output_dir, filename)
            target_pix.save(save_path)
            if target_pix is not pix:
                target_pix = None
            pix = None
            total_images += 1
        if progress_callback:
            progress_callback(page_index + 1, total_pages, total_images)

    doc.close()
    return total_images


__all__ = ["extract_images"]
