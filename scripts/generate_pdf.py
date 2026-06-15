import os
from pathlib import Path
from fpdf import FPDF

class PDFReport(FPDF):
    def header(self):
        # Arial bold 15
        self.set_font('helvetica', 'B', 15)
        # Move to the right
        self.cell(80)
        # Title
        self.cell(30, 10, 'Bluestock MF Capstone - Final Report', 0, 0, 'C')
        # Line break
        self.ln(20)

    def footer(self):
        # Position at 1.5 cm from bottom
        self.set_y(-15)
        # Arial italic 8
        self.set_font('helvetica', 'I', 8)
        # Page number
        self.cell(0, 10, 'Page ' + str(self.page_no()) + '/{nb}', 0, 0, 'C')

def create_pdf():
    pdf = PDFReport()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Title Page / Executive Summary
    pdf.add_page()
    pdf.set_font("helvetica", 'B', 24)
    pdf.cell(0, 20, "Mutual Fund Data Pipeline & Analytics", 0, 1, 'C')
    pdf.set_font("helvetica", '', 14)
    pdf.cell(0, 10, "Capstone Project Final Report", 0, 1, 'C')
    pdf.ln(20)
    
    pdf.set_font("helvetica", 'B', 16)
    pdf.cell(0, 10, "Executive Summary", 0, 1, 'L')
    pdf.set_font("helvetica", '', 12)
    summary_text = (
        "This report details the findings from the Mutual Fund Analytics project. "
        "An end-to-end ETL pipeline was engineered to ingest, clean, and warehouse "
        "over 100,000+ data points across NAV history, AUM, transactions, and performance metrics "
        "into a SQLite Star Schema. Advanced analytics including CAGR, Sharpe, Sortino, VaR (95%), "
        "and Cohort analysis were successfully computed.\n\n"
        "Key Findings:\n"
        "- Total Industry Folios grew exponentially, nearly doubling from 13.26 Cr in 2022 to 26.12 Cr by 2025.\n"
        "- The 'Equity - Small Cap' category witnessed the strongest CAGR over the trailing 3-year period.\n"
        "- SIP contributions demonstrated secular growth, especially in T30 cities among investors aged 25-35.\n"
        "- The interactive Streamlit dashboard effectively serves as a centralized Command Center for portfolio insights."
    )
    pdf.multi_cell(0, 8, summary_text)
    
    # Charts Section
    base_dir = Path(__file__).resolve().parent.parent
    charts_dir = base_dir / "reports" / "charts"
    
    if charts_dir.exists():
        for filename in sorted(os.listdir(charts_dir)):
            if filename.endswith(".png"):
                pdf.add_page()
                pdf.set_font("helvetica", 'B', 16)
                # Format title nicely
                title = filename.replace(".png", "").replace("_", " ").title()
                pdf.cell(0, 10, title, 0, 1, 'C')
                pdf.ln(10)
                
                img_path = str(charts_dir / filename)
                # Place image and scale to page width (190mm usable width)
                pdf.image(img_path, x=10, w=190)
                
    # Save the output
    out_dir = base_dir.parent / "Bluestock_Submission" / "PPT_Slides"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "Final_Report.pdf"
    
    pdf.output(str(out_path))
    print(f"PDF successfully generated at: {out_path}")

if __name__ == "__main__":
    create_pdf()
