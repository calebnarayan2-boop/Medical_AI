
import fitz
import pytesseract
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
from pathlib import Path

pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"


def preprocess_image(image):

    image = ImageOps.exif_transpose(image)
    image = image.convert("L")
    image = ImageOps.autocontrast(image)
    image = ImageEnhance.Contrast(image).enhance(2)
    image = image.resize(
        (image.width * 2, image.height * 2)
    )
    image = image.filter(ImageFilter.SHARPEN)

    return image


def extract_image_text(image):

    image = preprocess_image(image)

    config = "--oem 3 --psm 6"

    return pytesseract.image_to_string(
        image,
        config=config
    ).strip()


def read_document(file_path):

    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    if extension == ".pdf":

        text = ""
        document = fitz.open(file_path)

        for page in document:

            page_text = page.get_text()

            if page_text.strip():
                text += page_text + "\n"
            else:
                pix = page.get_pixmap(
                    matrix=fitz.Matrix(3, 3),
                    colorspace=fitz.csRGB
                )

                image = Image.frombytes(
                    "RGB",
                    [pix.width, pix.height],
                    pix.samples
                )

                text += extract_image_text(image) + "\n"

        document.close()

        return text.strip()

    elif extension in [".png", ".jpg", ".jpeg"]:

        image = Image.open(file_path)

        return extract_image_text(image)

    else:
        raise ValueError("Unsupported file format")
