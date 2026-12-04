import fitz

from pathlib import Path

from app.rag.document_processor import extract_text


def test_extract_text_from_txt(tmp_path):
	test_file = tmp_path / "sample.txt"
	test_file.write_text(
		"Annual leave entitlement is 20 days.",
		encoding="utf-8",
	)

	extracted_text = extract_text(test_file)

	assert "Annual leave entitlement is 20 days." in extracted_text


def test_unsupported_file_format(tmp_path):
	test_file = tmp_path / "sample.xlsx"
	test_file.write_text("Sample content", encoding="utf-8")

	try:
		extract_text(test_file)
		assert False, "Expected ValueError was not raised"
	except ValueError as error:
		assert str(error) == "Unsupported document format"

def test_extract_text_from_pdf(tmp_path):

    # Create a temporary PDF
    pdf_file = tmp_path / "sample.pdf"

    pdf_document = fitz.open()

    # Add first page
    page_one = pdf_document.new_page()
    page_one.insert_text(
        (72, 72),
        "Annual leave entitlement is 20 days."
    )

    # Add second page
    page_two = pdf_document.new_page()
    page_two.insert_text(
        (72, 72),
        "Travel reimbursement limit is 25000 rupees."
    )

    # Save and close the PDF
    pdf_document.save(pdf_file)
    pdf_document.close()

    # Extract text from the PDF
    extracted_text = extract_text(pdf_file)

    # Verify text from both pages
    assert "Annual leave entitlement is 20 days." in extracted_text
    assert "Travel reimbursement limit is 25000 rupees." in extracted_text