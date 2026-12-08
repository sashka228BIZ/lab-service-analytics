from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,PageBreak
from xml.sax.saxutils import escape

def export(out):
    candidates=[Path("C:/Windows/Fonts/arial.ttf"),Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    font=next((p for p in candidates if p.exists()),None)
    if font is None:
        from matplotlib import font_manager
        font=font_manager.findfont("DejaVu Sans")
    pdfmetrics.registerFont(TTFont("WorkshopBody",str(font)))
    styles=getSampleStyleSheet()
    for s in styles.byName.values(): s.fontName="WorkshopBody"
    styles["BodyText"].leading=15
    doc=SimpleDocTemplate(str(out/"production_report.pdf"),topMargin=15*mm,bottomMargin=15*mm,leftMargin=19*mm,rightMargin=19*mm)
    flow=[]
    for line in (out/"report.md").read_text(encoding="utf8").splitlines():
        if line.startswith("# "): flow.append(Paragraph(escape(line[2:]),styles["Title"]))
        elif line.startswith("## "): flow.append(Paragraph(escape(line[3:]),styles["Heading2"]))
        elif line: flow.append(Paragraph(escape(line),styles["BodyText"]))
        else: flow.append(Spacer(1,4))
    for title,filename in [("Сравнение методов","methods.png"),("Функции принадлежности","memberships.png"),("База правил","rules.png")]:
        flow.extend([PageBreak(),Paragraph(title,styles["Heading1"]),Spacer(1,6),Image(str(out/filename),width=165*mm,height=214*mm,kind="proportional")])
    doc.build(flow)

if __name__=="__main__":
    export(Path(__file__).parent/"results")
