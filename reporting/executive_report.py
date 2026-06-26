
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
from reportlab.lib.styles import getSampleStyleSheet

def build_report(path,kpis):
    s=getSampleStyleSheet()
    elems=[]
    elems.append(Paragraph("Enterprise Demand Forecast Report",s["Heading1"]))
    elems.append(Spacer(1,12))
    elems.append(Paragraph(f"Total Forecast: {round(kpis['total_forecast'],2)}",s["Normal"]))
    elems.append(Spacer(1,12))
    elems.append(Paragraph("Forecast by Store:",s["Heading2"]))
    for k,v in kpis["store_split"].items():
        elems.append(Paragraph(f"{k}: {round(v,2)}",s["Normal"]))
    doc=SimpleDocTemplate(path)
    doc.build(elems)
