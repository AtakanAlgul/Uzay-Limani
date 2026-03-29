import os
import datetime
import math
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics

def clean_tr(text):
    if not isinstance(text, str): return str(text)
    replacements = {
        "Ö": "O", "ö": "o", "Ü": "U", "ü": "u", "Ş": "S", "ş": "s",
        "İ": "I", "ı": "i", "Ç": "C", "ç": "c", "Ğ": "G", "ğ": "g"
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text

def draw_background(canvas, doc):
    canvas.saveState()
    # Dark Mode Background
    canvas.setFillColor(colors.HexColor("#0B1120")) # Deep space blue
    canvas.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
    
    # Neon lines
    canvas.setStrokeColor(colors.HexColor("#06B6D4")) # Cyan
    canvas.setLineWidth(2)
    canvas.line(30, A4[1]-40, A4[0]-30, A4[1]-40) # Top line
    canvas.setStrokeColor(colors.HexColor("#334155"))
    canvas.setLineWidth(1)
    canvas.line(30, 60, A4[0]-30, 60) # Bottom line
    
    # Footer
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(colors.HexColor("#94A3B8"))
    canvas.drawString(30, 45, "ERROR 404 PROTOKOLU - OTONOM LOJISTIK RAPORLAMA SISTEMI")
    canvas.drawRightString(A4[0]-30, 45, f"TARIH: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}")
    canvas.restoreState()

def evaluate_risk(weather_code, wind, temp):
    w_str = "CLEAR"
    if weather_code in [95, 96, 99]: w_str = "THUNDERSTORM"
    elif weather_code >= 51 and weather_code <= 67: w_str = "RAIN"
    elif weather_code in [1, 2, 3]: w_str = "CLOUDY"
    
    risk_pct = 3.2 + (wind * 1.62)
    if w_str == "RAIN": risk_pct += 22.8
    elif w_str == "CLOUDY": risk_pct += 7.4
    elif w_str == "THUNDERSTORM": risk_pct += 78.5
    if temp < 8: risk_pct += (8 - temp) * 1.3
    elif temp > 35: risk_pct += (temp - 35) * 1.5
    
    return min(100.0, max(0.0, risk_pct)), w_str

def find_safest_window(raw_data, start_hour_offset):
    try:
        hourly = raw_data.get("hourly", {})
        times = hourly.get("time", [])
        w_codes = hourly.get("weathercode", [])
        winds = hourly.get("windspeed_10m", [])
        temps = hourly.get("temperature_2m", [])
        
        best_hour = None
        best_risk = 999.0
        
        # Sadece gelecek 72 saati kontrol et
        max_search = min(len(times), start_hour_offset + 72)
        
        for idx in range(start_hour_offset + 1, max_search):
            r, w = evaluate_risk(w_codes[idx], winds[idx], temps[idx])
            if r < best_risk:
                best_risk = r
                best_hour = idx
                if r < 10.0: # Cok dusuk risk bulursak dogrudan don
                    break
        
        if best_hour is not None:
            return best_hour, best_risk, winds[best_hour], temps[best_hour], w_codes[best_hour]
    except Exception as e:
        pass
    return None

def generate_mission_report(filename, rocket_name, loc_name, current_hour_offset, current_risk, raw_data):
    rocket_name = clean_tr(rocket_name)
    loc_name = clean_tr(loc_name)
    
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=60,
        bottomMargin=80
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Styles suitable for Neon Theme
    title_style = ParagraphStyle(
        name='NeonTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=colors.HexColor("#06B6D4"), # Cyan
        spaceAfter=20,
        alignment=1 # Center
    )
    
    sub_title_style = ParagraphStyle(
        name='NeonSub',
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=colors.HexColor("#F8FAFC"), # White
        spaceAfter=15,
        spaceBefore=15
    )
    
    normal_style = ParagraphStyle(
        name='NeonNormal',
        fontName='Helvetica',
        fontSize=11,
        textColor=colors.HexColor("#CBD5E1"), # Slate 300
        spaceAfter=8,
        leading=16
    )
    
    alert_style = ParagraphStyle(
        name='NeonAlert',
        fontName='Helvetica-Bold',
        fontSize=12,
        textColor=colors.HexColor("#F43F5E") if current_risk > 30 else colors.HexColor("#10B981"),
        spaceAfter=15
    )

    elements = []
    
    # Title
    elements.append(Paragraph("GOREV ANALIZ VE RISK RAPORU", title_style))
    
    # Mission Info
    elements.append(Paragraph("1. GOREV TANIMLAMASI", sub_title_style))
    t1_data = [
        ["Planlanan Firlatma Ussu", loc_name],
        ["Roket Sinifi", rocket_name],
        ["Simule Edilen Zaman", f"Su an + {current_hour_offset} Saat Sonrasi"]
    ]
    t1 = Table(t1_data, colWidths=[200, 300])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#1E293B")),
        ('TEXTCOLOR', (0,0), (0,-1), colors.HexColor("#94A3B8")),
        ('TEXTCOLOR', (1,0), (1,-1), colors.HexColor("#F8FAFC")),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#334155"))
    ]))
    elements.append(t1)
    
    # Risk Assessment
    elements.append(Paragraph("2. RISK DEGERLENDIRMESI", sub_title_style))
    
    risk_level = "DUSUK (GUVENLI)"
    reason = "Atmosfer sartlari ucus ve donanim uzerindeki termal-kinetik basinc sinirlari dahilinde."
    if current_risk > 75:
        risk_level = "KRITIK SEVIYE (IPTAL ONERILIR)"
        reason = "Yuksek hizda ruzgar veya firtina tespit edildi. Beklenen kuvvetli aerodinamik dengesizlik ve yikim olasiligi, guvenlik asim limiti olan yuzde 75'in uzerinde."
    elif current_risk > 30:
        risk_level = "ORTA (DIKKAT GEREKTIRIYOR)"
        reason = "Ruzgar hizi sinira yakin veya asiri hava kapaligi tespit edildi. Arac otonom manevralarda fazla efor ve yakit harcayabilir."
        
    elements.append(Paragraph(f"HESAPLANAN RISK ORANI: %{current_risk:.1f} - {risk_level}", alert_style))
    elements.append(Paragraph(f"DURUM BILDIRIMI: {clean_tr(reason)}", normal_style))
    
    # Alternative Window
    if raw_data:
        elements.append(Paragraph("3. ALTERNATIF UCUS PENCERESI HESAPLAMALARI", sub_title_style))
        if current_risk > 30:
            res = find_safest_window(raw_data, current_hour_offset)
            if res is not None:
                best_hour, best_risk, w_spd, temp, w_code = res
                _, w_str = evaluate_risk(w_code, w_spd, temp)
                
                p_text = (f"Sensor verileri incelenmistir. Ayni rotada, ayni lokasyon icin "
                          f"+{best_hour - current_hour_offset} saat sonra (toplam T+{best_hour} saat) ruzgar ve nem "
                          f"degerlerinin en stabil konuma gececegi modellenmistir.<br/>"
                          f"Onerilen Saatteki Risk: %{best_risk:.1f}<br/>"
                          f"Onerilen Ruzgar Hizi: {w_spd} km/h<br/>"
                          f"Onerilen Hava Durumu: {w_str}")
                
                elements.append(Paragraph(p_text.replace("<br/>", "<br/> "), normal_style))
                elements.append(Spacer(1, 10))
                elements.append(Paragraph("<font color='#F59E0B'>Sistem Tavsiyesi: Hazirlik asamasinda (Menu) gorev genisligini degistirip yeniden baslatiniz.</font>", normal_style))
            else:
                elements.append(Paragraph("Gelecek 72 saat icerisinde ayni lokasyonda guvenli bir ucus penceresi bulunamadi. Baska bir firlatma ussu secilmesi elzemdir.", normal_style))
        else:
            p_text = "Guncel ucus ayarlariniz olasi tum senaryolar arasinda en optimal hava sahasina denk gelmektedir. Sistemin herhangi bir revizyon onermesine gerek yoktur."
            elements.append(Paragraph(p_text, normal_style))
    else:
        elements.append(Paragraph("3. ALTERNATIF UCUS PENCERESI HESAPLAMALARI", sub_title_style))
        elements.append(Paragraph("Hava Durumu API'sindan kaynaklanan bir anlik kesinti veya baglanti hatasi tespit edildi. Gelecek saatlere iliskin detayli alternatif analiz raporu olusturulamadi.", normal_style))
            
    # Footer Note
    elements.append(Spacer(1, 30))
    elements.append(Paragraph("Bu dokuman ERROR 404 Otonom Protokolu tarafindan makine zamaninda anlik uretilmistir. Resmi belgeler kategorisindedir.", normal_style))

    doc.build(elements, onFirstPage=draw_background, onLaterPages=draw_background)
    return True

if __name__ == "__main__":
    generate_mission_report("Test_Raporu.pdf", "Agir Yuk", "Istasyon Bazi", 0, 80.5, None)
