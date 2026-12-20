"""Automatic number plate recognition: OpenCV plate localisation + OCR (EasyOCR or Tesseract)."""
import re
import cv2
from config import CFG

PLATE_RE = re.compile(CFG.PLATE_REGEX)
_reader = None


def _ocr(img):
    global _reader
    try:
        import easyocr
        _reader = _reader or easyocr.Reader(["en"], gpu=False)
        return " ".join(_reader.readtext(img, detail=0))
    except Exception:
        import pytesseract
        return pytesseract.image_to_string(img, config="--psm 7")


def read_plate(frame, bbox=None):
    """Return a normalised plate string like 'TS09EX4821', or None."""
    crop = frame if bbox is None else frame[max(0, bbox[1]):bbox[3], max(0, bbox[0]):bbox[2]]
    if crop.size == 0:
        return None
    gray = cv2.bilateralFilter(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), 11, 17, 17)
    edges = cv2.Canny(gray, 30, 200)
    cnts = sorted(cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)[0],
                  key=cv2.contourArea, reverse=True)[:12]
    for c in cnts:
        x, y, w, h = cv2.boundingRect(c)
        if h > 0 and 2.0 < w / h < 6.0 and w > 60:
            roi = cv2.resize(gray[y:y + h, x:x + w], None, fx=2, fy=2)
            txt = re.sub(r"[^A-Z0-9]", "", _ocr(roi).upper())
            if PLATE_RE.match(txt):
                return txt
    return None
