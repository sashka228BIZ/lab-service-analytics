import csv
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

ROOT=Path(__file__).parent/"results"

def read(name):
    with (ROOT/name).open(encoding="utf-8-sig",newline="") as src:
        return list(csv.DictReader(src))

def main():
    paths=[Path("C:/Windows/Fonts/arial.ttf"),Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    font=next((p for p in paths if p.exists()),None)
    if font is None:
        from matplotlib.font_manager import findfont
        font=findfont("DejaVu Sans")
    pdfmetrics.registerFont(TTFont("Course",str(font)))
    styles=getSampleStyleSheet()
    for style in styles.byName.values():style.fontName="Course"
    styles["BodyText"].leading=15
    story=[]
    def paragraph(s,style="BodyText"):
        story.extend([Paragraph(escape(s),styles[style]),Spacer(1,5)])
    def quality(rows):
        body=[["Метод","Accuracy","Precision","Recall","F1"]]
        for r in rows: body.append([r[""],*[f"{float(r[k]):.3f}" for k in ("accuracy","precision","recall","f1")]])
        t=Table(body,colWidths=[40*mm,28*mm,28*mm,28*mm,28*mm],hAlign="LEFT")
        t.setStyle(TableStyle([("FONTNAME",(0,0),(-1,-1),"Course"),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dce8f1")),("LINEBELOW",(0,0),(-1,-1),.3,colors.lightgrey),("ALIGN",(1,0),(-1,-1),"CENTER"),("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
        story.extend([t,Spacer(1,6)])
    paragraph("Оценка риска и прогнозирование","Title")
    paragraph("Практические работы № 1–3 · синтетические данные")
    credit=read("credit/metrics.csv")
    paragraph("1. Кредитный риск клиента","Heading2")
    paragraph("500 наблюдений, 100 клиентов в стратифицированной тестовой выборке. Риск размечен по сочетанию дохода, числа кредитов и просрочек.")
    quality(credit)
    paragraph("На тестовой выборке наибольшая F1 у метода «"+max(credit,key=lambda r:float(r["f1"]))[""]+"». Нечёткие правила удобно объяснять клиенту, но в этой реализации они учитывают два признака, тогда как число кредитов также влияет на целевую метку.")
    row=read("capacity/forecast.csv")[0]
    paragraph("2. Загрузка производственных мощностей","Heading2")
    paragraph(f"История содержит 96 месяцев. Первые 76 месяцев использованы для обучения, последние 20 — для проверки. MAE {float(row['MAE']):.2f} п.п., RMSE {float(row['RMSE']):.2f} п.п. После проверки модель переобучена на истории и дала прогноз {float(row['forecast']):.2f}% на следующий месяц.")
    paragraph("Интерпретация: "+row["category"]+". Решение: "+row["recommendation"]+".")
    churn=read("churn/metrics.csv")
    paragraph("3. Вероятность оттока клиента","Heading2")
    paragraph("1800 клиентов. Числовые признаки заполнены и масштабированы, тариф и канал представлены индикаторами. Обе сети проверены на одних и тех же 360 клиентах.")
    quality(churn)
    best=max(churn,key=lambda r:float(r["validation_f1"]))
    paragraph(f"По F1 на внутренней проверке выбрана {best['']} ({float(best['validation_f1']):.3f}). На независимом тесте выше F1 у {max(churn,key=lambda r:float(r['f1']))['']}. Различие между выборками учитывается при оценке пользы экспертного признака. Файл best.joblib содержит вариант, выбранный до просмотра тестовых результатов.")
    SimpleDocTemplate(str(ROOT/"lessons_report.pdf"),leftMargin=19*mm,rightMargin=19*mm,topMargin=15*mm,bottomMargin=15*mm).build(story)

if __name__=="__main__":main()
