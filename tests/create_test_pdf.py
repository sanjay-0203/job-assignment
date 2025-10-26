from fpdf import FPDF
import os

def text_to_pdf(text_file, pdf_file):
    # Create PDF object
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', size=12)
    
    # Read text file
    with open(text_file, 'r') as file:
        for line in file:
            pdf.cell(0, 10, txt=line.strip(), ln=True)
    
    # Save PDF
    pdf.output(pdf_file)

if __name__ == '__main__':
    text_file = 'tests/data/test_nda.txt'
    pdf_file = 'tests/data/test_nda.pdf'
    text_to_pdf(text_file, pdf_file)
    print(f"Created {pdf_file}")