import json
from pathlib import Path
import joblib
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,PageBreak
from engine import OUT,RULES

def export():
    from matplotlib import font_manager
    pdfmetrics.registerFont(TTFont("Body",font_manager.findfont("DejaVu Sans")))
    styles=getSampleStyleSheet()
    for s in styles.byName.values(): s.fontName="Body"
    doc=SimpleDocTemplate(str(OUT/"investment_report.pdf"))
    story=[]
    def line(s,style="BodyText"):
        story.append(Paragraph(s,styles[style])); story.append(Spacer(1,5))
    data=pd.read_csv(OUT/"data_clean.csv"); metrics=pd.read_csv(OUT/"model_comparison.csv")
    pred=pd.read_csv(OUT/"predictions.csv",index_col=0)
    rules=pd.DataFrame([dict(id=f"R{i:02}",group=g,operation=op,terms=str(terms),score=v) for i,(g,op,terms,v) in enumerate(RULES,1)])
    actions=["Рассмотреть в обычном порядке","Запросить уточнение финансовой модели","Вынести на дополнительную экспертизу"]
    rec=pred[["predicted"]].assign(recommendation=pred.predicted.map(dict(enumerate(actions))))
    with pd.ExcelWriter(OUT/"investment_report.xlsx",engine="openpyxl") as writer:
        for name,frame in [("Data",data),("Rules",rules),("Metrics",metrics),("Predictions",pred.reset_index()),("Recommendations",rec.reset_index())]:
            frame.to_excel(writer,sheet_name=name,index=False)
            sh=writer.sheets[name]; sh.freeze_panes="B2"; sh.auto_filter.ref=sh.dimensions
            for col in sh.columns: sh.column_dimensions[col[0].column_letter].width=min(60,max(len(str(c.value)) for c in col)+2)
    best=joblib.load(OUT/"best.joblib")
    line("Оценка риска инвестиционных проектов","Title")
    line("Учебный аналитический отчёт для инвестиционного комитета")
    line(f"Исследовано {len(data)} синтетических проектов. Доли классов: "+str(data.risk_class.value_counts(normalize=True).round(3).to_dict()))
    line("Данные разделены 80/20 со стратификацией. Медианы и границы IQR при кросс-валидации рассчитывались внутри обучающих фолдов.")
    line("База экспертных правил","Heading2")
    for r in rules.itertuples(): line(f"{r.id} · {r.group}: {r.operation} {r.terms} → {r.score}")
    story.append(PageBreak()); line("Модели и ожидаемые потери","Heading1")
    line("Строки матрицы стоимости — истинный класс, столбцы — решение. Для низкого: 0,1,1. Для среднего: 1,0,1. Для высокого: 5,5,0.")
    for r in metrics.itertuples(): line(f"{r.model}: F1-macro {r.f1_macro:.3f}, ROC-AUC {r.roc_auc_ovr:.3f}, средние тестовые потери {r.test_loss:.3f}.")
    line(f"Выбрана {best['name']}, порог высокого риска {best['threshold']:.3f}. Критерий — минимум потерь на вневыборочных прогнозах обучения.")
    case=json.loads((OUT/"scenario.json").read_text(encoding="utf8"))
    line(f"Сценарий изменения окупаемости с {case['original']['payback_period']:.2f} до {case['changed']['payback_period']:.2f} лет: риск {case['before']['fuzzy_risk']:.2f} → {case['after']['fuzzy_risk']:.2f}; класс {case['before']['class']} → {case['after']['class']}.")
    sim=pd.read_csv(OUT/"monte_carlo.csv"); line(f"При 500 возмущениях стандартное отклонение нечёткого риска составило {sim.fuzzy_risk.std():.2f} балла.")
    line("Вывод. Повторную экспертизу назначаем с учётом высокой стоимости пропуска опасного проекта. Оценка качества относится к синтетическим данным.")
    for name in ["classes","surface","shap_summary","shap_waterfall","shap_classes"]:
        story.extend([PageBreak(),Image(str(OUT/(name+".png")),width=440,height=330,kind="proportional")])
    doc.build(story)

if __name__=="__main__": export()
