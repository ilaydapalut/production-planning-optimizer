"""Generate a downloadable executive summary as PDF bytes."""
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def executive_pdf(plan, resources, optimum, baseline, scenario, sensitivity):
    stream = BytesIO()
    styles = getSampleStyleSheet()
    story = [Paragraph("Production Planning | Executive Report", styles["Title"]),
             Paragraph("Single-period integer optimization. Values are based on the supplied inputs; the default dataset is synthetic.", styles["BodyText"]),
             Spacer(1, 12),
             Paragraph(f"Optimal contribution profit: TRY {optimum:,.2f}", styles["Heading2"]),
             Paragraph(f"Reference profit: TRY {baseline:,.2f} | Difference: TRY {optimum-baseline:,.2f}", styles["BodyText"])]
    def section(title, frame):
        story.extend([Spacer(1, 12), Paragraph(title, styles["Heading2"])])
        def cell(value):
            if isinstance(value, float):
                value = f"{value:,.2f}"
            return Paragraph(escape(str(value)), styles["BodyText"])
        rows = [[cell(c) for c in frame.columns]] + [[cell(v) for v in row] for row in frame.itertuples(index=False, name=None)]
        table = Table(rows, colWidths=[480/len(frame.columns)]*len(frame.columns), repeatRows=1)
        table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dbeafe")),("VALIGN",(0,0),(-1,-1),"TOP"),("GRID",(0,0),(-1,-1),0.25,colors.lightgrey)]))
        story.append(table)
    section("Production plan", plan)
    section("Resource utilization", resources)
    section("Scenario analysis", scenario)
    section("Capacity sensitivity", sensitivity)
    story.extend([Spacer(1,12), Paragraph("Sensitivity values are finite MILP re-solves, not shadow prices. No sequencing, setup, inventory or uncertainty model is included.", styles["BodyText"])])
    SimpleDocTemplate(stream, pagesize=A4, leftMargin=36, rightMargin=36).build(story)
    return stream.getvalue()
