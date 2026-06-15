"""
Generates the 12-slide Bluestock MF Capstone Presentation.
Uses python-pptx to insert text and generated charts.
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pathlib import Path
import os

def create_presentation():
    prs = Presentation()
    base_dir = Path(__file__).resolve().parent.parent
    charts_dir = base_dir / "reports" / "charts"
    
    # 1. Title Slide (Layout 0)
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = "Bluestock MF Capstone"
    subtitle.text = "Data Analytics & Business Intelligence\nPrepared by Capstone Agent"

    # 2. Problem & Objective (Layout 1)
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Problem & Objective"
    content = slide.shapes.placeholders[1].text_frame
    content.text = "Objective: Design a comprehensive Mutual Fund Analytics platform."
    p = content.add_paragraph()
    p.text = "• Parse 100k+ data points (AUM, NAV, Transactions)."
    p = content.add_paragraph()
    p.text = "• Architect an automated ETL Pipeline & SQLite Star Schema."
    p = content.add_paragraph()
    p.text = "• Compute Advanced Financial Metrics (Sharpe, Alpha, VaR)."
    p = content.add_paragraph()
    p.text = "• Deliver a premium interactive Streamlit Dashboard."

    # 3. Data Sources
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Data Sources"
    content = slide.shapes.placeholders[1].text_frame
    content.text = "10 Raw CSVs combined for holistic analysis:"
    p = content.add_paragraph()
    p.text = "• Historical NAVs & Scheme Performance"
    p = content.add_paragraph()
    p.text = "• AMC AUM Data & Industry Folio Growth"
    p = content.add_paragraph()
    p.text = "• Synthetic Investor Transactions (SIP & Lumpsum)"
    p = content.add_paragraph()
    p.text = "• Benchmark Indices (NIFTY 50, NIFTY 100)"

    # 4. Architecture
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "ETL Architecture"
    content = slide.shapes.placeholders[1].text_frame
    content.text = "Extraction & Transformation:"
    p = content.add_paragraph()
    p.text = "• Interpolation of missing NAVs via forward-filling."
    p = content.add_paragraph()
    p.text = "• ISO 8601 Date Standardization."
    p = content.add_paragraph()
    p.text = "Data Warehouse Model (Star Schema):"
    p = content.add_paragraph()
    p.text = "• Fact Tables: fact_nav, fact_transactions, fact_aum, fact_performance"
    p = content.add_paragraph()
    p.text = "• Dimension Tables: dim_fund, dim_date"

    def add_chart_slide(title_text, chart_name):
        slide = prs.slides.add_slide(prs.slide_layouts[5]) # Title only
        title = slide.shapes.title
        title.text = title_text
        chart_path = charts_dir / chart_name
        if chart_path.exists():
            slide.shapes.add_picture(str(chart_path), Inches(1), Inches(2), width=Inches(8))
        else:
            txBox = slide.shapes.add_textbox(Inches(2), Inches(3), Inches(5), Inches(1))
            txBox.text_frame.text = f"[Chart {chart_name} Missing]"

    # 5. EDA Highlights (x2)
    add_chart_slide("EDA Highlights: Folio Growth", "folio_growth.png")
    add_chart_slide("EDA Highlights: SIP Demographics", "age_distribution.png")

    # 7. Performance Metrics (x2)
    add_chart_slide("Performance: 90-Day Rolling Sharpe", "rolling_sharpe.png")
    add_chart_slide("Performance: Benchmark Comparison", "benchmark_comparison.png")

    # 9. Dashboard Screenshots / Representations (x2)
    add_chart_slide("Dashboard Analytics: AUM Breakdown", "sector_donut.png")
    add_chart_slide("Dashboard Analytics: SIP Trends", "sip_trend.png")

    # 11. Key Findings
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Key Findings"
    content = slide.shapes.placeholders[1].text_frame
    content.text = "Major Analytical Insights:"
    p = content.add_paragraph()
    p.text = "• SIPs exhibit robust secular growth, predominantly driven by the 25-35 demographic."
    p = content.add_paragraph()
    p.text = "• Small Cap & Mid Cap funds drastically outperformed Large Caps over the trailing 3-year window."
    p = content.add_paragraph()
    p.text = "• The 0-100 Scorecard successfully penalizes funds with outsized Maximum Drawdowns and High Expense Ratios."

    # 12. Thank You
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    title.text = "Thank You!"
    subtitle = slide.placeholders[1]
    subtitle.text = "Q&A\n\nProject Code & Dashboard live on GitHub."
    
    # Save Presentation
    out_dir = base_dir.parent / "Bluestock_Submission" / "PPT_Slides"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "Bluestock_MF_Presentation.pptx"
    prs.save(str(out_path))
    print(f"Presentation generated at {out_path}")

if __name__ == "__main__":
    create_presentation()
