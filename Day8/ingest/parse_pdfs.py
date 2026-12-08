
from pathlib import Path
import pymupdf

PDF_DIR = Path("data/pdfs")



def parse_pdf(pdf_path):
    doc = pymupdf.open(pdf_path)
    pages = []

    for page_num, page in enumerate(doc, start=1):
        text = page.get_text().strip()

        tables = []
        finder = page.find_tables()

        for table in finder.tables:
            rows = table.extract()

            formatted_rows = []

            for row in rows:
                cells = [
                    str(cell).strip() if cell is not None else ""
                    for cell in row
                ]

                formatted_rows.append(" | ".join(cells))

            tables.append("\n".join(formatted_rows))

        if text or tables:
            pages.append({
                "source": pdf_path.name,
                "page": page_num,
                "text": text,
                "tables": tables,
            })

    doc.close()
    return pages



def main():
    all_pages = []

    for pdf_path in PDF_DIR.glob("*.pdf"):
        pages = parse_pdf(pdf_path)
        all_pages.extend(pages)

        print(f"{pdf_path.name}: {len(pages)} pages extracted")

    print(f"\nTotal extracted pages: {len(all_pages)}")

    sample = next(
        page for page in all_pages
        if page["source"] == "Examination_Manual_02-11-2026.pdf"
        and page["page"] == 37
    )

    print("\nNormal text preview:")
    print(sample["text"][:1000])

    print("\nExtracted tables:")

    for table_num, table in enumerate(sample["tables"], start=1):
        print(f"\nTable {table_num}:")
        print(table[:1500])


if __name__ == "__main__":
    main(   )
