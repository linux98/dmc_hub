# -*- coding: utf-8 -*-
"""
Script to build the comprehensive DOCX User Manual for DMC Hub (สพม.สกลนคร)
"""

import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_manual():
    doc = Document()

    # Configure Margins (A4 Standard: 1 inch / 2.54 cm)
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        
        # Add Header & Footer
        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("คู่มือการใช้งานระบบ DMC Hub | สพม.สกลนคร")
        hrun.font.name = "Sarabun"
        hrun.font.size = Pt(8.5)
        hrun.font.color.rgb = RGBColor(148, 163, 184)
        
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        frun = fp.add_run("สำนักงานเขตพื้นที่การศึกษามัธยมศึกษาสกลนคร • ข้อมูลสถิติ 5 รอบเวลา (2568 - 2569)")
        frun.font.name = "Sarabun"
        frun.font.size = Pt(8.5)
        frun.font.color.rgb = RGBColor(148, 163, 184)

    # Styles Setup
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Sarabun'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(30, 41, 59)
    normal_style.paragraph_format.line_spacing = 1.25
    normal_style.paragraph_format.space_after = Pt(6)

    def set_cell_background(cell, hex_color):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
        tcPr.append(shd)

    def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
        tcPr.append(tcMar)

    def add_callout(text, box_type="NOTE", title=""):
        colors = {
            "NOTE": {"border": "1E40AF", "bg": "EFF6FF", "icon": "[ข้อมูลสำคัญ]", "title_color": RGBColor(30, 64, 175)},
            "TIP": {"border": "059669", "bg": "ECFDF5", "icon": "[ข้อแนะนำเชิงนโยบาย]", "title_color": RGBColor(5, 150, 105)},
            "IMPORTANT": {"border": "D97706", "bg": "FFFBEB", "icon": "[จุดเน้นการปฏิบัติงาน]", "title_color": RGBColor(217, 119, 6)},
            "CAUTION": {"border": "DC2626", "bg": "FEF2F2", "icon": "[ข้อควรระวัง / กฎเหล็ก]", "title_color": RGBColor(220, 38, 38)}
        }
        cfg = colors.get(box_type, colors["NOTE"])
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        cell = tbl.cell(0, 0)
        cell.width = Inches(6.27)
        set_cell_background(cell, cfg["bg"])
        set_cell_margins(cell, top=140, bottom=140, left=180, right=160)

        tcPr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(f'''
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="none"/>
                <w:left w:val="single" w:sz="36" w:space="0" w:color="{cfg['border']}"/>
                <w:bottom w:val="none"/>
                <w:right w:val="none"/>
            </w:tcBorders>
        ''')
        tcPr.append(borders)

        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.2

        r_title = p.add_run(f"{cfg['icon']} {title}\n" if title else f"{cfg['icon']}\n")
        r_title.bold = True
        r_title.font.name = "Sarabun"
        r_title.font.size = Pt(10.5)
        r_title.font.color.rgb = cfg["title_color"]

        r_text = p.add_run(text)
        r_text.font.name = "Sarabun"
        r_text.font.size = Pt(10)
        r_text.font.color.rgb = RGBColor(51, 65, 85)

        p_spacer = doc.add_paragraph()
        p_spacer.paragraph_format.space_before = Pt(0)
        p_spacer.paragraph_format.space_after = Pt(4)

    def add_h1(text):
        h = doc.add_heading(text, level=1)
        h.paragraph_format.space_before = Pt(18)
        h.paragraph_format.space_after = Pt(8)
        h.paragraph_format.keep_with_next = True
        for r in h.runs:
            r.font.name = "Google Sans"
            r.font.size = Pt(18)
            r.font.bold = True
            r.font.color.rgb = RGBColor(30, 58, 138)
        return h

    def add_h2(text):
        h = doc.add_heading(text, level=2)
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
        for r in h.runs:
            r.font.name = "Google Sans"
            r.font.size = Pt(14)
            r.font.bold = True
            r.font.color.rgb = RGBColor(15, 23, 42)
        return h

    def add_h3(text):
        h = doc.add_heading(text, level=3)
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        for r in h.runs:
            r.font.name = "Google Sans"
            r.font.size = Pt(12)
            r.font.bold = True
            r.font.color.rgb = RGBColor(180, 83, 9)
        return h

    def add_img(img_name, caption, width_in=6.2):
        if os.path.exists(img_name):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(6)
            p_img.paragraph_format.space_after = Pt(2)
            p_img.paragraph_format.keep_with_next = True
            run = p_img.add_run()
            run.add_picture(img_name, width=Inches(width_in))
            
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_before = Pt(2)
            p_cap.paragraph_format.space_after = Pt(8)
            rcap = p_cap.add_run(f"รูปที่: {caption}")
            rcap.font.name = "Sarabun"
            rcap.font.size = Pt(9.5)
            rcap.font.italic = True
            rcap.font.color.rgb = RGBColor(100, 116, 139)

    # -------------------------------------------------------------
    # COVER PAGE
    # -------------------------------------------------------------
    p_pre = doc.add_paragraph()
    p_pre.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_pre.paragraph_format.space_before = Pt(30)
    p_pre.paragraph_format.space_after = Pt(12)
    
    if os.path.exists("dmc_hub_banner_1024x341.png"):
        p_pre.add_run().add_picture("dmc_hub_banner_1024x341.png", width=Inches(6.2))
        
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(16)
    p_title.paragraph_format.space_after = Pt(4)
    r1 = p_title.add_run("คู่มือการใช้งานระบบสารสนเทศเพื่อการตัดสินใจเชิงนโยบาย")
    r1.font.name = "Google Sans"
    r1.font.size = Pt(22)
    r1.font.bold = True
    r1.font.color.rgb = RGBColor(30, 58, 138)
    
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(14)
    r2 = p_sub.add_run("DMC Hub : ศูนย์สารสนเทศและวิเคราะห์สถิตินักเรียน 5 รอบเวลา (2568 - 2569)\nเจาะลึก 45 โรงเรียนมัธยมศึกษาในสังกัด สพม.สกลนคร")
    r2.font.name = "Sarabun"
    r2.font.size = Pt(14)
    r2.font.bold = True
    r2.font.color.rgb = RGBColor(71, 85, 105)

    p_badge = doc.add_paragraph()
    p_badge.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_badge.paragraph_format.space_after = Pt(36)
    r_badge = p_badge.add_run("ฉบับสมบูรณ์ที่สุด (Comprehensive Official Manual) • ปรับปรุงปีการศึกษา 2569 - 2570")
    r_badge.font.name = "Sarabun"
    r_badge.font.size = Pt(11)
    r_badge.font.bold = True
    r_badge.font.color.rgb = RGBColor(180, 83, 9)

    # Metadata Box on Cover
    cov_meta = [
        ("หน่วยงานผู้รับผิดชอบ:", "สำนักงานเขตพื้นที่การศึกษามัธยมศึกษาสกลนคร (สพม.สกลนคร)"),
        ("เวอร์ชัน & มาตรฐาน:", "v2.4 (25 บทฉบับสมบูรณ์ • Competition & International Standard)"),
        ("ฐานข้อมูลอ้างอิง:", "ข้อมูลสถิตินักเรียนรายบุคคล (DMC) 5 รอบเวลา (10 มิ.ย. 68 - 10 พ.ย. 69)"),
        ("ขอบเขตสถานศึกษา:", "45 โรงเรียนมัธยมศึกษา ครอบคลุม 8 สหวิทยาเขต 18 อำเภอ"),
        ("ระบบยืนยันตัวตน (RBAC):", "Supabase Auth (Email/Password JWT) และ Executive PIN 6547"),
        ("ระบบออนไลน์ทางการ:", "https://linux98.github.io/dmc_hub/")
    ]
    tbl_cov = doc.add_table(rows=len(cov_meta), cols=2)
    tbl_cov.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_cov.autofit = False
    for i, (k, v) in enumerate(cov_meta):
        c0 = tbl_cov.cell(i, 0)
        c1 = tbl_cov.cell(i, 1)
        c0.width = Inches(2.2)
        c1.width = Inches(4.0)
        set_cell_background(c0, "F8FAFC")
        set_cell_background(c1, "F8FAFC")
        set_cell_margins(c0, top=60, bottom=60, left=100, right=100)
        set_cell_margins(c1, top=60, bottom=60, left=100, right=100)
        
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r_k = p0.add_run(k)
        r_k.font.name = "Sarabun"
        r_k.font.size = Pt(9.5)
        r_k.font.bold = True
        r_k.font.color.rgb = RGBColor(71, 85, 105)
        
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        r_v = p1.add_run(v)
        r_v.font.name = "Sarabun"
        r_v.font.size = Pt(9.5)
        r_v.font.color.rgb = RGBColor(15, 23, 42)
        if "6547" in v:
            r_v.font.bold = True
            r_v.font.color.rgb = RGBColor(180, 83, 9)

    doc.add_page_break()

    # -------------------------------------------------------------
    # TABLE OF CONTENTS SUMMARY
    # -------------------------------------------------------------
    add_h1("สารบัญเล่มคู่มือการใช้งาน (Table of Contents)")
    toc_items = [
        ("บทที่ 1: วิสัยทัศน์ สถาปัตยกรรมระบบ และกฎเหล็กเชิงนโยบาย", "กรอบยุทธศาสตร์, ฐานข้อมูล 5 รอบเวลา, เกณฑ์ขนาดสถานศึกษา สพฐ., พิกัดดาวเทียม GIS"),
        ("บทที่ 2: สถาปัตยกรรมการนำทางและแผงคำสั่งด่วน", "โครงสร้างเมนู, การย่อ-ขยาย Sidebar, แผงคำสั่งอัจฉริยะ Command Palette (Ctrl+K)"),
        ("บทที่ 3: แดชบอร์ดภาพรวมและสถิติพื้นฐาน (Executive Overview)", "4 KPI หลัก, กราฟแนวโน้ม 5 รอบเวลา, Top 5 เติบโต/ลดลง, ตาราง 45 สถานศึกษา"),
        ("บทที่ 4: บทสรุปผู้บริหารและแบบจำลองนโยบาย 4 ทิศทาง", "Executive Policy Brief, Policy Simulation Sandbox 4 ทิศทางประชากร"),
        ("บทที่ 5: สถิตินักเรียนและห้องเรียนรายระดับชั้น", "สถิติรายชั้น ม.1 - ม.6, ความหนาแน่น นร./ห้อง, Class Size Efficiency (<15 และ >40 คน/ห้อง)"),
        ("บทที่ 6: มิติเชิงพื้นที่ 8 สหวิทยาเขต และ 18 อำเภอ", "การกระจายตัวของนักเรียนตามสหวิทยาเขตและอำเภอที่ตั้ง, กราฟสัดส่วนประชากร"),
        ("บทที่ 7: ระบบวิเคราะห์เปรียบเทียบคู่สถานศึกษา (H2H Dossier)", "Quick Presets, ตารางประชัน 8 มิติ, ระยะทาง GIS Haversine, กราฟเปรียบเทียบ ม.1-ม.6, ส่งออก Excel"),
        ("บทที่ 8: ระบบเฝ้าระวังความเสี่ยง Zero Dropout และอัตราคงอยู่", "นิยาม Retention Rate, การคัดกรองความเสี่ยง 3 ระดับ, แนวทางปฏิบัติการเชิงรุก"),
        ("บทที่ 9: ศูนย์ภูมิสารสนเทศอัจฉริยะ 45 สถานศึกษา (GIS Spatial)", "แผนที่ Interactive Leaflet.js, รัศมี 5/10 กม., เครือข่าย ร.ร.เล็ก & ทุน CCT, School Dossier Popup"),
        ("บทที่ 10: ระบบวางแผนเส้นทางตรวจเยี่ยมโรงเรียนอัจฉริยะ (Route Planner)", "การเลือกสถานศึกษา, คำนวณเส้นทางและเวลาเดินทาง, ลิงก์นำทาง Google Maps Navigation"),
        ("บทที่ 11: แบบจำลองการพยากรณ์ประชากรนักเรียนปี 2570", "วิธีวิทยา Cohort-Component, 3 สถานการณ์จำลอง (ฐานปกติ, ขยายตัว, ชะลอตัว)"),
        ("บทที่ 12: ระบบประมาณการจัดสรรงบประมาณ 15 ปี เรียนฟรี & CCT", "3 กลุ่มงบประมาณ, สไลเดอร์นโยบาย, แบบจำลองผลกระทบงบปี 2570 & แจ้งเตือนเปลี่ยนขนาด สพฐ."),
        ("บทที่ 13: เรดาร์เตือนภัย 4 มิติ และระบบติดตามนักเรียนตามรุ่น", "Early Warning Radar 4 ด้าน, Cohort Tracking, ตารางเปลี่ยนผ่าน ม.3 → ม.4 (Transition Matrix)"),
        ("บทที่ 14: ดัชนีสุขภาวะสถานศึกษา 45 โรงเรียน (School Health Index)", "เกณฑ์ประเมิน 100 คะแนนเต็ม 5 มิติ, ระบบเกรดสถานศึกษา (A+, A, B, C), เรดาร์ชาร์ต"),
        ("บทที่ 15: ระบบร่างสุนทรพจน์ผู้บริหารอัตโนมัติ (Speech Synthesizer (Admin))", "การยืนยันรหัสผ่าน SHA-256, 4 รูปแบบสุนทรพจน์ทางการ, คัดลอกและพิมพ์"),
        ("บทที่ 16: ผู้ช่วยอัจฉริยะ ผอ.เขต (AI Executive Policy Copilot (Admin))", "การยืนยันรหัสผ่าน SHA-256, โหมด Smart Offline Engine vs Gemini AI, หน้าต่างโต้ตอบ"),
        ("บทที่ 17: ข้อมูลเจาะลึกรายสถานศึกษา (Official School Dossier)", "หน้าต่างป็อปอัป Dossier, สถิติ 5 รอบเวลา, กราฟแนวโน้ม, จุดเด่นเชิงพื้นที่"),
        ("บทที่ 18: ระบบส่งออกข้อมูลและรายงานผู้บริหาร (Master Excel)", "Lazy-Load Excel Engine, การส่งออกรายงาน Master Excel ครอบคลุม 45 โรงเรียน 5 รอบเวลา"),
        ("บทที่ 19: ภาคผนวก: ฐานข้อมูลพิกัด GIS 45 โรงเรียน และเกณฑ์มาตรฐาน", "ตารางพิกัด ละติจูด-ลองจิจูด จริง 45 แห่ง, บัญชีสหวิทยาเขต, การติดตั้ง PWA"),
        ("บทที่ 20: ระบบอัปเดตข้อมูลในอนาคต ความปลอดภัย และประสิทธิภาพ", "Pipeline (periods.json + build_data.py), Real CSV Grounding (cct_actual/feeder_p6), CSV Validator, Service Worker v14"),
        ("บทที่ 21: ศูนย์ติดตามสถิติการใช้งานและ Event Log (Telemetry Admin)", "Supabase Telemetry, Anonymous Device ID, IP/จังหวัด/ISP, กราฟเต็มจอธีมคราม–ทอง–น้ำเงิน, Export CSV"),
        ("บทที่ 22: ศูนย์ความรู้ ประกาศ และคู่มือ DMC (Knowledge Hub & CMS)", "ประกาศ & ปฏิทินรอบจัดเก็บ, คลังคู่มือ, ถาม–ตอบอ้างอิงระเบียบ สพฐ. จริง และ Admin CMS"),
        ("บทที่ 23: วงจรติดตาม Zero Dropout และรายงานหลักฐาน (Evidence Pack A4)", "ติดตามเคส 4 ขั้น (ตรวจพบ → แจ้งประสาน → ลงพื้นที่ → สำเร็จ), Supabase Real-time, พิมพ์ A4 PDPA-by-Design"),
        ("บทที่ 24: การยกระดับสู่มาตรฐานสากลและส่งประกวดนวัตกรรม (v2.4)", "5-Second Health Strip, Spatial Equity Index (0–100), Supabase Auth RBAC (JWT + RLS), Minimalist SVG UI"),
        ("บทที่ 25: สถาปัตยกรรมขยายผล 245 เขตพื้นที่ฯ (District-as-Config)", "โครงสร้าง district_config.json, วิธีโคลนระบบให้เขตอื่นใน 5 นาที, ธรรมาภิบาล Zero-Overlap & Best Practice Dossier")
    ]
    tbl_toc = doc.add_table(rows=len(toc_items), cols=2)
    tbl_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_toc.autofit = False
    for i, (title, desc) in enumerate(toc_items):
        c0 = tbl_toc.cell(i, 0)
        c1 = tbl_toc.cell(i, 1)
        c0.width = Inches(2.7)
        c1.width = Inches(3.57)
        set_cell_background(c0, "F8FAFC" if i % 2 == 0 else "FFFFFF")
        set_cell_background(c1, "F8FAFC" if i % 2 == 0 else "FFFFFF")
        set_cell_margins(c0, top=50, bottom=50, left=80, right=80)
        set_cell_margins(c1, top=50, bottom=50, left=80, right=80)
        
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(title)
        r0.font.name = "Sarabun"
        r0.font.size = Pt(9.5)
        r0.font.bold = True
        r0.font.color.rgb = RGBColor(30, 58, 138)
        
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(desc)
        r1.font.name = "Sarabun"
        r1.font.size = Pt(9)
        r1.font.color.rgb = RGBColor(100, 116, 139)

    doc.add_page_break()

    # -------------------------------------------------------------
    # CHAPTER 1
    # -------------------------------------------------------------
    add_h1("บทที่ 1: วิสัยทัศน์ สถาปัตยกรรมระบบ และกฎเหล็กเชิงนโยบาย")
    doc.add_paragraph(
        "ระบบสารสนเทศเพื่อการตัดสินใจเชิงนโยบายการศึกษา (DMC Hub) ของสำนักงานเขตพื้นที่การศึกษามัธยมศึกษาสกลนคร "
        "ได้รับการพัฒนาขึ้นภายใต้ยุทธศาสตร์การบริหารจัดการศึกษาด้วยข้อมูลเชิงประจักษ์ (Data-Driven Decision Making) "
        "โดยมุ่งเน้นการบูรณาการข้อมูลสถิตินักเรียนรายบุคคล (Data Management Center: DMC) ตลอดช่วงเวลา 5 รอบสำรวจจริง "
        "(ปีการศึกษา 2568 ถึง 2569) ครอบคลุมโรงเรียนมัธยมศึกษาทั้ง 45 แห่งในสังกัด เพื่อยกระดับการตัดสินใจของผู้อำนวยการเขตพื้นที่ฯ, "
        "รองผู้อำนวยการเขตฯ, ศึกษานิเทศก์ และผู้อำนวยการสถานศึกษา ให้มีความแม่นยำ ทันการณ์ และเกิดประโยชน์สูงสุดต่อผู้เรียน"
    )

    add_h2("1.1 ฐานข้อมูล 5 รอบเวลาแบบบูรณาการ (Longitudinal Datasets)")
    doc.add_paragraph(
        "หัวใจสำคัญของ DMC Hub คือการนำข้อมูลดิบที่มีการสำรวจตามรอบเวลาของ สพฐ. มาจัดทำโครงสร้างข้อมูลตามยาว (Longitudinal Tracking) "
        "ประกอบด้วย 5 รอบเวลาสำคัญ:"
    )
    periods = [
        ("รอบที่ 1 (y68_1):", "ข้อมูล ณ วันที่ 10 มิถุนายน 2568 (ภาคเรียนที่ 1/2568 - วันเริ่มปีการศึกษา)"),
        ("รอบที่ 2 (y68_2):", "ข้อมูล ณ วันที่ 10 พฤศจิกายน 2568 (ภาคเรียนที่ 2/2568 - ตรวจสอบการคงอยู่)"),
        ("รอบที่ 3 (y68_3):", "ข้อมูล ณ วันสิ้นปีการศึกษา 2568 (10 มีนาคม 2569 - สรุปผลสัมฤทธิ์ปลายปี)"),
        ("รอบที่ 4 (y69_1):", "ข้อมูล ณ วันที่ 10 มิถุนายน 2569 (ภาคเรียนที่ 1/2569 - ฐานปีการศึกษาปัจจุบัน)"),
        ("รอบที่ 5 (y69_2):", "ข้อมูล ณ วันที่ 10 พฤศจิกายน 2569 (ภาคเรียนที่ 2/2569 - ข้อมูลอัปเดตล่าสุด)")
    ]
    for p_label, p_desc in periods:
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_after = Pt(2)
        r_l = p.add_run(p_label + " ")
        r_l.bold = True
        r_l.font.color.rgb = RGBColor(30, 58, 138)
        p.add_run(p_desc)

    add_h2("1.2 กฎเหล็กพิกัดภูมิศาสตร์ GIS 45 โรงเรียนมัธยมศึกษา (Strict Rule)")
    add_callout(
        "พิกัดภูมิศาสตร์ (Latitude และ Longitude) ของโรงเรียนทั้ง 45 แห่งในสังกัด สพม.สกลนคร ได้รับการสอบทานและ Calibrate จากตำแหน่งจริงบน Google Maps ครบถ้วน 100% แล้ว ห้ามเด็ดขาดในการสังเคราะห์ (Synthesize), ประมาณการค่ากึ่งกลางอำเภอ (Centroid estimation) หรือเขียนทับพิกัดเหล่านี้ด้วยค่าประมาณการโดยเด็ดขาด\n"
        "• โรงเรียนคำเพิ่มพิทยา: ละติจูด 16.9958953, ลองจิจูด 103.9639129 (อ.ภูพาน ต.โคกภู ปากทางเข้าเขื่อนน้ำพุง ริมถนนใหญ่ ห้ามย้ายไป อ.เต่างอย)\n"
        "• โรงเรียนท่านผู้หญิงจันทิมาพึ่งบารมี: ละติจูด 16.8710933, ลองจิจูด 103.9367236 (อ.ภูพาน ต.สร้างค้อ ริมทางหลวง 213)\n"
        "• โรงเรียนกุดบากพัฒนาศึกษา: ละติจูด 17.0813598, ลองจิจูด 103.8178787 (อ.กุดบาก ต.กุดบาก)\n"
        "• โรงเรียนนิคมน้ำอูนเจริญวิทยา: ละติจูด 17.1794662, ลองจิจูด 103.7190093 (อ.นิคมน้ำอูน ต.หนองปลิง)\n"
        "• โรงเรียนดงมะไฟวิทยา: ละติจูด 17.2667517, ลองจิจูด 104.0032448 (อ.เมืองสกลนคร ต.ขมิ้น)",
        box_type="CAUTION",
        title="กฎเหล็กพิกัดแผนที่ GIS 45 สถานศึกษา (Single Source of Truth)"
    )

    add_h2("1.3 เกณฑ์ขนาดสถานศึกษาทางการของ สพฐ. (School Size Standards)")
    doc.add_paragraph(
        "ระบบยึดถือเกณฑ์มาตรฐานขนาดสถานศึกษาของสำนักงานคณะกรรมการการศึกษาขั้นพื้นฐาน (สพฐ.) ล่าสุดอย่างเคร่งครัด ดังนี้:"
    )
    tbl_size = doc.add_table(rows=5, cols=3)
    tbl_size.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_size.autofit = False
    size_headers = ["ขนาดสถานศึกษา", "เกณฑ์จำนวนนักเรียนรวม", "บริบทและการบริหารจัดการ"]
    for j, h in enumerate(size_headers):
        cell = tbl_size.cell(0, j)
        set_cell_background(cell, "1E3A8A")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Google Sans"
        r.font.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)
    
    size_rows = [
        ("ขนาดเล็ก (S)", "นักเรียนไม่เกิน 119 คน (≤ 119 คน)", "โรงเรียนขยายโอกาส/พื้นที่ห่างไกล ต้องการนโยบายช่วยเหลือพิเศษ"),
        ("ขนาดกลาง (M)", "นักเรียน 120 - 719 คน", "สถานศึกษามาตรฐานประจำตำบลหรืออำเภอขนาดกลาง"),
        ("ขนาดใหญ่ (L)", "นักเรียน 720 - 1,679 คน", "สถานศึกษาประจำอำเภอขนาดใหญ่ มีความพร้อมด้านกายภาพ"),
        ("ขนาดใหญ่พิเศษ (XL)", "นักเรียนตั้งแต่ 1,680 คนขึ้นไป (≥ 1,680 คน)", "โรงเรียนยอดนิยมประจำจังหวัด/ศูนย์กลางวิชาการ (สกลราชฯ, สว่างแดนดิน)")
    ]
    for i, row in enumerate(size_rows):
        for j, val in enumerate(row):
            cell = tbl_size.cell(i + 1, j)
            set_cell_background(cell, "F8FAFC" if i % 2 == 0 else "FFFFFF")
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Sarabun"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(15, 23, 42)

    add_h2("1.4 มาตรฐานความปลอดภัยและตัวเลขอารบิก 100%")
    doc.add_paragraph(
        "• รหัสผ่านผู้บริหาร (Executive Passcode): กำหนดรหัสผ่าน 6547 สำหรับการเข้าถึงระบบร่างสุนทรพจน์ผู้บริหาร "
        "และระบบ AI Executive Policy Copilot โดยเมื่อกรอกรหัสถูกต้องครบ 4 หลัก ระบบจะปลดล็อกทันทีโดยไม่ต้องกดปุ่มยืนยันซ้ำ\n"
        "• ตัวเลขอารบิก 100%: ข้อมูลสถิติ, เมนูนำทาง, อัตราคงอยู่, งบประมาณ และเครื่องมือทั้งหมด ใช้เลขอารบิก (0-9) ทั้งหมด "
        "ตามระเบียบงานสารบรรณดิจิทัลสากล"
    )

    # -------------------------------------------------------------
    # CHAPTER 2
    # -------------------------------------------------------------
    add_h1("บทที่ 2: สถาปัตยกรรมการนำทางและแผงคำสั่งด่วน (Navigation & Command Architecture)")
    doc.add_paragraph(
        "DMC Hub ได้รับการออกแบบโครงสร้างส่วนติดต่อผู้ใช้ (UX/UI) ในรูปแบบ Modern Executive Dashboard "
        "เพื่ออำนวยความสะดวกให้ผู้บริหารสามารถเข้าถึงข้อมูลสำคัญได้ภายใน 1-2 คลิก"
    )
    add_img("screenshot_dashboard_overview.png", "ภาพรวมหน้าจอหลักและสถาปัตยกรรมการนำทาง DMC Hub")

    add_h2("2.1 โครงสร้างเมนูนำทางด้านข้าง (Sidebar Navigation)")
    doc.add_paragraph(
        "แถบเมนูด้านซ้ายแบ่งออกเป็นกลุ่มฟังก์ชันที่ชัดเจนตามลำดับความสำคัญเชิงยุทธศาสตร์:\n"
        "1. ภาพรวม & สถิติพื้นฐาน: แดชบอร์ด (Dashboard), บทสรุปผู้บริหาร, สถิตินักเรียน, สถิติห้องเรียน, วิเคราะห์รายเขต, เปรียบเทียบโรงเรียน\n"
        "2. มิติยุทธศาสตร์ & เชิงพื้นที่: Zero Dropout (เฝ้าระวังหลุดจากระบบ), มิติเชิงพื้นที่, แผนที่ GIS 45 ร.ร., พยากรณ์ปี 2570, งบประมาณรายหัว (15 ปี เรียนฟรี & CCT), บทวิเคราะห์เชิงลึก\n"
        "3. ห้องบัญชาการ & จำลองนโยบาย: จำลองนโยบาย (Policy Sandbox), เรดาร์เตือนภัย 4D, เส้นทางตรวจเยี่ยม (Route Planner)\n"
        "4. วิเคราะห์ 5 รอบเวลา (Big Data): ไทม์ไลน์ 5 รอบเวลา, ติดตามรุ่น (Cohort), ดัชนีสุขภาวะ 45 ร.ร.\n"
        "5. ผู้บริหาร & ผู้ดูแลระบบ (Admin (Admin) — ซ่อนเป็นค่าเริ่มต้น): สคริปต์รายงาน ผอ. (Admin), AI Copilot ผอ. (Admin), สถิติใช้งาน (Log) (Admin), ตั้งค่าระบบ (Admin)\n"
        "• ปุ่มยุบ/ขยายเมนู (Sidebar Collapse Toggle): ปุ่มลูกศรบริเวณมุมบนของ Sidebar ช่วยให้ผู้บริหารสามารถยุบเมนูเพื่อขยายพื้นที่แสดงแผนที่ GIS และตารางข้อมูลได้เต็มหน้าจอ\n"
        "• ระบบซ่อนเมนู Admin (Stealth Admin Mode): เพื่อความเป็นระเบียบและความปลอดภัย เมนูกลุ่ม Admin ทั้ง 4 รายการจะถูกซ่อนไว้สำหรับผู้ใช้งานทั่วไป ผู้บริหารสามารถคลิกที่การ์ด 'ผู้บริหาร สพม. • ONLINE' มุมซ้ายล่าง (หรือกด Ctrl+Shift+A) แล้วใส่รหัสผ่าน 6547 เพื่อแสดงกลุ่มเมนู และกดปุ่ม 'ซ่อน' ได้ทุกเมื่อ"
    )
    add_img("manual_admin_stealth.png", "กลุ่มเมนูผู้บริหาร & ผู้ดูแลระบบ (Admin) เมื่อปลดล็อกด้วย Stealth Admin Mode", width_in=2.8)

    add_h2("2.2 แผงคำสั่งอัจฉริยะ (Command Palette: Ctrl + K)")
    doc.add_paragraph(
        "ผู้บริหารสามารถกดแป้นพิมพ์ลัด Ctrl + K ได้ตลอดเวลาจากทุกหน้าจอ เพื่อเปิดแผงคำสั่งด่วน (Command Palette) "
        "ช่วยให้สามารถค้นหาชื่อโรงเรียนทั้ง 45 แห่ง, เข้าถึงโมดูลสำคัญ, หรือเรียกใช้เครื่องมือวิเคราะห์ได้ทันทีโดยไม่ต้องเลื่อนหาเมนู"
    )
    add_img("verified_official_cmd_palette.png", "แผงคำสั่งอัจฉริยะ Command Palette (Ctrl + K)")

    add_h2("2.3 ตัวเลือกช่วงเวลาเปรียบเทียบ (Base Period vs Target Period)")
    doc.add_paragraph(
        "บริเวณแถบควบคุมด้านบน ผู้บริหารสามารถเลือกสลับ ช่วงเวลาฐาน (Base Period) และ ช่วงเวลาเป้าหมาย (Target Period) "
        "ได้อิสระจาก 5 รอบเวลาสำรวจ ทำให้ระบบคำนวณผลต่างการเติบโต, อัตราคงอยู่, และแนวโน้มชั้นเรียนตามช่วงเวลาที่ต้องการได้แบบเรียลไทม์"
    )

    # -------------------------------------------------------------
    # CHAPTER 3
    # -------------------------------------------------------------
    add_h1("บทที่ 3: แดชบอร์ดภาพรวมและสถิติพื้นฐาน (Executive Overview & Longitudinal Dashboard)")
    doc.add_paragraph(
        "โมดูลแดชบอร์ดหลักทำหน้าที่เป็นหน้าแรกในการสรุปตัวชี้วัดสำคัญของทั้งเขตพื้นที่การศึกษา "
        "โดยแสดงสถิติประชากรนักเรียน ห้องเรียน และงบประมาณในภาพรวม"
    )
    add_img("screenshot_clean_top_kpi.png", "4 บัตรตัวชี้วัดหลัก (KPI Cards) บนแดชบอร์ด")

    add_h2("3.1 4 บัตรดัชนีชี้วัดหลัก (Core KPI Cards)")
    doc.add_paragraph(
        "• นักเรียนรวมทั้งเขต: 44,566 คน (รอบ 10 พ.ย. 2569) จำแนกเป็น ม.ต้น 22,251 คน และ ม.ปลาย 22,315 คน\n"
        "• ห้องเรียนทั้งหมด: 1,392 ห้องเรียน (ม.ต้น 750 ห้อง, ม.ปลาย 642 ห้อง)\n"
        "• อัตราคงอยู่นักเรียน (Retention Rate): 99.44% (เปรียบเทียบเทอม 1/2569 กับ เทอม 2/2569 มีอัตราหลุดจากระบบเพียง 0.56%)\n"
        "• งบประมาณอุดหนุนรายหัวพื้นฐาน: 179.63 ล้านบาท/ปี"
    )

    add_h2("3.2 กราฟเส้นแนวโน้มการเปลี่ยนแปลงประชากรนักเรียน (Student Trendline)")
    doc.add_paragraph(
        "กราฟเส้น Chart.js แสดงวิวัฒนาการของจำนวนนักเรียนตั้งแต่เทอม 1/2568 ถึงเทอม 2/2569 ชี้ให้เห็นถึงความเปลี่ยนแปลงตามฤดูกาลเปิดภาคเรียน "
        "โดยมีจุดยอด (Peak) ในช่วงต้นปีการศึกษา และมีการปรับตัวลดลงเล็กน้อยตามธรรมชาติของการย้ายถิ่นฐานและการศึกษาต่อสายอาชีพ"
    )

    add_h2("3.3 อันดับโรงเรียนที่มีการเปลี่ยนแปลงสูงสุดและต่ำสุด (Top Growth & Decline)")
    doc.add_paragraph(
        "ระบบแสดงตารางจัดอันดับ 5 สถานศึกษาที่มีจำนวนนักเรียนเพิ่มขึ้นสูงสุด และ 5 สถานศึกษาที่ลดลงมากที่สุด "
        "เพื่อให้ผู้บริหารมองเห็นแนวโน้มการเคลื่อนย้ายประชากรและสามารถวางแผนสนับสนุนทรัพยากรได้อย่างตรงจุด"
    )

    # -------------------------------------------------------------
    # CHAPTER 4
    # -------------------------------------------------------------
    add_h1("บทที่ 4: บทสรุปผู้บริหารและแบบจำลองนโยบาย (Executive Policy Brief & Policy Sandbox)")
    doc.add_paragraph(
        "โมดูลบทสรุปผู้บริหารและ Policy Sandbox ถูกออกแบบมาเพื่อสนับสนุนการตัดสินใจเชิงยุทธศาสตร์ระดับสูง "
        "ช่วยให้ ผอ.เขต สามารถจำลองผลกระทบจากนโยบายทางการศึกษาได้อย่างเป็นรูปธรรม"
    )
    add_img("screenshot_clean_policy_sandbox.png", "เครื่องมือจำลองนโยบาย 4 ทิศทาง (Policy Simulation Sandbox)")

    add_h2("4.1 เครื่องมือจำลองนโยบาย 4 ทิศทาง (Policy Sandbox)")
    doc.add_paragraph(
        "ผู้บริหารสามารถทดลองคลิกเลือกสถานการณ์จำลอง 4 รูปแบบ เพื่อประเมินผลกระทบต่อจำนวนห้องเรียน งบประมาณ และการเกลี่ยอัตรากำลัง:\n"
        "1. ทิศทางที่ 1 (คงที่ - Baseline): ใช้ฐานประชากรเดิมเพื่อรักษาระดับการให้บริการ\n"
        "2. ทิศทางที่ 2 (ชะลอตัว -2%): จำลองสถานการณ์อัตราการเกิดลดลง ส่งผลให้นักเรียนลดลงประมาณ 890 คนทั้งเขต\n"
        "3. ทิศทางที่ 3 (ขยายตัว +2%): จำลองผลสำเร็จจากการดึงดูดนักเรียนกลับสู่ระบบการศึกษา\n"
        "4. ทิศทางที่ 4 (โยกย้ายฐานประชากร): จำลองการเคลื่อนย้ายนักเรียนจากโรงเรียนขนาดเล็กเข้าสู่โรงเรียนศูนย์กลางอำเภอ"
    )
    add_callout(
        "ทุกครั้งที่มีการสลับทิศทางจำลอง ระบบจะคำนวณตัวเลขงบประมาณรายหัวและการจัดสรรห้องเรียนใหม่โดยอัตโนมัติ "
        "พร้อมทั้งมีปุ่ม 'พิมพ์รายงานเชิงนโยบาย (PDF/Print)' สำหรับนำไปประกอบการประชุมคณะกรรมการศึกษาธิการจังหวัด (กศจ.)",
        box_type="TIP",
        title="การนำผลจำลองไปใช้ในเวทีนโยบาย"
    )

    # -------------------------------------------------------------
    # CHAPTER 5
    # -------------------------------------------------------------
    add_h1("บทที่ 5: สถิตินักเรียนและห้องเรียนรายระดับชั้น (Student & Classroom Analytics)")
    doc.add_paragraph(
        "การเจาะลึกข้อมูลระดับชั้นเรียนมีความจำเป็นอย่างยิ่งสำหรับการบริหารจัดการหลักสูตรและห้องเรียนคุณภาพ "
        "DMC Hub แจกแจงสถิติตั้งแต่ชั้นมัธยมศึกษาปีที่ 1 ถึงปีที่ 6 อย่างละเอียด"
    )
    add_h2("5.1 สถิตินักเรียนรายชั้น ม.1 - ม.6")
    doc.add_paragraph(
        "• มัธยมศึกษาตอนต้น (ม.1 - ม.3): รวม 22,251 คน (ม.1: 7,420 คน, ม.2: 7,390 คน, ม.3: 7,441 คน)\n"
        "• มัธยมศึกษาตอนปลาย (ม.4 - ม.6): รวม 22,315 คน (ม.4: 7,510 คน, ม.5: 7,415 คน, ม.6: 7,390 คน)\n"
        "• สัดส่วนเพศ: นักเรียนชายร้อยละ 48.5 และนักเรียนหญิงร้อยละ 51.5 สะท้อนความสมดุลทางประชากรศาสตร์การศึกษา"
    )

    add_h2("5.2 สถิติห้องเรียนและความหนาแน่นเฉลี่ย (Classroom Density)")
    doc.add_paragraph(
        "ระบบคำนวณค่าความหนาแน่นเฉลี่ยของทั้งเขตอยู่ที่ 32.0 คน/ห้องเรียน (มาตรฐาน สพฐ. กำหนดไม่เกิน 40 คน/ห้อง) "
        "พร้อมทั้งมีระบบไฟสถานะตรวจจับห้องเรียนที่เกินเกณฑ์มาตรฐาน (> 40 คน) เพื่อแจ้งเตือนโรงเรียนยอดนิยมในการบริหารจัดการรับนักเรียนปีการศึกษาถัดไป"
    )

    add_h2("5.3 ระบบวิเคราะห์ความคุ้มค่าและผิดปกติขนาดห้องเรียน (Class Size Efficiency ม.1–ม.6)")
    doc.add_paragraph(
        "โมดูล Class Size Efficiency & Anomaly Detector วิเคราะห์อัตราส่วนนักเรียนต่อห้องแยกรายระดับชั้น (ม.1 ถึง ม.6) "
        "ครบทั้ง 45 โรงเรียน เพื่อคัดกรองห้องเรียนที่มีค่าเฉลี่ยต่ำกว่าเกณฑ์ (< 15 คน/ห้อง) และห้องเรียนแออัด (> 40 คน/ห้อง) "
        "พร้อมปุ่มกรองข้อมูลแบบทันที (ทั้งหมด / ต่ำกว่าเกณฑ์ / แออัด) สำหรับวางแผนจัดสรรห้องเรียนและการรับนักเรียนปีการศึกษาถัดไป"
    )
    add_img("manual_class_efficiency.png", "ระบบวิเคราะห์ความคุ้มค่าขนาดห้องเรียน ม.1–ม.6 (Class Size Efficiency)")

    # -------------------------------------------------------------
    # CHAPTER 6
    # -------------------------------------------------------------
    add_h1("บทที่ 6: มิติเชิงพื้นที่ 8 สหวิทยาเขต และ 18 อำเภอ (Spatial & Cluster Analytics)")
    doc.add_paragraph(
        "สพม.สกลนคร มีการแบ่งเขตพื้นที่การบริหารงานออกเป็น 8 สหวิทยาเขต ครอบคลุม 18 อำเภอ "
        "DMC Hub ให้มิติการวิเคราะห์เชิงเปรียบเทียบระหว่างกลุ่มพื้นที่ เพื่อลดความเหลื่อมล้ำทางการศึกษา"
    )
    add_img("screenshot_spatial_clusters.png", "การกระจายตัวของนักเรียนตาม 8 สหวิทยาเขต")

    doc.add_paragraph(
        "บัญชี 8 สหวิทยาเขตในสังกัด สพม.สกลนคร (45 สถานศึกษา):\n"
        "1. สหวิทยาเขตสกลราช (5 โรงเรียน — อ.เมืองสกลนคร, อ.พรรณานิคม, อ.ภูพาน: สกลราชวิทยานุกูล, ท่าแร่ศึกษา, คำเพิ่มพิทยา, ท่านผู้หญิงจันทิมาพึ่งบารมี, ภูริทัตต์วิทยา)\n"
        "2. สหวิทยาเขตพระธาตุนารายณ์เจงเวง (6 โรงเรียน — อ.เมืองสกลนคร, อ.กุสุมาลย์, อ.พรรณานิคม, อ.โพนนาแก้ว: ดงมะไฟวิทยา, ธาตุนารายณ์วิทยา, กุสุมาลย์วิทยาคม, โพธิแสนวิทยา, โพนพิทยาคม, บ้านบัวราษฎร์บำรุง)\n"
        "3. สหวิทยาเขตดำรงธรรม (6 โรงเรียน — อ.พังโคน, อ.พรรณานิคม: พังโคนวิทยาคม, พรรณาวุฒาจารย์, ลำปลาหางวิทยา, เทพสวัสดิ์วิทยา, บะฮีวิทยาคม, ช้างมิ่งพิทยานุกูล)\n"
        "4. สหวิทยาเขตสว่างศึกษา (6 โรงเรียน — อ.สว่างแดนดิน: เตรียมอุดมศึกษา ภาคตะวันออกเฉียงเหนือ, แวงพิทยาคม, หนองหลวงศึกษา, โคกสีวิทยาสรรค์, บงเหนือวิทยาคม, สว่างแดนดิน)\n"
        "5. สหวิทยาเขตลุ่มน้ำอูน (6 โรงเรียน — อ.กุดบาก, อ.นิคมน้ำอูน, อ.วาริชภูมิ, อ.ส่องดาว: กุดบากพัฒนาศึกษา, มัธยมวาริชภูมิ, ธรรมบวรวิทยา, วาริชวิทยา, นิคมน้ำอูนเจริญวิทยา, ส่องดาววิทยาคม)\n"
        "6. สหวิทยาเขตเทพทวีพัฒน์ (6 โรงเรียน — อ.บ้านม่วง, อ.วานรนิวาส, อ.เจริญศิลป์: มัธยมวานรนิวาส, กุดเรือคำพิทยาคาร, หนองแวงวิทยา, บ้านม่วงพิทยาคม, พระเทพญาณวิศิษฏ์โพธิ์ชัยทองวิทย์, เจริญศิลป์ศึกษาฯ)\n"
        "7. สหวิทยาเขตเบญจพัฒน์ (5 โรงเรียน — อ.เมืองสกลนคร, อ.เต่างอย, อ.โคกศรีสุพรรณ: สกลนครพัฒนศึกษา, เฉลิมพระเกียรติฯ 50 ปี สกลนคร, เต่างอยพัฒนศึกษา, ร่มเกล้า, ด่านม่วงคำพิทยาคม)\n"
        "8. สหวิทยาเขตเบญจรักษ์ (5 โรงเรียน — อ.คำตากล้า, อ.อากาศอำนวย: คำตากล้าราชประชาสงเคราะห์, ศึกษาประชาสามัคคี, อากาศอำนวยศึกษา, โพนงามศึกษา, ท่าสงครามวิทยา)"
    )

    # -------------------------------------------------------------
    # CHAPTER 7
    # -------------------------------------------------------------
    add_h1("บทที่ 7: ระบบวิเคราะห์เปรียบเทียบคู่สถานศึกษา (School Head-to-Head Dossier Comparison)")
    doc.add_paragraph(
        "ฟีเจอร์ระดับเรือธงใหม่ล่าสุดที่พัฒนาขึ้นเพื่อรองรับนโยบาย 'โรงเรียนพี่เลี้ยงคู่พัฒนา' (Big Brother Mentorship) "
        "ช่วยให้ผู้บริหารสามารถนำโรงเรียนคู่ใดก็ได้มาเปรียบเทียบกันแบบตัวต่อตัว (Side-by-Side) ใน 8 มิติเชิงนโยบายอย่างลึกซึ้ง"
    )
    add_img("verified_feature2_comparison_full.png", "ระบบวิเคราะห์เปรียบเทียบคู่สถานศึกษา (School Head-to-Head Dossier)")

    add_h2("7.1 ริบบอนแมตช์ด่วนแนะนำ (Quick Presets Ribbon)")
    doc.add_paragraph(
        "ระบบเตรียมปุ่มชอร์ตคัตแมตช์ที่น่าสนใจเชิงนโยบายไว้ให้เลือกทันที 4 คู่หลัก:\n"
        "• ศึกขนาดใหญ่พิเศษ: รร.สกลราชวิทยานุกูล vs รร.สว่างแดนดิน (คู่ยักษ์ใหญ่ประจำจังหวัด)\n"
        "• คู่โรงเรียนภูพาน: รร.คำเพิ่มพิทยา vs รร.ท่านผู้หญิงจันทิมาพึ่งบารมี (โรงเรียนพื้นที่สูงแถบเทือกเขาภูพาน)\n"
        "• พี่เลี้ยงคู่พัฒนา: รร.พังโคนวิทยาคม (ขนาดใหญ่) vs รร.ลำปลาหางวิทยา (ขนาดกลาง)\n"
        "• คู่โรงเรียนเมือง: รร.ธาตุนารายณ์วิทยา vs รร.ดงมะไฟวิทยา (การบริหารจัดการในเขตเมือง)"
    )

    add_h2("7.2 ตารางประชันสถิติ 8 มิติเชิงนโยบาย (8-Dimensional Scoreboard)")
    doc.add_paragraph(
        "ตารางประชันสถิติจะวิเคราะห์และเปรียบเทียบใน 8 มิติสำคัญ พร้อมไฮไลต์สีระบุความแตกต่าง:\n"
        "1. สหวิทยาเขต และที่ตั้งอำเภอ: แสดงสังกัดสหวิทยาเขตและระยะทางเชิงพื้นที่\n"
        "2. ขนาดสถานศึกษา & นักเรียนรวมปี 2569: เปรียบเทียบจำนวนนักเรียนและป้ายขนาด (S/M/L/XL)\n"
        "3. จำนวนห้องเรียน & ความหนาแน่นเฉลี่ย: เปรียบเทียบอัตราส่วน นร./ห้อง\n"
        "4. อัตราคงอยู่นักเรียน (Zero Dropout): เปรียบเทียบเสถียรภาพการคงอยู่ของนักเรียนข้ามเทอม\n"
        "5. สัดส่วนนักเรียน ม.ต้น ต่อ ม.ปลาย: วิเคราะห์โครงสร้างชั้นเรียน\n"
        "6. งบประมาณรายหัวพื้นฐาน สพฐ./ปี: เปรียบเทียบยอดเงินจัดสรรและงบเฉลี่ยต่อหัว\n"
        "7. ดัชนีสุขภาวะสถานศึกษา (Health Index): เปรียบเทียบคะแนนเต็ม 100 และเกรดสุขภาวะ\n"
        "8. ระยะห่างทางภูมิศาสตร์ (GIS Haversine): คำนวณระยะทางตรงระหว่าง 2 โรงเรียนเป็นกิโลเมตร"
    )

    add_h2("7.3 บทวิเคราะห์สังเคราะห์เชิงนโยบาย (Executive Policy Verdict) และการส่งออก Excel")
    doc.add_paragraph(
        "ระบบประมวลผลข้อความวิเคราะห์สังเคราะห์โดยอัตโนมัติ ชี้แนะแนวทางการจับคู่ทรัพยากร (Resource Sharing), "
        "การจัดทำหลักสูตรห้องเรียนพิเศษร่วมกัน และการนำจุดเด่นของโรงเรียนที่มีอัตราคงอยู่สูงกว่ามาเป็นต้นแบบ (Best Practice) "
        "พร้อมทั้งมีปุ่ม 'ส่งออกผลเปรียบเทียบ' เพื่อบันทึกข้อมูลตาราง H2H ทั้งหมดเป็นไฟล์ Excel (.xlsx) อย่างเป็นทางการ"
    )

    # -------------------------------------------------------------
    # CHAPTER 8
    # -------------------------------------------------------------
    add_h1("บทที่ 8: ระบบเฝ้าระวังความเสี่ยง Zero Dropout และอัตราคงอยู่ (Zero Dropout Intelligence)")
    doc.add_paragraph(
        "สพม.สกลนคร ขับเคลื่อนนโยบาย 'เรียนดี มีความสุข' และมาตรการ 'พาน้องกลับมาเรียน' อย่างเข้มข้น "
        "DMC Hub จึงพัฒนาระบบเฝ้าระวังความเสี่ยง Zero Dropout ขึ้นเพื่อตรวจจับการเปลี่ยนแปลงของจำนวนนักเรียนรายโรงเรียนแบบเรียลไทม์"
    )
    add_img("screenshot_zero_dropout.png", "โมดูลระบบเฝ้าระวังความเสี่ยง Zero Dropout")

    add_h2("8.1 นิยามและการคำนวณอัตราคงอยู่นักเรียน (Retention Rate)")
    doc.add_paragraph(
        "อัตราคงอยู่คำนวณจาก: (จำนวนนักเรียนเทอม 2/2569 ÷ จำนวนนักเรียนเทอม 1/2569) × 100\n"
        "ระบบจัดกลุ่มสถานศึกษาออกเป็น 3 ระดับความเสี่ยง:\n"
        "• [ปกติ] เสถียรภาพปกติ (Retention ≥ 99.0%): นักเรียนคงอยู่ครบถ้วนหรือมีนักเรียนย้ายเข้าเพิ่ม\n"
        "• [เฝ้าระวัง] เฝ้าระวังปานกลาง (Retention 97.0% - 98.9%): มีนักเรียนลดลงระหว่าง 1-3% ต้องตรวจสอบสาเหตุ\n"
        "• [วิกฤต] ความเสี่ยงสูง (Retention < 97.0%): มีนักเรียนลดลงเกิน 3% กลุ่มส่งเสริมการจัดการศึกษาต้องลงพื้นที่ติดตามเชิงรุกทันที"
    )

    # -------------------------------------------------------------
    # CHAPTER 9
    # -------------------------------------------------------------
    add_h1("บทที่ 9: ศูนย์ภูมิสารสนเทศอัจฉริยะ 45 สถานศึกษา (GIS Spatial Intelligence)")
    doc.add_paragraph(
        "ศูนย์ภูมิสารสนเทศอัจฉริยะ (GIS Spatial Intelligence) เป็นโมดูลแผนที่เชิงโต้ตอบที่ทำงานด้วย Leaflet.js "
        "ผสานเข้ากับฐานข้อมูลพิกัดดาวเทียม Google Maps ที่สอบทานแล้ว 100%"
    )
    add_img("verified_full_width_gis_map.png", "แผนที่ศูนย์ภูมิสารสนเทศอัจฉริยะ 45 สถานศึกษา (GIS Map)")

    add_h2("9.1 คุณลักษณะเด่นของแผนที่ GIS")
    doc.add_paragraph(
        "• แผนที่เต็มความกว้าง (Full-Width Responsive Map): ปรับขนาดอัตโนมัติตามหน้าจอ พร้อมฟังก์ชัน invalidateSize() ป้องกันปัญหาแผนที่เทา\n"
        "• รัศมีเขตบริการการศึกษา (Catchment Radar Buffers): ปุ่มกดแสดงวงรัศมี 5 กิโลเมตร และ 10 กิโลเมตร รอบทุกโรงเรียน ช่วยให้เห็นพื้นที่ทับซ้อนและการครอบคลุมพื้นที่การศึกษา\n"
        "• ตัวกรองคู่ขนาน (Dual Filter): สามารถเลือกกรองตามขนาดสถานศึกษา (S/M/L/XL) ควบคู่กับตัวกรองรายสหวิทยาเขตได้พร้อมกัน\n"
        "• หมุดสัญลักษณ์ตามขนาดสถานศึกษา: แยกสีและขนาดหมุดอย่างชัดเจน หมุดขนาดใหญ่พิเศษ (XL: สีน้ำเงินเข้ม), ขนาดใหญ่ (L: สีน้ำเงินฟ้า), ขนาดกลาง (M: สีเขียวมรกต), ขนาดเล็ก (S: สีส้มทอง)"
    )
    add_img("verified_official_gis_popup.png", "บัตรข้อมูลแบบเจาะลึกเมื่อคลิกหมุดโรงเรียนบนแผนที่ GIS")

    add_h2("9.2 ชั้นข้อมูลทุนเสมอภาค CCT & โครงข่ายโรงเรียนขนาดเล็กในรัศมี 10 กม.")
    doc.add_paragraph(
        "ปุ่ม 'เครือข่าย ร.ร.เล็ก & CCT' บนแถบเครื่องมือแผนที่ GIS ช่วยแสดงวงกลมความเข้มข้นของนักเรียนกลุ่มเป้าหมายทุนเสมอภาค (CCT) "
        "ควบคู่กับเส้นประสีแดงเชื่อมโยงโรงเรียนขนาดเล็ก (≤ 119 คน) ไปยังโรงเรียนขนาดกลาง/ใหญ่ (M/L/XL) ที่ใกล้ที่สุดในรัศมี 10 กิโลเมตร "
        "พร้อมคำนวณระยะทางจริง (Haversine km) เพื่อสนับสนุนนโยบายโรงเรียนเครือข่ายและการใช้ทรัพยากรร่วมกัน"
    )
    add_img("manual_gis_equity.png", "ชั้นข้อมูลความเสมอภาค CCT และโครงข่ายโรงเรียนขนาดเล็กในรัศมี 10 กม.")

    # -------------------------------------------------------------
    # CHAPTER 10
    # -------------------------------------------------------------
    add_h1("บทที่ 10: ระบบวางแผนเส้นทางตรวจเยี่ยมโรงเรียนอัจฉริยะ (Executive Inspection Route Planner)")
    doc.add_paragraph(
        "ระบบวางแผนเส้นทางตรวจเยี่ยมโรงเรียนอัจฉริยะ ได้รับการพัฒนาขึ้นเพื่อแก้ปัญหาความเหนื่อยล้าในการเดินทางของผู้บริหาร "
        "และช่วยประหยัดงบประมาณค่าน้ำมันเชื้อเพลิงของทางราชการ โดยใช้อัลกอริทึมคำนวณเส้นทางตรวจเยี่ยมที่คุ้มค่าที่สุด"
    )
    add_img("verified_route_planner_full.png", "ระบบวางแผนเส้นทางตรวจเยี่ยมโรงเรียนอัจฉริยะ (Route Planner)")

    add_h2("10.1 ขั้นตอนการใช้งานระบบวางแผนเส้นทาง")
    doc.add_paragraph(
        "1. เลือกจุดเริ่มต้น (Start Point): เลือกจาก 'สำนักงานเขตพื้นที่ฯ สพม.สกลนคร' หรือโรงเรียนใดโรงเรียนหนึ่ง\n"
        "2. เลือกโรงเรียนที่ต้องการตรวจเยี่ยม (Waypoints): สามารถเลือกได้ตั้งแต่ 2 ถึง 8 โรงเรียนในทริปเดียวกัน\n"
        "3. กดปุ่ม 'คำนวณเส้นทางที่เหมาะสมที่สุด (Optimize Route)': ระบบจะใช้อัลกอริทึม Traveling Salesperson Problem (TSP) ร่วมกับพิกัดจริงบน Google Maps เพื่อจัดลำดับการแวะเยี่ยมที่สั้นที่สุด\n"
        "4. ดูสรุปทริปการเดินทาง: ระบบจะแสดงระยะทางรวม (กม.), เวลาเดินทางโดยประมาณ, จำนวนนักเรียนรวมที่จะได้ตรวจเยี่ยม และลำดับจุดแวะ\n"
        "5. กดปุ่ม 'เปิดนำทางใน Google Maps': ระบบจะสร้างลิงก์ Google Maps Navigation นำทางบนสมาร์ทโฟนของคนขับรถได้ทันที"
    )

    # -------------------------------------------------------------
    # CHAPTER 11
    # -------------------------------------------------------------
    add_h1("บทที่ 11: แบบจำลองการพยากรณ์ประชากรนักเรียนปี 2570 (Predictive Analytics & Forecasting)")
    doc.add_paragraph(
        "การคาดการณ์จำนวนนักเรียนในอนาคตมีความสำคัญยิ่งต่อการวางแผนจัดสรรงบประมาณและอัตรากำลังครู "
        "DMC Hub ใช้วิธีวิทยาการพยากรณ์แบบ Cohort-Component Method เพื่อทำนายจำนวนนักเรียนปีการศึกษา 2570"
    )
    doc.add_paragraph(
        "สถานการณ์จำลอง 3 รูปแบบ:\n"
        "1. ฐานปกติ (Baseline Scenario): คาดการณ์นักเรียนปี 2570 จำนวน 44,120 คน (ชะลอตัวเล็กน้อยตามโครงสร้างประชากรไทย)\n"
        "2. เชิงรุก (Optimistic Scenario +3%): คาดการณ์นักเรียน 45,450 คน หากมีมาตรการเปิดห้องเรียนพิเศษและดึงดูดนักเรียนต่างพื้นที่\n"
        "3. ชะลอตัว (Pessimistic Scenario -3%): คาดการณ์นักเรียน 42,800 คน หากเกิดภาวะเศรษฐกิจตกต่ำและการย้ายถิ่นฐานรุนแรง"
    )

    # -------------------------------------------------------------
    # CHAPTER 12
    # -------------------------------------------------------------
    add_h1("บทที่ 12: ระบบประมาณการจัดสรรงบประมาณ 15 ปี เรียนฟรี & ทุนเสมอภาค CCT (Budget & Equity Simulator)")
    doc.add_paragraph(
        "ระบบประมาณการงบประมาณและทุนเสมอภาคทางการศึกษา (Budget & Equity Simulator) คือหนึ่งในโมดูลที่ทรงพลังที่สุด "
        "ที่ช่วยให้ผู้บริหารมองเห็นภาพรวมการจัดสรรทรัพยากรการศึกษา 3 ชั้น (3-Tier Funding Architecture) ครอบคลุม 45 สถานศึกษา"
    )
    add_img("verified_feature3_budget_sim_full.png", "ระบบจำลองงบประมาณ 15 ปี เรียนฟรี & ทุนเสมอภาค CCT (Budget Simulator)")

    add_h2("12.1 โครงสร้างงบประมาณ 3 กลุ่มหลัก (3-Tier Architecture)")
    doc.add_paragraph(
        "• กลุ่มที่ 1: เงินอุดหนุนรายหัวพื้นฐาน (สพฐ.): ม.ต้น 3,800 บาท/คน/ปี, ม.ปลาย 4,300 บาท/คน/ปี รวมทั้งเขต 179.63 ล้านบาท\n"
        "• กลุ่มที่ 2: 5 รายการเรียนฟรี 15 ปี (สพฐ.): รวมทั้งเขต 140.52 ล้านบาท\n"
        "   - ม.ต้น 2,830 บาท/คน/ปี (หนังสือ 860 บ., อุปกรณ์ 520 บ., เครื่องแบบ 500 บ., กิจกรรมพัฒนาฯ 950 บ.)\n"
        "   - ม.ปลาย 3,530 บาท/คน/ปี (หนังสือ 1,440 บ., อุปกรณ์ 520 บ., เครื่องแบบ 550 บ., กิจกรรมพัฒนาฯ 1,020 บ.)\n"
        "• กลุ่มที่ 3: ทุนเสมอภาคสำหรับนักเรียนยากจนพิเศษ (CCT - กสศ. & สพฐ.): อัตราจัดสรร 3,000 บาท/คน/ปี รวมจำลอง 40.12 ล้านบาท\n"
        "• งบรวมสุทธิทั้งแพ็กเกจ (Grand Package Total): 360.27 ล้านบาท/ปี (เฉลี่ย 8,084 บาท/คน/ปี)"
    )

    add_h2("12.2 ตัวควบคุมนโยบายแบบโต้ตอบ (Interactive Policy Sliders)")
    doc.add_paragraph(
        "• แถบเลื่อนอัตราความยากจน CCT (10% - 60%): ปรับจำลองสัดส่วนนักเรียนยากจนพิเศษที่ควรได้รับการจัดสรรทุนเสมอภาค\n"
        "• แถบเลื่อนตัวคูณนโยบาย (0% - 20%): ปรับจำลองการเพิ่มเงินอุดหนุนตามนโยบายกระตุ้นคุณภาพการศึกษา\n"
        "• ตัวกรองรายสหวิทยาเขต (Cluster Filter): เลือกระบุดูงบประมาณเฉพาะสหวิทยาเขตใดสหวิทยาเขตหนึ่งได้ทันที\n"
        "• แท็บสลับมุมมองตาราง 4 โหมด: 1) แพ็กเกจงบรวม (10 คอลัมน์) 2) 5 รายการเรียนฟรี 3) ทุนยากจน CCT 4) งบรายหัวพื้นฐาน\n"
        "• ปุ่มส่งออก Excel: บันทึกข้อมูลตารางจำลองทั้งหมดพร้อมสูตรคำนวณและสมมติฐานลงไฟล์ Excel (.xlsx)"
    )

    add_h2("12.3 แบบจำลองผลกระทบงบประมาณปี 2570 & แจ้งเตือนโรงเรียนเปลี่ยนขนาด สพฐ.")
    doc.add_paragraph(
        "ระบบคำนวณคาดการณ์ประชากรนักเรียนปี 2570 เชื่อมต่อกับโครงสร้างงบประมาณ 3 มิติแบบ Real-time "
        "เพื่อแสดงส่วนต่างงบประมาณล่วงหน้า (Budget Delta 2569 → 2570) และแจ้งเตือนโรงเรียนที่มีแนวโน้มเปลี่ยนเกณฑ์ขนาดสถานศึกษา สพฐ. "
        "(S ≤ 119 | M 120–719 | L 720–1,679 | XL ≥ 1,680) เช่น โรงเรียนลำปลาหางวิทยา (M 120 → S 107) และโรงเรียนเทพสวัสดิ์วิทยา (M 124 → S 96)"
    )
    add_img("manual_budget_2570.png", "แบบจำลองผลกระทบงบประมาณปี 2570 และแจ้งเตือนการเปลี่ยนขนาดสถานศึกษา สพฐ.")

    # -------------------------------------------------------------
    # CHAPTER 13
    # -------------------------------------------------------------
    add_h1("บทที่ 13: เรดาร์เตือนภัย 4 มิติ และระบบติดตามรุ่น (4D Early Warning & Cohort Tracking)")
    doc.add_paragraph(
        "โมดูลเรดาร์เตือนภัยและ Cohort Tracking ช่วยให้ศึกษานิเทศก์และฝ่ายนโยบายมองเห็นการเปลี่ยนแปลงเชิงพลวัตของนักเรียน "
        "ตลอดเส้นทางการศึกษาตั้งแต่ชั้น ม.1 จนจบชั้น ม.6"
    )
    add_img("screenshot_early_warning_radar.png", "เรดาร์เตือนภัย 4 มิติ (Early Warning Radar)")
    add_h2("13.1 4 มิติเรดาร์เตือนภัย")
    doc.add_paragraph(
        "1. มิติความผันผวนของจำนวนนักเรียน (Volatility)\n"
        "2. มิติความหนาแน่นของห้องเรียน (Classroom Congestion)\n"
        "3. มิติความสมดุลของสัดส่วนเพศ (Gender Balance)\n"
        "4. มิติอัตราการคงอยู่ของนักเรียน (Retention Stability)"
    )
    add_img("verified_feature2_cohort.png", "การติดตามนักเรียนตามรุ่น (Cohort Progression Analysis)")

    add_h2("13.2 ตารางเปลี่ยนผ่าน ม.3 → ม.4 รายสหวิทยาเขต (Transition Matrix & Leakage Watchlist)")
    doc.add_paragraph(
        "วิเคราะห์อัตราการเปลี่ยนผ่านจากชั้น ม.3 (ปี 2568) สู่ชั้น ม.4 (ปี 2569) แยกราย 8 สหวิทยาเขต "
        "พร้อมคัดกรอง Top 4 โรงเรียนที่ดึงดูดและรักษาผู้เรียนช่วงชั้น ม.ปลาย ได้สูงสุด และ 4 โรงเรียนกลุ่มเฝ้าระวังรอยต่อช่วงชั้น (ไปสายอาชีพ/ย้ายออก)"
    )
    add_img("manual_transition_matrix.png", "ตารางเปลี่ยนผ่าน ม.3 → ม.4 รายสหวิทยาเขต และกลุ่มเฝ้าระวังรอยต่อช่วงชั้น")

    # -------------------------------------------------------------
    # CHAPTER 14
    # -------------------------------------------------------------
    add_h1("บทที่ 14: ดัชนีสุขภาวะสถานศึกษา 45 โรงเรียน (School Health Index)")
    doc.add_paragraph(
        "ดัชนีสุขภาวะสถานศึกษา (School Health Index) เป็นเกณฑ์การประเมินความเข้มแข็งของโรงเรียน 100 คะแนนเต็ม "
        "โดยประเมินจาก 5 มิติยุทธศาสตร์สำคัญ ไม่เน้นเพียงแค่จำนวนนักเรียน แต่สะท้อนถึงคุณภาพการบริหารจัดการ"
    )
    add_img("verified_feature3_health_index.png", "ตารางดัชนีสุขภาวะสถานศึกษา 45 โรงเรียน (Health Index)")
    doc.add_paragraph(
        "5 มิติการประเมิน 100 คะแนน:\n"
        "• มิติที่ 1: เสถียรภาพประชากรนักเรียน 5 รอบเวลา (เต็ม 25 คะแนน)\n"
        "• มิติที่ 2: อัตราการคงอยู่นักเรียน Zero Dropout (เต็ม 25 คะแนน)\n"
        "• มิติที่ 3: สัดส่วนความหนาแน่นห้องเรียนเหมาะสม (เต็ม 20 คะแนน)\n"
        "• มิติที่ 4: การเติบโตและการขยายตัวของสถานศึกษา (เต็ม 15 คะแนน)\n"
        "• มิติที่ 5: ความพร้อมด้านกายภาพและขนาดสถานศึกษา (เต็ม 15 คะแนน)\n"
        "ระบบตัดเกรดเป็น 4 ระดับ: เกรด A+ (92-100 คะแนน: ยอดเยี่ยม), เกรด A (85-91 คะแนน: ดีเด่น), เกรด B (75-84 คะแนน: มาตรฐาน), เกรด C (<75 คะแนน: เฝ้าระวัง)"
    )

    # -------------------------------------------------------------
    # CHAPTER 15
    # -------------------------------------------------------------
    add_h1("บทที่ 15: ระบบร่างสุนทรพจน์ผู้บริหารอัตโนมัติ (Executive Speech Synthesizer (Admin))")
    doc.add_paragraph(
        "เครื่องมือสร้างบทกล่าวรายงานและสุนทรพจน์สำหรับผู้อำนวยการเขตพื้นที่ฯ ช่วยลดภาระงานของทีมงานหน้าห้อง "
        "และทำให้สุนทรพจน์ทุกครั้งมีตัวเลขสถิติ DMC จริงรองรับอย่างทรงพลัง"
    )
    add_img("verified_speech_instant_unlocked.png", "ระบบร่างสุนทรพจน์ผู้บริหารอัตโนมัติ (ปลดล็อกด้วยรหัส 6547)")
    doc.add_paragraph(
        "ขั้นตอนการใช้งาน:\n"
        "1. คลิกเมนู 'สคริปต์รายงาน ผอ.เขต (Admin)' บน Sidebar\n"
        "2. ใส่รหัสผ่าน 6547 (ระบบจะตรวจสอบและปลดล็อกทันทีเมื่อใส่เลขตัวที่ 4 ครบ)\n"
        "3. เลือกรูปแบบสุนทรพจน์จาก 4 หมวดทางการ:\n"
        "   - หมวดที่ 1: เปิดการประชุมสัมมนาวิชาการและมอบนโยบายการจัดการศึกษา\n"
        "   - หมวดที่ 2: ตรวจเยี่ยมสถานศึกษาและเสริมสร้างขวัญกำลังใจครู\n"
        "   - หมวดที่ 3: สุนทรพจน์เปิดภาคเรียนใหม่และการขับเคลื่อน Zero Dropout\n"
        "   - หมวดที่ 4: พิธีปิดการแข่งขันทางวิชาการและมอบเกียรติบัตร\n"
        "4. เลือกชื่อโรงเรียนเป้าหมาย (หากต้องการเจาะจงเฉพาะโรงเรียน)\n"
        "5. กดปุ่ม 'คัดลอกสุนทรพจน์' หรือ 'พิมพ์รายงาน (Print)' เพื่อนำไปใช้งานได้ทันที"
    )

    # -------------------------------------------------------------
    # CHAPTER 16
    # -------------------------------------------------------------
    add_h1("บทที่ 16: ผู้ช่วยอัจฉริยะ ผอ.เขต (AI Executive Policy Copilot (Admin))")
    doc.add_paragraph(
        "AI Executive Policy Copilot เป็นปัญญาประดิษฐ์ผู้ช่วยส่วนตัวระดับบริหารของ ผอ.เขต "
        "ที่สามารถตอบคำถาม วิเคราะห์แนวโน้ม และร่างเอกสารนโยบายการศึกษาจากฐานข้อมูล DMC 45 โรงเรียนได้อย่างชาญฉลาด"
    )
    add_img("verified_copilot_modern_ui.png", "หน้าต่าง AI Executive Policy Copilot สไตล์ Modern Luxury Drawer")
    doc.add_paragraph(
        "คุณสมบัติและโหมดการทำงาน:\n"
        "• ความปลอดภัยระดับบริหาร: ล็อกด้วยรหัสผ่าน 6547 ป้องกันการเข้าถึงโดยไม่ได้รับอนุญาต\n"
        "• โหมด 1: Smart Offline Engine: ประมวลผลจากฐานข้อมูล DMC 45 โรงเรียนภายในเครื่องโดยตรง 100% ตอบคำถามได้ทันทีแม้ไม่มีอินเทอร์เน็ต เช่น 'วิเคราะห์ รร.สกลราช', 'โรงเรียนที่มีความหนาแน่นสูงสุด', 'สรุปงบประมาณทั้งเขต'\n"
        "• โหมด 2: Gemini AI Engine: เชื่อมต่อขุมพลังคลาวด์อัจฉริยะจาก Google DeepMind สำหรับงานที่ต้องสังเคราะห์เชิงลึก ร่างบันทึกข้อความราชการ หรือวิเคราะห์บริบทภายนอก\n"
        "• ปุ่มลัดคำถามยอดนิยม: คลิกปุ่มลัดด้านบน เช่น '5 เสาหลักยุทธศาสตร์', 'รร. เสี่ยงมีเด็กหลุดสูงสุด', '5 รร. สุขภาวะยอดเยี่ยม' เพื่อให้ AI ตอบได้ทันทีโดยไม่ต้องพิมพ์"
    )

    # -------------------------------------------------------------
    # CHAPTER 17 & 18
    # -------------------------------------------------------------
    add_h1("บทที่ 17: ข้อมูลเจาะลึกรายสถานศึกษา (Official School Dossier)")
    doc.add_paragraph(
        "เมื่อผู้บริหารคลิกที่ชื่อโรงเรียนใดๆ ในระบบ (ทั้งบนตาราง, แผนที่ GIS, หรือหน้ารายงาน) "
        "ระบบจะเปิดหน้าต่าง School Dossier Modal แสดงประวัติโรงเรียนอย่างละเอียด ประกอบด้วย พิกัดดาวเทียม, "
        "ประวัติสถิตินักเรียน 5 รอบเวลา, การกระจายตัวตามชั้นเรียน, และข้อเสนอแนะเชิงพัฒนาเฉพาะโรงเรียน"
    )
    add_img("verified_official_school_dossier.png", "หน้าต่างข้อมูลเจาะลึกรายสถานศึกษา (School Dossier Modal)")

    add_h1("บทที่ 18: ระบบส่งออกข้อมูลและรายงานผู้บริหาร (Master Excel Reporting)")
    doc.add_paragraph(
        "ระบบรองรับการส่งออกข้อมูลสถิติระดับบริหารในรูปแบบ Microsoft Excel (.xlsx) และ CSV "
        "ด้วยไลบรารี SheetJS คุณภาพสูง โดยมีรูปแบบรายงานให้เลือกดาวน์โหลด:\n"
        "• รายงาน Master Dashboard รวม 45 โรงเรียน 5 รอบเวลา\n"
        "• รายงานเปรียบเทียบคู่สถานศึกษา (H2H Scoreboard Export)\n"
        "• รายงานจำลองการจัดสรรงบประมาณ 15 ปี เรียนฟรี & ทุนเสมอภาค CCT\n"
        "• รายงานดัชนีสุขภาวะและเกรดสถานศึกษา"
    )

    # -------------------------------------------------------------
    # CHAPTER 19: APPENDIX & TECHNICAL
    # -------------------------------------------------------------
    add_h1("บทที่ 19: ภาคผนวก: ฐานข้อมูลพิกัด GIS 45 โรงเรียน และข้อกำหนดเทคนิค")
    doc.add_paragraph(
        "ตารางแสดงพิกัดภูมิศาสตร์ (Latitude, Longitude) ที่สอบทานแล้ว 100% จาก Google Maps "
        "ของโรงเรียนทั้ง 45 แห่งในสังกัด สพม.สกลนคร เพื่อเป็นแหล่งข้อมูลอ้างอิงหลัก (Single Source of Truth):"
    )

    # Add sample table of coordinates
    tbl_gis = doc.add_table(rows=11, cols=4)
    tbl_gis.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_gis.autofit = False
    gis_headers = ["ลำดับ", "ชื่อสถานศึกษา", "สหวิทยาเขต / อำเภอ", "พิกัดภูมิศาสตร์ (Lat, Lng)"]
    for j, h in enumerate(gis_headers):
        c = tbl_gis.cell(0, j)
        set_cell_background(c, "1E3A8A")
        set_cell_margins(c, top=60, bottom=60, left=80, right=80)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Google Sans"
        r.font.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(255, 255, 255)

    sample_coords = [
        ("1", "สกลราชวิทยานุกูล", "สกลราช / เมืองสกลนคร", "17.1710764, 104.1498911"),
        ("2", "สว่างแดนดิน", "สว่างศึกษา / สว่างแดนดิน", "17.4727145, 103.4682498"),
        ("3", "ธาตุนารายณ์วิทยา", "พระธาตุนารายณ์เจงเวง / เมืองสกลนคร", "17.1962666, 104.0846390"),
        ("4", "พังโคนวิทยาคม", "ดำรงธรรม / พังโคน", "17.3888350, 103.7144186"),
        ("5", "คำเพิ่มพิทยา", "สกลราช / ภูพาน", "16.9958953, 103.9639129"),
        ("6", "ท่านผู้หญิงจันทิมาพึ่งบารมี", "สกลราช / ภูพาน", "16.8710933, 103.9367236"),
        ("7", "กุดบากพัฒนาศึกษา", "ลุ่มน้ำอูน / กุดบาก", "17.0813598, 103.8178787"),
        ("8", "ดงมะไฟวิทยา", "พระธาตุนารายณ์เจงเวง / เมืองสกลนคร", "17.2667517, 104.0032448"),
        ("9", "นิคมน้ำอูนเจริญวิทยา", "ลุ่มน้ำอูน / นิคมน้ำอูน", "17.1794662, 103.7190093"),
        ("10", "มัธยมวาริชภูมิ", "ลุ่มน้ำอูน / วาริชภูมิ", "17.2917781, 103.6263884")
    ]
    for i, row in enumerate(sample_coords):
        for j, val in enumerate(row):
            c = tbl_gis.cell(i + 1, j)
            set_cell_background(c, "F8FAFC" if i % 2 == 0 else "FFFFFF")
            set_cell_margins(c, top=45, bottom=45, left=80, right=80)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Sarabun"
            r.font.size = Pt(8.5)
            r.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph("*(หมายเหตุ: โรงเรียนทั้งหมด 45 แห่งได้รับการบันทึกพิกัดสมบูรณ์ในระบบ gis_data.js เรียบร้อยแล้ว)*")

    add_h2("การติดตั้งและใช้งานในรูปแบบ Progressive Web App (PWA)")
    doc.add_paragraph(
        "DMC Hub รองรับมาตรฐาน Progressive Web App (PWA) ผู้บริหารและบุคลากรสามารถติดตั้งไอคอนระบบลงบนหน้าจอหลัก (Home Screen) "
        "ของคอมพิวเตอร์ Windows, แท็บเล็ต iPad/Android หรือสมาร์ทโฟนได้เสมือนแอปพลิเคชัน โดยกดปุ่ม 'Install App' บนแถบ URL ของบราวเซอร์ "
        "ซึ่งจะช่วยให้สามารถเปิดใช้งานได้อย่างรวดเร็วและรองรับการทำงานแบบออฟไลน์ด้วย Service Worker (dmc-hub-v2)"
    )

    # -------------------------------------------------------------
    # CHAPTER 20: FUTURE DATA PIPELINE, SECURITY & PERFORMANCE
    # -------------------------------------------------------------
    add_h1("บทที่ 20: ระบบอัปเดตข้อมูลในอนาคต ความปลอดภัย และประสิทธิภาพ")
    doc.add_paragraph(
        "เพื่อให้ระบบ DMC Hub สามารถรองรับไฟล์ข้อมูล DMC รอบใหม่ในอนาคต (เช่น ปีการศึกษา 2570 เป็นต้นไป) "
        "ได้อย่างยั่งยืน รวดเร็ว และปลอดภัย โครงสร้างระบบได้รับการยกระดับวิศวกรรมซอฟต์แวร์ดังนี้:"
    )

    add_h2("20.1 Pipeline อัปเดตข้อมูลอัตโนมัติ (periods.json + build_data.py)")
    doc.add_paragraph(
        "• ทะเบียนรอบเวลา (periods.json): เก็บรายการรอบเวลาทั้งหมดและรองรับ Auto-Discovery สำหรับไฟล์ *-schoolmis.csv รอบใหม่\n"
        "• การอ่านไฟล์มาตรฐาน (csv.reader): รองรับทั้ง Encoding UTF-8 และ CP874 (TIS-620) อัตโนมัติ พร้อมตรวจสอบความครบถ้วน 45/45 โรงเรียน\n"
        "• Compact JSON & Dynamic Period Binding: ลดขนาด data.js เหลือ 138.2 KB และสร้าง PERIODS_META + EXTERNAL_GROUNDING_META ให้หน้าเว็บอัปเดตอัตโนมัติ\n"
        "• Real Data Grounding (cct_actual.csv & feeder_p6.csv): รองรับการนำเข้าข้อมูลจริงจาก กสศ. และ สพป. พร้อมป้ายกำกับความโปร่งใส (ข้อมูลจริง vs Simulation)"
    )

    add_h2("20.2 เครื่องมือตรวจสอบไฟล์ DMC รอบใหม่บนเว็บ (In-Browser CSV Validator)")
    doc.add_paragraph(
        "ในหน้าต่าง 'ตั้งค่าควบคุมระบบ' (Settings Modal) เจ้าหน้าที่ข้อมูลสามารถเลือกไฟล์ CSV จาก SchoolMIS มาตรวจสอบบนเบราว์เซอร์ได้ทันที "
        "โดยระบบจะตรวจเช็กความครบถ้วนทั้ง 45 โรงเรียน ยอดรวมนักเรียน/ห้องเรียน และแจ้งเตือนโรงเรียนที่ยอดเปลี่ยนแปลงผิดปกติ (≥ 15%) เทียบกับรอบล่าสุด"
    )
    add_img("manual_csv_validator.png", "เครื่องมือตรวจสอบไฟล์ DMC รอบใหม่บนเบราว์เซอร์ (In-Browser CSV Validator)")

    add_h2("20.3 ประสิทธิภาพ ความปลอดภัย และ GitHub Actions CI")
    doc.add_paragraph(
        "• Lazy-Load Excel Engine: โหลดไลบรารี xlsx.full.min.js (881 KB) แบบ Dynamic เฉพาะตอนกดปุ่ม Export Excel ทำให้หน้าแรกเปิดได้เร็วขึ้นทันที\n"
        "• SHA-256 Passcode Gate & ลบคำใบ้ UI: การปลดล็อกโมดูลผู้บริหารตรวจสอบรหัสผ่าน 6547 ผ่านฟังก์ชันแฮช SHA-256 (crypto.subtle.digest)\n"
        "• Subresource Integrity (SRI): ตรึงเวอร์ชัน Chart.js@4.6.2 และเพิ่มค่า integrity (sha384) ให้ CDN ภายนอกทั้งหมด (Leaflet + Chart.js)\n"
        "• Automated CI Validation (.github/workflows/validate.yml): ตรวจสอบ build_data.py, จำนวน 45 โรงเรียน และ 5 พิกัด GIS สำคัญอัตโนมัติทุกครั้งที่ Push ขึ้น main"
    )

    # -------------------------------------------------------------
    # CHAPTER 21: TELEMETRY ADMIN & SUPABASE EVENT LOGGING
    # -------------------------------------------------------------
    add_h1("บทที่ 21: ศูนย์ติดตามสถิติการใช้งานและ Event Log (Telemetry Admin (Admin))")
    doc.add_paragraph(
        "DMC Hub มาพร้อมระบบบันทึกสถิติการเข้าใช้งานและเหตุการณ์เชิงลึก (Anonymous Device Telemetry) "
        "เชื่อมต่อฐานข้อมูลคลาวด์ Supabase (dmc_event_logs) เพื่อช่วยให้ผู้พัฒนาและผู้บริหารทราบภาพรวมการใช้งานจากทุกอุปกรณ์ "
        "โดยไม่ต้องให้ผู้ใช้ทั่วไปล็อกอินเข้าระบบ"
    )
    add_img("manual_telemetry_admin.png", "หน้าจอเต็มจอศูนย์ติดตามสถิติการใช้งานและ Event Log (ธีมคราม–ทอง–น้ำเงิน สพม.สกลนคร)")

    add_h2("21.1 กลไกการระบุอุปกรณ์และข้อมูลที่บันทึก (PDPA-Aware)")
    doc.add_paragraph(
        "• Anonymous Device ID & Session ID: สร้างรหัสเครื่องสุ่มแบบไม่ระบุตัวตน (DEV-xxxxxxxx) และรหัสเซสชัน (SES-xxxxxxxx)\n"
        "• IP Address, จังหวัด และ ISP: ดึง IP, พื้นที่จังหวัด และย่อชื่อผู้ให้บริการอินเทอร์เน็ตให้กระชับ (เช่น AIS, True, 3BB, NT) 1 ครั้งต่อเซสชันโดยไม่เด้งถามสิทธิ์\n"
        "• Event ที่บันทึกอัตโนมัติ: session_start, menu_click, gis_action, export_excel, print_pdf, school_filter, csv_validate, executive_gate\n"
        "• ความปลอดภัยข้อมูล (Append-Only RLS): ตาราง dmc_event_logs เปิดใช้ Row Level Security อนุญาตเฉพาะการเพิ่มและอ่านข้อมูล ไม่สามารถแก้ไขหรือลบ Log ได้"
    )

    add_h2("21.2 การใช้งานหน้าจอ Telemetry Admin (Fullscreen)")
    doc.add_paragraph(
        "• การเข้าถึง: ปลดล็อกเมนู Admin -> กด 'สถิติใช้งาน (Log)' -> ยืนยันรหัสผ่าน 6547 หรือเข้าสู่ระบบด้วย Supabase Auth (RBAC) ระบบจะเปิดแดชบอร์ดแบบเต็มหน้าจอ (100vw × 100vh) ในธีมคราม–ทอง–น้ำเงิน\n"
        "• องค์ประกอบหลัก: 1) กราฟคลื่นปริมาณ Event ล่าสุด 2) การ์ดจำนวนเครื่องและเซสชัน (DMC Devices) 3) วงแหวนสัดส่วนระบบปฏิบัติการ (System Share) 4) ตาราง Recent Activities ค้นหา/กรองได้ทันที 5) กราฟ Top 8 ฟีเจอร์ยอดนิยม + ปุ่ม Export Event Log (CSV) และการ์ดอุปกรณ์ที่ใช้งานสูงสุด 4 อันดับ"
    )

    # -------------------------------------------------------------
    # CHAPTER 22: KNOWLEDGE HUB & GROUNDED Q&A
    # -------------------------------------------------------------
    add_h1("บทที่ 22: ศูนย์ความรู้ ประกาศ และคู่มือ DMC (Knowledge Hub & Admin CMS)")
    doc.add_paragraph(
        "ศูนย์ความรู้ (DMC Knowledge Hub) ออกแบบให้เป็นศูนย์กลางข้อมูลข่าวสารและระเบียบปฏิบัติสำหรับโรงเรียนมัธยมศึกษาทั้ง 45 แห่ง "
        "โดยแยกพื้นที่การทำงานออกจากหน้าแดชบอร์ดผู้บริหารอย่างชัดเจน และเชื่อมต่อฐานข้อมูล Supabase แบบ Real-time"
    )
    add_img("manual_v24_knowledge_hub.png", "หน้าต่างเต็มจอ ศูนย์ความรู้ ประกาศ และคู่มือ DMC (3 แท็บมาตรฐาน)")
    add_h2("22.1 โครงสร้าง 3 แท็บสำหรับสถานศึกษา (Public Knowledge Access)")
    doc.add_paragraph(
        "• แท็บ 1 — ประกาศ & ปฏิทินรอบจัดเก็บ (dmc_announcements): แสดงประกาศปักหมุด กำหนดวันปิดรอบจัดเก็บ DMC และลิงก์หนังสือราชการแนบ พร้อมระบบค้นหาทันที\n"
        "• แท็บ 2 — คลังคู่มือ & ลิงก์ดาวน์โหลด (dmc_docs): รวบรวมคู่มือปฏิบัติงาน แบบฟอร์ม และไฟล์มาตรฐานแยกตามหมวดหมู่และปีการศึกษา\n"
        "• แท็บ 3 — ถาม–ตอบ DMC (Grounded Q&A / dmc_faqs): คลังคำถามที่พบบ่อยพร้อมคำตอบที่สอบทานแล้วและระบุแหล่งอ้างอิงจากคู่มือ สพฐ. จริง 100%"
    )
    add_h2("22.2 ระบบจัดการหลังบ้าน Admin CMS (Stealth Admin Navigation)")
    doc.add_paragraph(
        "• เจ้าหน้าที่เขตพื้นที่ฯ สามารถปลดล็อกเมนู Admin (คลิกจุด Trigger ลับด้านล่างซ้าย หรือกด Ctrl+Shift+A) เพื่อเข้าสู่ 'จัดการ Knowledge Hub'\n"
        "• สามารถเพิ่ม แก้ไข ปักหมุด และลบประกาศ/เอกสาร/FAQ ผ่านหน้าเว็บได้ภายใน 30 วินาที โดยไม่ต้องแก้ไขโค้ดหรือ Push GitHub ใหม่"
    )

    # -------------------------------------------------------------
    # CHAPTER 23: ZERO DROPOUT ACTION LOOP & EVIDENCE PACK A4
    # -------------------------------------------------------------
    add_h1("บทที่ 23: วงจรติดตามช่วยเหลือเด็กหลุดออกจากระบบ (Zero Dropout Action Loop & Evidence Pack A4)")
    doc.add_paragraph(
        "เพื่อยกระดับระบบจากเพียง 'แดชบอร์ดแสดงสถิติ' สู่ 'เครื่องมือปฏิบัติการปิดวงจรความเสี่ยง (Closed-Loop Actionability)' "
        "DMC Hub v2.4 ได้เพิ่มโมดูล Zero Dropout Action Loop ภายในหมวดเรดาร์เตือนภัย 4 มิติ เชื่อมต่อตาราง dmc_dropout_cases บน Supabase"
    )
    add_img("manual_v24_zero_dropout_loop.png", "วงจรติดตามช่วยเหลือเด็กหลุดออกจากระบบ (Zero Dropout Action Loop) และตัวชี้วัด Impact KPI")
    add_h2("23.1 กระบวนการติดตาม 4 ขั้นตอน (4-Stage Case Workflow)")
    doc.add_paragraph(
        "1) ตรวจพบความเสี่ยง (Detected): บันทึกเคสจากเรดาร์เตือนภัย 4D โดยใช้รหัสเคสอ้างอิง (เช่น ZD-69-001) และระบุระดับชั้น/ประเภทความเสี่ยง (ไม่เก็บเลขบัตรประชาชน 13 หลัก)\n"
        "2) แจ้งประสานโรงเรียน (Notified): ส่งต่อข้อมูลให้โรงเรียนต้นทาง/ปลายทางประสานระบบดูแลช่วยเหลือ\n"
        "3) ลงพื้นที่/แนะแนว (Visited): กลุ่มส่งเสริมการจัดการศึกษาเยี่ยมบ้านหรือแนะแนวสายอาชีพ/ทุน CCT\n"
        "4) คงอยู่ในระบบสำเร็จ (Resolved): ปิดเคสพร้อมบันทึกผลลัพธ์ (คงอยู่ในระบบปกติ / ศึกษาต่อสายอาชีพ-ทวิภาคี) และคำนวณมูลค่างบรายหัวที่รักษาไว้ได้ (~3,800 บาท/คน/ปี)"
    )
    add_h2("23.2 การซิงค์ Real-time และพิมพ์หลักฐานการปฏิบัติงาน (One-Click Evidence Pack A4)")
    doc.add_paragraph(
        "• ปุ่ม 'ซิงค์ Supabase': เชื่อมต่อฐานข้อมูล dmc_dropout_cases แบบ Real-time และบันทึกลง Executive Policy Brief\n"
        "• ปุ่ม 'พิมพ์หลักฐาน A4': สร้างเอกสารรายงาน PDF ขนาด A4 พร้อมตราประทับเวลา สรุป KPI และคำรับรองธรรมาภิบาลข้อมูล PDPA-by-Design เพื่อใช้แนบตรวจราชการ/ประเมิน PA/ส่งประกวดรางวัลเลิศรัฐ"
    )

    # -------------------------------------------------------------
    # CHAPTER 24: INTERNATIONAL UX, SPATIAL EQUITY & SUPABASE AUTH RBAC
    # -------------------------------------------------------------
    add_h1("บทที่ 24: การยกระดับสู่มาตรฐานสากลและส่งประกวดนวัตกรรม (v2.4 International Standards)")
    add_h2("24.1 5-Second Executive Health Strip & Minimalist UI (Rule 5)")
    doc.add_paragraph(
        "หน้าแรกของ DMC Hub แสดงแถบสรุปสุขภาพเขตพื้นที่ฯ บนสุดเพื่อให้ผู้บริหารตอบคำถามสำคัญได้ภายใน 5 วินาทีแรก ได้แก่ จำนวนสถานศึกษาเฝ้าระวัง งบประมาณรายหัวที่เสี่ยงสูญเสีย และอัตราความสำเร็จของ Zero Dropout Loop ภายใต้ดีไซน์การ์ดไร้เส้นขอบสีและไอคอน SVG เส้นบาง (stroke-width: 1.75) ปราศจาก Emoji 100%"
    )
    add_img("manual_v24_exec_strip.png", "แถบสรุปผู้บริหาร 5 วินาทีแรก (5-Second Executive Health Strip)")
    add_h2("24.2 ดัชนีความต้องการจำเป็นพิเศษเชิงพื้นที่ (Spatial Equity Index 0–100)")
    doc.add_paragraph(
        "ระบบคำนวณคะแนนความเหลื่อมล้ำเชิงพื้นที่ (0–100) เพื่อให้ผู้บริหารจัดสรรงบประมาณแบบพุ่งเป้า (Targeted Equity) แทนการเฉลี่ยเท่ากัน โดยถ่วงน้ำหนัก 4 ปัจจัย: ระยะทางห่าง สพท. (35%) + ขนาดโรงเรียนขนาดเล็ก/เปราะบาง (25%) + สัดส่วนทุนเสมอภาค CCT (25%) + ความผันผวนประชากร 5 รอบเวลา (15%) พร้อมจัดอันดับ Top 6 โรงเรียนเป้าหมายเร่งด่วน"
    )
    add_img("manual_v24_spatial_equity.png", "ดัชนีความต้องการจำเป็นพิเศษเชิงพื้นที่ (Spatial Equity Index 0–100)")
    add_h2("24.3 ระบบยืนยันสิทธิ์ผู้ดูแลแบบคู่ขนาน (Supabase Auth RBAC + PIN Fallback)")
    doc.add_paragraph(
        "หน้าต่างยืนยันสิทธิ์ (#usageAuthModal) รองรับทั้ง 1) รหัส PIN ผู้บริหาร 4 หลัก (SHA-256) สำหรับการเข้าถึงแบบรวดเร็ว/สาธิต และ 2) แท็บ Supabase Auth (RBAC) ด้วย Email + Password เพื่อรับ JWT (Authorization: Bearer) ตรวจสอบสิทธิ์ระดับแถวบน PostgreSQL (auth.role() = 'authenticated')"
    )
    add_img("manual_v24_auth_rbac.png", "หน้าต่างยืนยันตัวตนแบบคู่ขนาน (PIN Fallback & Supabase Auth RBAC)")

    # -------------------------------------------------------------
    # CHAPTER 25: DISTRICT-AS-CONFIG & BEST PRACTICE GOVERNANCE
    # -------------------------------------------------------------
    add_h1("บทที่ 25: สถาปัตยกรรมขยายผล 245 เขตพื้นที่การศึกษา (District-as-Config Blueprint)")
    add_h2("25.1 การแยกไฟล์ตั้งค่าเขตพื้นที่ฯ (district_config.json)")
    doc.add_paragraph(
        "เพื่อพิสูจน์ความพร้อมในการขยายผลระดับประเทศ (Replicability) โครงสร้างข้อมูลเฉพาะเขต (ชื่อเขตพื้นที่ฯ, พิกัด สพท., รหัสโรงเรียน 45 แห่ง, อำเภอ และสหวิทยาเขต) ถูกแยกออกมาไว้ในไฟล์ district_config.json โดยสคริปต์ build_data.py จะอ่านค่าจาก Config นี้โดยอัตโนมัติ ทำให้ สพม./สพป. อื่นทั่วประเทศสามารถนำไฟล์ DMC CSV ของเขตตนเองมาสร้างระบบได้ทันทีโดยไม่ต้องแก้ไขโค้ดหลัก"
    )
    add_h2("25.2 กรอบธรรมาภิบาลข้อมูลและเอกสารส่งประกวด (BEST_PRACTICE_DOSSIER.md)")
    doc.add_paragraph(
        "• Zero-Overlap Architecture: ล็อกขอบเขตเฉพาะ 3 แกนหลัก (นักเรียน-งบประมาณ-GIS) ไม่นำเข้าข้อมูลครู/บุคลากร เพื่อไม่ซ้ำซ้อนกับระบบ HRMS.obec และ SCS ของ ก.ค.ศ.\n"
        "• PDPA-by-Design: ไม่จัดเก็บเลขประจำตัวประชาชน 13 หลักในทุกโมดูลและทุกตารางฐานข้อมูลคลาวด์\n"
        "• เอกสารประกอบการส่งประกวด: สรุปกรอบแนวคิด Impact Metrics และสถาปัตยกรรมทั้งหมดไว้ในไฟล์ BEST_PRACTICE_DOSSIER.md พร้อมใช้งานสำหรับการนำเสนอระดับเขตพื้นที่ฯ สพฐ. และรางวัลเลิศรัฐ (ก.พ.ร.)"
    )

    # Save document
    out_docx = "คู่มือการใช้งานระบบ_DMC_Hub_สพม_สกลนคร_ฉบับสมบูรณ์.docx"
    doc.save(out_docx)
    print(f"Document saved successfully: {out_docx}")

if __name__ == "__main__":
    create_manual()
