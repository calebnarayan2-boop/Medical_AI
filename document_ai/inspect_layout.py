
import fitz

pdf_path = input("Enter PDF path: ").strip().strip('"')

document = fitz.open(pdf_path)

for page_number, page in enumerate(document, start=1):

    print(f"\n========== PAGE {page_number} ==========\n")

    blocks = page.get_text("blocks")

    for block in blocks:
        x0, y0, x1, y1, text = block[:5]

        print(f"POSITION: ({x0:.1f}, {y0:.1f})")
        print(text.strip())
        print("-" * 50)

document.close()
