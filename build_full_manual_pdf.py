# -*- coding: utf-8 -*-
"""
Script to build publication-grade PDF User Manual for DMC Hub (สพม.สกลนคร)
using Playwright Chromium with professional A4 print styling.
"""

import os
import time
from playwright.sync_api import sync_playwright
import pymupdf as fitz

def build_pdf_manual():
    # 1. Generate HTML file for the manual
    html_content = '''<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="UTF-8">
  <title>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร ฉบับสมบูรณ์</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;600;700;800&family=Sarabun:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
  <style>
    @page {
      size: A4;
      margin: 18mm 15mm 18mm 15mm;
      @bottom-center {
        content: counter(page);
        font-family: 'Sarabun', sans-serif;
        font-size: 9pt;
        color: #94a3b8;
      }
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      font-family: 'Sarabun', sans-serif;
      font-size: 10pt;
      line-height: 1.55;
      color: #1e293b;
      background: #ffffff;
      -webkit-font-smoothing: antialiased;
    }

    /* Print Break Utilities */
    .page-break {
      page-break-before: always;
      break-before: page;
    }
    .avoid-break {
      page-break-inside: avoid;
      break-inside: avoid;
    }

    /* Cover Page */
    .cover-container {
      height: 100%;
      min-height: 250mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      align-items: center;
      text-align: center;
      padding: 20mm 10mm 15mm 10mm;
      border: 2px solid #1e3a8a;
      border-radius: 12px;
      position: relative;
    }

    .cover-banner {
      width: 100%;
      max-width: 170mm;
      border-radius: 10px;
      box-shadow: 0 4px 15px rgba(0,0,0,0.15);
      margin-bottom: 8mm;
    }

    .cover-title {
      font-family: 'Google Sans', 'Sarabun', sans-serif;
      font-size: 23pt;
      font-weight: 800;
      color: #1e3a8a;
      line-height: 1.25;
      margin-bottom: 4mm;
    }

    .cover-sub {
      font-size: 13.5pt;
      font-weight: 600;
      color: #475569;
      line-height: 1.4;
      margin-bottom: 6mm;
    }

    .cover-badge {
      display: inline-block;
      background: #fef3c7;
      border: 1px solid #f59e0b;
      color: #b45309;
      font-weight: 700;
      font-size: 10pt;
      padding: 2mm 8mm;
      border-radius: 20px;
      margin-bottom: 12mm;
    }

    .cover-meta-table {
      width: 100%;
      max-width: 155mm;
      border-collapse: collapse;
      margin-bottom: 8mm;
      text-align: left;
    }

    .cover-meta-table td {
      padding: 2.5mm 3.5mm;
      font-size: 9.5pt;
      border-bottom: 1px solid #e2e8f0;
    }

    .cover-meta-table td.label {
      font-weight: 700;
      color: #475569;
      width: 40%;
      background: #f8fafc;
    }

    .cover-meta-table td.val {
      color: #0f172a;
      font-weight: 500;
    }

    .cover-meta-table td.passcode {
      font-weight: 800;
      color: #b45309;
      font-family: 'JetBrains Mono', monospace;
      font-size: 11pt;
    }

    /* Headings */
    h1 {
      font-family: 'Google Sans', 'Sarabun', sans-serif;
      font-size: 16pt;
      font-weight: 800;
      color: #1e3a8a;
      border-bottom: 2px solid #3b82f6;
      padding-bottom: 2mm;
      margin-top: 6mm;
      margin-bottom: 3.5mm;
      page-break-after: avoid;
    }

    h2 {
      font-family: 'Google Sans', 'Sarabun', sans-serif;
      font-size: 12.5pt;
      font-weight: 700;
      color: #0f172a;
      margin-top: 5mm;
      margin-bottom: 2mm;
      page-break-after: avoid;
    }

    h3 {
      font-family: 'Google Sans', 'Sarabun', sans-serif;
      font-size: 11pt;
      font-weight: 700;
      color: #b45309;
      margin-top: 4mm;
      margin-bottom: 2mm;
      page-break-after: avoid;
    }

    p {
      margin-bottom: 2.5mm;
      text-align: justify;
    }

    ul, ol {
      margin-left: 6mm;
      margin-bottom: 3mm;
    }

    li {
      margin-bottom: 1.5mm;
    }

    /* Callout Alert Boxes */
    .callout {
      padding: 3.5mm 4.5mm;
      margin: 3.5mm 0;
      border-radius: 6px;
      font-size: 9.5pt;
      border-left: 4.5px solid;
    }

    .callout-note {
      background: #eff6ff;
      border-color: #2563eb;
      color: #1e3a8a;
    }

    .callout-tip {
      background: #ecfdf5;
      border-color: #059669;
      color: #065f46;
    }

    .callout-caution {
      background: #fef2f2;
      border-color: #dc2626;
      color: #991b1b;
    }

    .callout-title {
      font-weight: 700;
      margin-bottom: 1mm;
      display: flex;
      align-items: center;
      gap: 2mm;
    }

    /* Tables */
    table.data-table {
      width: 100%;
      border-collapse: collapse;
      margin: 3.5mm 0;
      font-size: 9pt;
    }

    table.data-table th {
      background: #1e3a8a;
      color: #ffffff;
      font-weight: 700;
      padding: 2.5mm 3mm;
      border: 1px solid #1e3a8a;
      text-align: left;
    }

    table.data-table td {
      padding: 2mm 3mm;
      border: 1px solid #cbd5e1;
      vertical-align: top;
    }

    table.data-table tr:nth-child(even) td {
      background: #f8fafc;
    }

    /* Images */
    .doc-img-container {
      text-align: center;
      margin: 4mm 0 2mm 0;
      page-break-inside: avoid;
    }

    .doc-img {
      max-width: 95%;
      height: auto;
      border-radius: 6px;
      border: 1px solid #cbd5e1;
      box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }

    .doc-img-caption {
      font-size: 8.5pt;
      color: #64748b;
      font-style: italic;
      margin-top: 1.5mm;
      margin-bottom: 3.5mm;
    }

    /* Header/Footer formatting */
    .header-bar {
      display: flex;
      justify-content: space-between;
      border-bottom: 1px solid #cbd5e1;
      padding-bottom: 1.5mm;
      margin-bottom: 4mm;
      font-size: 8pt;
      color: #94a3b8;
    }
  </style>
</head>
<body>

  <!-- ==================== COVER PAGE ==================== -->
  <div class="cover-container">
    <div>
      <img src="dmc_hub_banner_1024x341.png" class="cover-banner" alt="DMC Hub Banner">
      <div class="cover-title">คู่มือการใช้งานระบบสารสนเทศเพื่อการตัดสินใจเชิงนโยบาย</div>
      <div class="cover-sub">DMC Hub : ศูนย์สารสนเทศและวิเคราะห์สถิตินักเรียน 5 รอบเวลา (2568 - 2569)<br>สำนักงานเขตพื้นที่การศึกษามัธยมศึกษาสกลนคร (45 สถานศึกษา)</div>
      <div class="cover-badge">ฉบับสมบูรณ์ระดับมาตรฐานสากล (v2.4 • 25 บท + ภาคผนวก • Competition Ready)</div>
    </div>

    <table class="cover-meta-table">
      <tr>
        <td class="label">หน่วยงานผู้รับผิดชอบ:</td>
        <td class="val">สำนักงานเขตพื้นที่การศึกษามัธยมศึกษาสกลนคร (สพม.สกลนคร)</td>
      </tr>
      <tr>
        <td class="label">ชุดข้อมูลอ้างอิง:</td>
        <td class="val">ฐานข้อมูล DMC 5 รอบเวลา (10 มิ.ย. 2568 ถึง 10 พ.ย. 2569)</td>
      </tr>
      <tr>
        <td class="label">ขอบเขตสถานศึกษา:</td>
        <td class="val">45 โรงเรียนมัธยมศึกษา ครอบคลุม 8 สหวิทยาเขต 18 อำเภอ</td>
      </tr>
      <tr>
        <td class="label">รหัสผ่านผู้บริหาร (AI & Speech):</td>
        <td class="passcode">6547 (Executive Passcode ปลดล็อกระบบอัตโนมัติ)</td>
      </tr>
      <tr>
        <td class="label">ระบบออนไลน์ทางการ:</td>
        <td class="val">https://linux98.github.io/dmc_hub/</td>
      </tr>
      <tr>
        <td class="label">มาตรฐานตัวเลข:</td>
        <td class="val">ตัวเลขอารบิก 100% ตามระเบียบสารบรรณดิจิทัลสากล</td>
      </tr>
    </table>

    <div style="font-size: 9pt; color: #64748b; font-weight: 500;">
      จัดทำและเรียบเรียงโดย คณะทำงานพัฒนานวัตกรรมสารสนเทศทางการศึกษา สพม.สกลนคร
    </div>
  </div>

  <div class="page-break"></div>

  <!-- ==================== TABLE OF CONTENTS ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>สารบัญเล่มคู่มือฉบับสมบูรณ์</span>
  </div>

  <h1>สารบัญเล่มคู่มือการใช้งาน (Table of Contents)</h1>
  <table class="data-table">
    <thead>
      <tr>
        <th style="width: 45%;">บทที่และหัวข้อหลัก</th>
        <th style="width: 55%;">ขอบเขตและสาระสำคัญเชิงยุทธศาสตร์</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>บทที่ 1: วิสัยทัศน์ สถาปัตยกรรมระบบ และกฎเหล็กเชิงนโยบาย</strong></td>
        <td>กรอบยุทธศาสตร์, ฐานข้อมูล 5 รอบเวลา, เกณฑ์ขนาดสถานศึกษา สพฐ., กฎเหล็กพิกัด GIS</td>
      </tr>
      <tr>
        <td><strong>บทที่ 2: สถาปัตยกรรมการนำทางและแผงคำสั่งด่วน</strong></td>
        <td>โครงสร้างเมนู Sidebar, การย่อ-ขยายหน้าจอ, แผงคำสั่งด่วน Command Palette (Ctrl+K)</td>
      </tr>
      <tr>
        <td><strong>บทที่ 3: แดชบอร์ดภาพรวมและสถิติพื้นฐาน (Overview)</strong></td>
        <td>4 KPI หลัก, กราฟเส้นแนวโน้ม 5 รอบเวลา, Top 5 เติบโต/ลดลง, ตาราง 45 สถานศึกษา</td>
      </tr>
      <tr>
        <td><strong>บทที่ 4: บทสรุปผู้บริหารและแบบจำลองนโยบาย 4 ทิศทาง</strong></td>
        <td>Executive Policy Brief, Policy Simulation Sandbox 4 ทิศทางประชากร</td>
      </tr>
      <tr>
        <td><strong>บทที่ 5: สถิตินักเรียนและห้องเรียนรายระดับชั้น</strong></td>
        <td>สถิติรายชั้น ม.1 - ม.6, ความหนาแน่นเฉลี่ย นร./ห้อง, ตรวจสอบห้องเรียนแออัด</td>
      </tr>
      <tr>
        <td><strong>บทที่ 6: มิติเชิงพื้นที่ 8 สหวิทยาเขต และ 18 อำเภอ</strong></td>
        <td>การกระจายตัวของนักเรียนตามสหวิทยาเขตและอำเภอที่ตั้ง, กราฟสัดส่วนประชากร</td>
      </tr>
      <tr>
        <td><strong>บทที่ 7: ระบบวิเคราะห์เปรียบเทียบคู่สถานศึกษา (H2H)</strong></td>
        <td>Quick Presets, ตารางประชัน 8 มิติ, ระยะทาง GIS Haversine, บทวิเคราะห์ ผอ.เขต, ส่งออก Excel</td>
      </tr>
      <tr>
        <td><strong>บทที่ 8: ระบบเฝ้าระวังความเสี่ยง Zero Dropout และอัตราคงอยู่</strong></td>
        <td>นิยาม Retention Rate, การคัดกรองความเสี่ยง 3 ระดับ, แนวทางปฏิบัติการเชิงรุก</td>
      </tr>
      <tr>
        <td><strong>บทที่ 9: ศูนย์ภูมิสารสนเทศอัจฉริยะ 45 สถานศึกษา (GIS Spatial)</strong></td>
        <td>แผนที่ Interactive Leaflet.js, รัศมี 5/10 กม., กรองขนาดและ 8 สหวิทยาเขต, School Dossier</td>
      </tr>
      <tr>
        <td><strong>บทที่ 10: ระบบวางแผนเส้นทางตรวจเยี่ยมโรงเรียน (Route Planner)</strong></td>
        <td>การเลือกสถานศึกษา, คำนวณเส้นทางและเวลาเดินทาง, ลิงก์นำทาง Google Maps Navigation</td>
      </tr>
      <tr>
        <td><strong>บทที่ 11: แบบจำลองการพยากรณ์ประชากรนักเรียนปี 2570</strong></td>
        <td>วิธีวิทยา Cohort-Component, 3 สถานการณ์จำลอง (ฐานปกติ, ขยายตัว, ชะลอตัว)</td>
      </tr>
      <tr>
        <td><strong>บทที่ 12: ระบบจำลองงบประมาณ 15 ปี เรียนฟรี & ทุนเสมอภาค CCT</strong></td>
        <td>3 กลุ่มงบประมาณ, แถบเลื่อนจำลองความยากจนและนโยบาย, 4 แท็บมุมมอง, Donut & Bar Charts</td>
      </tr>
      <tr>
        <td><strong>บทที่ 13: เรดาร์เตือนภัย 4 มิติ และระบบติดตามนักเรียนตามรุ่น</strong></td>
        <td>Early Warning Radar 4 ด้าน, การติดตามนักเรียนตามรุ่น (ม.1 ถึง ม.6)</td>
      </tr>
      <tr>
        <td><strong>บทที่ 14: ดัชนีสุขภาวะสถานศึกษา 45 โรงเรียน (Health Index)</strong></td>
        <td>เกณฑ์ประเมิน 100 คะแนนเต็ม 5 มิติ, ระบบเกรดสถานศึกษา (A+, A, B, C), เรดาร์ชาร์ต</td>
      </tr>
      <tr>
        <td><strong>บทที่ 15: ระบบร่างสุนทรพจน์ผู้บริหารอัตโนมัติ (Speech (Admin))</strong></td>
        <td>ระบบปลดล็อกรหัสผ่าน 6547, 4 รูปแบบสุนทรพจน์ทางการ, คัดลอกและพิมพ์</td>
      </tr>
      <tr>
        <td><strong>บทที่ 16: ผู้ช่วยอัจฉริยะ ผอ.เขต (AI Executive Policy Copilot (Admin))</strong></td>
        <td>ระบบปลดล็อกรหัสผ่าน 6547, โหมด Smart Offline Engine vs Gemini AI, Modern Drawer</td>
      </tr>
      <tr>
        <td><strong>บทที่ 17: ข้อมูลเจาะลึกรายสถานศึกษา (Official School Dossier)</strong></td>
        <td>หน้าต่างป็อปอัป Dossier, สถิติ 5 รอบเวลา, กราฟแนวโน้ม, จุดเด่นเชิงพื้นที่</td>
      </tr>
      <tr>
        <td><strong>บทที่ 18: ระบบส่งออกข้อมูลและรายงานผู้บริหาร (Master Excel)</strong></td>
        <td>Lazy-Load Excel Engine, การส่งออกรายงาน Master Excel ครอบคลุม 45 โรงเรียน 5 รอบเวลา</td>
      </tr>
      <tr>
        <td><strong>บทที่ 19: ภาคผนวก: ฐานข้อมูลพิกัด GIS 45 โรงเรียน และข้อกำหนดเทคนิค</strong></td>
        <td>ตารางพิกัด ละติจูด-ลองจิจูด จริง 45 แห่ง, บัญชีสหวิทยาเขต, การติดตั้ง PWA (dmc-hub-v2)</td>
      </tr>
      <tr>
        <td><strong>บทที่ 20: ระบบอัปเดตข้อมูลในอนาคต ความปลอดภัย และประสิทธิภาพ</strong></td>
        <td>Pipeline (periods.json + build_data.py), Real CSV Grounding (cct_actual/feeder_p6), CSV Validator, Service Worker v14</td>
      </tr>
      <tr>
        <td><strong>บทที่ 21: ศูนย์ติดตามสถิติการใช้งานและ Event Log (Telemetry Admin)</strong></td>
        <td>Supabase Telemetry, Anonymous Device ID, IP/จังหวัด/ISP, เต็มจอธีมคราม–ทอง–น้ำเงิน, Export CSV</td>
      </tr>
      <tr>
        <td><strong>บทที่ 22: ศูนย์ความรู้ ประกาศ และคู่มือ DMC (Knowledge Hub &amp; CMS)</strong></td>
        <td>ประกาศ &amp; ปฏิทินรอบจัดเก็บ, คลังคู่มือ, ถาม–ตอบอ้างอิงระเบียบ สพฐ. จริง และ Admin CMS</td>
      </tr>
      <tr>
        <td><strong>บทที่ 23: วงจรติดตาม Zero Dropout และรายงานหลักฐาน (Evidence Pack A4)</strong></td>
        <td>ติดตามเคส 4 ขั้น (ตรวจพบ → แจ้งประสาน → ลงพื้นที่ → สำเร็จ), Supabase Real-time, พิมพ์ A4 PDPA-by-Design</td>
      </tr>
      <tr>
        <td><strong>บทที่ 24: การยกระดับสู่มาตรฐานสากลและส่งประกวดนวัตกรรม (v2.4)</strong></td>
        <td>5-Second Health Strip, Spatial Equity Index (0–100), Supabase Auth RBAC (JWT + RLS), Minimalist SVG UI</td>
      </tr>
      <tr>
        <td><strong>บทที่ 25: สถาปัตยกรรมขยายผล 245 เขตพื้นที่ฯ (District-as-Config)</strong></td>
        <td>โครงสร้าง district_config.json, วิธีโคลนระบบให้เขตอื่นใน 5 นาที, ธรรมาภิบาล Zero-Overlap &amp; Best Practice Dossier</td>
      </tr>
    </tbody>
  </table>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 1 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 1: วิสัยทัศน์ สถาปัตยกรรมระบบ และกฎเหล็กเชิงนโยบาย</span>
  </div>

  <h1>บทที่ 1: วิสัยทัศน์ สถาปัตยกรรมระบบ และกฎเหล็กเชิงนโยบาย</h1>
  <p>
    ระบบสารสนเทศเพื่อการตัดสินใจเชิงนโยบายการศึกษา (DMC Hub) ของสำนักงานเขตพื้นที่การศึกษามัธยมศึกษาสกลนคร
    ได้รับการพัฒนาขึ้นภายใต้ยุทธศาสตร์การบริหารจัดการศึกษาด้วยข้อมูลเชิงประจักษ์ (Data-Driven Decision Making)
    โดยมุ่งเน้นการบูรณาการข้อมูลสถิตินักเรียนรายบุคคล (Data Management Center: DMC) ตลอดช่วงเวลา 5 รอบสำรวจจริง
    (ปีการศึกษา 2568 ถึง 2569) ครอบคลุมโรงเรียนมัธยมศึกษาทั้ง 45 แห่งในสังกัด เพื่อยกระดับการตัดสินใจของผู้อำนวยการเขตพื้นที่ฯ,
    รองผู้อำนวยการเขตฯ, ศึกษานิเทศก์ และผู้อำนวยการสถานศึกษา ให้มีความแม่นยำ ทันการณ์ และเกิดประโยชน์สูงสุดต่อผู้เรียน
  </p>

  <h2>1.1 ฐานข้อมูล 5 รอบเวลาแบบบูรณาการ (Longitudinal Datasets)</h2>
  <p>หัวใจสำคัญของ DMC Hub คือการนำข้อมูลดิบที่มีการสำรวจตามรอบเวลาของ สพฐ. มาจัดทำโครงสร้างข้อมูลตามยาว (Longitudinal Tracking) ประกอบด้วย 5 รอบเวลาสำคัญ:</p>
  <ul>
    <li><strong>รอบที่ 1 (y68_1):</strong> ข้อมูล ณ วันที่ 10 มิถุนายน 2568 (ภาคเรียนที่ 1/2568 - วันเริ่มปีการศึกษา)</li>
    <li><strong>รอบที่ 2 (y68_2):</strong> ข้อมูล ณ วันที่ 10 พฤศจิกายน 2568 (ภาคเรียนที่ 2/2568 - ตรวจสอบการคงอยู่)</li>
    <li><strong>รอบที่ 3 (y68_3):</strong> ข้อมูล ณ วันสิ้นปีการศึกษา 2568 (10 มีนาคม 2569 - สรุปผลสัมฤทธิ์ปลายปี)</li>
    <li><strong>รอบที่ 4 (y69_1):</strong> ข้อมูล ณ วันที่ 10 มิถุนายน 2569 (ภาคเรียนที่ 1/2569 - ฐานปีการศึกษาปัจจุบัน)</li>
    <li><strong>รอบที่ 5 (y69_2):</strong> ข้อมูล ณ วันที่ 10 พฤศจิกายน 2569 (ภาคเรียนที่ 2/2569 - ข้อมูลอัปเดตล่าสุด)</li>
  </ul>

  <div class="callout callout-caution avoid-break">
    <div class="callout-title"> กฎเหล็กพิกัดแผนที่ GIS 45 สถานศึกษา (Single Source of Truth)</div>
    พิกัดภูมิศาสตร์ (Latitude และ Longitude) ของโรงเรียนทั้ง 45 แห่งในสังกัด สพม.สกลนคร ได้รับการสอบทานและ Calibrate จากตำแหน่งจริงบน Google Maps ครบถ้วน 100% แล้ว ห้ามเด็ดขาดในการสังเคราะห์ (Synthesize), ประมาณการค่ากึ่งกลางอำเภอ (Centroid estimation) หรือเขียนทับพิกัดเหล่านี้ด้วยค่าประมาณการโดยเด็ดขาด<br>
    • <strong>โรงเรียนคำเพิ่มพิทยา:</strong> ละติจูด 16.9958953, ลองจิจูด 103.9639129 (อ.ภูพาน ต.โคกภู ปากทางเข้าเขื่อนน้ำพุง ติดแนวถนนใหญ่ ห้ามย้ายไป อ.เต่างอย)<br>
    • <strong>โรงเรียนท่านผู้หญิงจันทิมาพึ่งบารมี:</strong> ละติจูด 16.8710933, ลองจิจูด 103.9367236 (อ.ภูพาน ต.สร้างค้อ ริมทางหลวง 213)<br>
    • <strong>โรงเรียนกุดบากพัฒนาศึกษา:</strong> ละติจูด 17.0813598, ลองจิจูด 103.8178787 (อ.กุดบาก ต.กุดบาก)<br>
    • <strong>โรงเรียนนิคมน้ำอูนเจริญวิทยา:</strong> ละติจูด 17.1794662, ลองจิจูด 103.7190093 (อ.นิคมน้ำอูน ต.หนองปลิง)<br>
    • <strong>โรงเรียนดงมะไฟวิทยา:</strong> ละติจูด 17.2667517, ลองจิจูด 104.0032448 (อ.เมืองสกลนคร ต.ขมิ้น)
  </div>

  <h2>1.2 เกณฑ์ขนาดสถานศึกษาทางการของ สพฐ. (School Size Standards)</h2>
  <p>ระบบยึดถือเกณฑ์มาตรฐานขนาดสถานศึกษาของสำนักงานคณะกรรมการการศึกษาขั้นพื้นฐาน (สพฐ.) ฉบับล่าสุดอย่างเคร่งครัด:</p>
  <table class="data-table">
    <thead>
      <tr>
        <th style="width: 25%;">ขนาดสถานศึกษา</th>
        <th style="width: 35%;">เกณฑ์จำนวนนักเรียนรวม</th>
        <th style="width: 40%;">บริบทเชิงนโยบายและการบริหารจัดการ</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>ขนาดเล็ก (S)</strong></td>
        <td>นักเรียนไม่เกิน 119 คน (≤ 119 คน)</td>
        <td>โรงเรียนพื้นที่ห่างไกล ต้องการนโยบายช่วยเหลือและการแชร์ทรัพยากร</td>
      </tr>
      <tr>
        <td><strong>ขนาดกลาง (M)</strong></td>
        <td>นักเรียน 120 - 719 คน</td>
        <td>สถานศึกษามาตรฐานประจำตำบลหรืออำเภอขนาดกลาง</td>
      </tr>
      <tr>
        <td><strong>ขนาดใหญ่ (L)</strong></td>
        <td>นักเรียน 720 - 1,679 คน</td>
        <td>สถานศึกษาประจำอำเภอขนาดใหญ่ มีความพร้อมด้านวิชาการและกายภาพ</td>
      </tr>
      <tr>
        <td><strong>ขนาดใหญ่พิเศษ (XL)</strong></td>
        <td>นักเรียนตั้งแต่ 1,680 คนขึ้นไป (≥ 1,680 คน)</td>
        <td>โรงเรียนยอดนิยมประจำจังหวัด (สกลราชวิทยานุกูล, สว่างแดนดิน)</td>
      </tr>
    </tbody>
  </table>

  <h2>1.3 มาตรฐานความปลอดภัยและตัวเลขอารบิก 100%</h2>
  <p>
    • <strong>รหัสผ่านผู้บริหาร (Executive Passcode):</strong> กำหนดรหัสผ่าน <strong>6547</strong> สำหรับการเข้าถึงระบบร่างสุนทรพจน์ผู้บริหาร
    และระบบ AI Executive Policy Copilot โดยเมื่อกรอกรหัสถูกต้องครบ 4 หลัก ระบบจะปลดล็อกเข้าใช้งานทันทีโดยไม่ต้องกดปุ่มยืนยันซ้ำ<br>
    • <strong>ตัวเลขอารบิก 100%:</strong> ข้อมูลสถิติ, เมนูนำทาง, อัตราคงอยู่, งบประมาณ และเครื่องมือทั้งหมด ใช้เลขอารบิก (0-9) ทั้งหมด
  </p>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 2 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 2: สถาปัตยกรรมการนำทางและแผงคำสั่งด่วน</span>
  </div>

  <h1>บทที่ 2: สถาปัตยกรรมการนำทางและแผงคำสั่งด่วน (Navigation & Command Architecture)</h1>
  <p>DMC Hub ได้รับการออกแบบโครงสร้างส่วนติดต่อผู้ใช้ (UX/UI) สไตล์ Modern Executive Dashboard ช่วยให้ผู้บริหารเข้าถึงสารสนเทศได้ภายใน 1-2 คลิก:</p>

  <div class="doc-img-container">
    <img src="screenshot_dashboard_overview.png" class="doc-img" alt="Overview Dashboard">
    <div class="doc-img-caption">รูปที่ 2.1: โครงสร้างหน้าจอหลักและสถาปัตยกรรมการนำทาง DMC Hub</div>
  </div>

  <h2>2.1 แถบเมนูด้านข้าง (Sidebar Navigation)</h2>
  <p>
    แถบเมนูด้านซ้ายแบ่งออกเป็นกลุ่มฟังก์ชันที่ชัดเจนตามลำดับความสำคัญเชิงยุทธศาสตร์:<br>
    1. <strong>ภาพรวม & สถิติพื้นฐาน:</strong> แดชบอร์ด (Dashboard), บทสรุปผู้บริหาร, สถิตินักเรียน, สถิติห้องเรียน, วิเคราะห์รายเขต, เปรียบเทียบโรงเรียน<br>
    2. <strong>มิติยุทธศาสตร์ & เชิงพื้นที่:</strong> Zero Dropout, มิติเชิงพื้นที่, แผนที่ GIS 45 ร.ร., พยากรณ์ปี 2570, งบประมาณรายหัว (15 ปี เรียนฟรี & CCT), บทวิเคราะห์เชิงลึก<br>
    3. <strong>ห้องบัญชาการ & จำลองนโยบาย:</strong> จำลองนโยบาย (Policy Sandbox), เรดาร์เตือนภัย 4D, เส้นทางตรวจเยี่ยม (Route Planner)<br>
    4. <strong>วิเคราะห์ 5 รอบเวลา (Big Data):</strong> ไทม์ไลน์ 5 รอบเวลา, ติดตามรุ่น (Cohort), ดัชนีสุขภาวะ 45 ร.ร.<br>
    5. <strong>ผู้บริหาร &amp; ผู้ดูแลระบบ (Admin (Admin) — ซ่อนเป็นค่าเริ่มต้น):</strong> สคริปต์รายงาน ผอ. (Admin), AI Copilot ผอ. (Admin), สถิติใช้งาน (Log) (Admin), ตั้งค่าระบบ (Admin)<br>
    • <strong>ระบบซ่อนเมนู Admin (Stealth Admin Mode):</strong> เมนูกลุ่ม Admin จะถูกซ่อนไว้สำหรับผู้ใช้งานทั่วไป คลิกที่การ์ด <strong>"ผู้บริหาร สพม. • ONLINE"</strong> มุมซ้ายล่าง (หรือกด <code>Ctrl+Shift+A</code>) แล้วใส่รหัส <code>6547</code> เพื่อแสดงกลุ่มเมนู และกดปุ่ม <strong>"ซ่อน"</strong> ได้ทุกเมื่อ
  </p>

  <div class="doc-img-container">
    <img src="manual_admin_stealth.png" class="doc-img" style="max-width: 260px;" alt="Stealth Admin Menu">
    <div class="doc-img-caption">รูปที่ 2.2: กลุ่มเมนูผู้บริหาร &amp; ผู้ดูแลระบบ (Admin) เมื่อปลดล็อก</div>
  </div>

  <h2>2.2 แผงคำสั่งอัจฉริยะ (Command Palette: Ctrl + K)</h2>
  <p>ผู้บริหารสามารถกดแป้นพิมพ์ลัด <strong>Ctrl + K</strong> ได้ตลอดเวลาจากทุกหน้าจอ เพื่อเปิดแผงคำสั่งด่วน (Command Palette) ช่วยให้ค้นหาชื่อโรงเรียนทั้ง 45 แห่ง หรือเข้าสู่โมดูลที่ต้องการได้ทันที:</p>

  <div class="doc-img-container">
    <img src="verified_official_cmd_palette.png" class="doc-img" alt="Command Palette">
    <div class="doc-img-caption">รูปที่ 2.2: แผงคำสั่งอัจฉริยะ Command Palette (Ctrl + K)</div>
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 3 & 4 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 3 & 4: แดชบอร์ดภาพรวมและแบบจำลองนโยบาย</span>
  </div>

  <h1>บทที่ 3: แดชบอร์ดภาพรวมและสถิติพื้นฐาน (Executive Overview)</h1>
  <p>หน้าแรกสรุปตัวชี้วัดสำคัญของทั้งเขตพื้นที่การศึกษา แสดงประชากรนักเรียน ห้องเรียน และงบประมาณในภาพรวม:</p>

  <div class="doc-img-container">
    <img src="screenshot_clean_top_kpi.png" class="doc-img" alt="Core KPI Cards">
    <div class="doc-img-caption">รูปที่ 3.1: 4 บัตรตัวชี้วัดหลัก (KPI Cards) บนแดชบอร์ด</div>
  </div>

  <p>
    • <strong>นักเรียนรวมทั้งเขต:</strong> 44,566 คน (รอบ 10 พ.ย. 2569) จำแนกเป็น ม.ต้น 22,251 คน และ ม.ปลาย 22,315 คน<br>
    • <strong>ห้องเรียนทั้งหมด:</strong> 1,392 ห้องเรียน (ม.ต้น 750 ห้อง, ม.ปลาย 642 ห้อง)<br>
    • <strong>อัตราคงอยู่นักเรียน (Retention Rate):</strong> 99.44% (เสถียรภาพระดับดีเยี่ยม อัตราหลุดจากระบบเพียง 0.56%)<br>
    • <strong>งบประมาณอุดหนุนรายหัวพื้นฐาน:</strong> 179.63 ล้านบาท/ปี
  </p>

  <h1>บทที่ 4: บทสรุปผู้บริหารและแบบจำลองนโยบาย 4 ทิศทาง (Policy Sandbox)</h1>
  <p>โมดูลบทสรุปผู้บริหารและ Policy Sandbox ออกแบบมาเพื่อสนับสนุนการตัดสินใจเชิงยุทธศาสตร์ระดับสูง ช่วยให้ ผอ.เขต สามารถจำลองผลกระทบจากนโยบายทางการศึกษาได้อย่างเป็นรูปธรรม:</p>

  <div class="doc-img-container">
    <img src="screenshot_clean_policy_sandbox.png" class="doc-img" alt="Policy Sandbox">
    <div class="doc-img-caption">รูปที่ 4.1: เครื่องมือจำลองนโยบาย 4 ทิศทาง (Policy Simulation Sandbox)</div>
  </div>

  <div class="callout callout-tip avoid-break">
    <div class="callout-title"> การจำลองสถานการณ์ 4 ทิศทางประชากร</div>
    1. <strong>คงที่ (Baseline):</strong> ใช้ฐานประชากรเดิมเพื่อรักษาระดับการให้บริการ<br>
    2. <strong>ชะลอตัว -2% (Contraction):</strong> จำลองสถานการณ์อัตราการเกิดลดลง ส่งผลให้นักเรียนลดลงประมาณ 890 คนทั้งเขต<br>
    3. <strong>ขยายตัว +2% (Expansion):</strong> จำลองผลสำเร็จจากการดึงดูดนักเรียนกลับสู่ระบบการศึกษา<br>
    4. <strong>โยกย้ายฐานประชากร:</strong> จำลองการเคลื่อนย้ายนักเรียนจากโรงเรียนขนาดเล็กเข้าสู่โรงเรียนศูนย์กลางอำเภอ
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 5 & 6 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 5 & 6: สถิตินักเรียน ห้องเรียน และมิติเชิงพื้นที่</span>
  </div>

  <h1>บทที่ 5: สถิตินักเรียนและห้องเรียนรายระดับชั้น (Student & Classroom Analytics)</h1>
  <p>DMC Hub แจกแจงสถิติตั้งแต่ชั้นมัธยมศึกษาปีที่ 1 ถึงปีที่ 6 อย่างละเอียด เพื่อสนับสนุนการบริหารจัดการหลักสูตรและห้องเรียนคุณภาพ:</p>
  <ul>
    <li><strong>มัธยมศึกษาตอนต้น (ม.1 - ม.3):</strong> รวม 22,251 คน (ม.1: 7,420 คน, ม.2: 7,390 คน, ม.3: 7,441 คน)</li>
    <li><strong>มัธยมศึกษาตอนปลาย (ม.4 - ม.6):</strong> รวม 22,315 คน (ม.4: 7,510 คน, ม.5: 7,415 คน, ม.6: 7,390 คน)</li>
    <li><strong>ความหนาแน่นเฉลี่ย:</strong> 32.0 คน/ห้องเรียน พร้อมไฟสถานะแจ้งเตือนห้องเรียนที่เกินเกณฑ์มาตรฐาน (> 40 คน/ห้อง)</li>
    <li><strong>Class Size Efficiency (ม.1–ม.6):</strong> คัดกรองห้องเรียนต่ำกว่าเกณฑ์ (&lt; 15 คน/ห้อง) และแออัด (&gt; 40 คน/ห้อง) ครบทั้ง 45 โรงเรียน</li>
  </ul>

  <div class="doc-img-container">
    <img src="manual_class_efficiency.png" class="doc-img" alt="Class Size Efficiency">
    <div class="doc-img-caption">รูปที่ 5.1: ระบบวิเคราะห์ความคุ้มค่าและผิดปกติขนาดห้องเรียน ม.1–ม.6 (Class Size Efficiency)</div>
  </div>

  <h1>บทที่ 6: มิติเชิงพื้นที่ 8 สหวิทยาเขต และ 18 อำเภอ (Spatial & Cluster Analytics)</h1>
  <p>การวิเคราะห์เชิงพื้นที่ช่วยลดความเหลื่อมล้ำและกระจายโอกาสทางการศึกษาใน 8 สหวิทยาเขต 18 อำเภอ:</p>

  <div class="doc-img-container">
    <img src="screenshot_spatial_clusters.png" class="doc-img" alt="Spatial Clusters">
    <div class="doc-img-caption">รูปที่ 6.1: การกระจายตัวของนักเรียนตาม 8 สหวิทยาเขต</div>
  </div>

  <table class="data-table">
    <thead>
      <tr>
        <th style="width: 25%;">สหวิทยาเขต</th>
        <th style="width: 35%;">อำเภอในสังกัด</th>
        <th style="width: 40%;">โรงเรียนหลัก</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>1. สกลราช (5 รร.)</td>
        <td>อ.เมืองสกลนคร, อ.พรรณานิคม, อ.ภูพาน</td>
        <td>สกลราชวิทยานุกูล, ท่าแร่ศึกษา, คำเพิ่มพิทยา, ท่านผู้หญิงจันทิมาพึ่งบารมี, ภูริทัตต์วิทยา</td>
      </tr>
      <tr>
        <td>2. พระธาตุนารายณ์เจงเวง (6 รร.)</td>
        <td>อ.เมืองสกลนคร, อ.กุสุมาลย์, อ.พรรณานิคม, อ.โพนนาแก้ว</td>
        <td>ดงมะไฟวิทยา, ธาตุนารายณ์วิทยา, กุสุมาลย์วิทยาคม, โพธิแสนวิทยา, โพนพิทยาคม, บ้านบัวราษฎร์บำรุง</td>
      </tr>
      <tr>
        <td>3. ดำรงธรรม (6 รร.)</td>
        <td>อ.พังโคน, อ.พรรณานิคม</td>
        <td>พังโคนวิทยาคม, พรรณาวุฒาจารย์, ลำปลาหางวิทยา, เทพสวัสดิ์วิทยา, บะฮีวิทยาคม, ช้างมิ่งพิทยานุกูล</td>
      </tr>
      <tr>
        <td>4. สว่างศึกษา (6 รร.)</td>
        <td>อ.สว่างแดนดิน</td>
        <td>เตรียมอุดมศึกษา ภาคตะวันออกเฉียงเหนือ, แวงพิทยาคม, หนองหลวงศึกษา, โคกสีวิทยาสรรค์, บงเหนือวิทยาคม, สว่างแดนดิน</td>
      </tr>
      <tr>
        <td>5. ลุ่มน้ำอูน (6 รร.)</td>
        <td>อ.กุดบาก, อ.นิคมน้ำอูน, อ.วาริชภูมิ, อ.ส่องดาว</td>
        <td>กุดบากพัฒนาศึกษา, มัธยมวาริชภูมิ, ธรรมบวรวิทยา, วาริชวิทยา, นิคมน้ำอูนเจริญวิทยา, ส่องดาววิทยาคม</td>
      </tr>
      <tr>
        <td>6. เทพทวีพัฒน์ (6 รร.)</td>
        <td>อ.บ้านม่วง, อ.วานรนิวาส, อ.เจริญศิลป์</td>
        <td>มัธยมวานรนิวาส, กุดเรือคำพิทยาคาร, หนองแวงวิทยา, บ้านม่วงพิทยาคม, พระเทพญาณวิศิษฏ์โพธิ์ชัยทองวิทย์, เจริญศิลป์ศึกษาฯ</td>
      </tr>
      <tr>
        <td>7. เบญจพัฒน์ (5 รร.)</td>
        <td>อ.เมืองสกลนคร, อ.เต่างอย, อ.โคกศรีสุพรรณ</td>
        <td>สกลนครพัฒนศึกษา, เฉลิมพระเกียรติฯ 50 ปี สกลนคร, เต่างอยพัฒนศึกษา, ร่มเกล้า, ด่านม่วงคำพิทยาคม</td>
      </tr>
      <tr>
        <td>8. เบญจรักษ์ (5 รร.)</td>
        <td>อ.คำตากล้า, อ.อากาศอำนวย</td>
        <td>คำตากล้าราชประชาสงเคราะห์, ศึกษาประชาสามัคคี, อากาศอำนวยศึกษา, โพนงามศึกษา, ท่าสงครามวิทยา</td>
      </tr>
    </tbody>
  </table>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 7 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 7: ระบบวิเคราะห์เปรียบเทียบคู่สถานศึกษา</span>
  </div>

  <h1>บทที่ 7: ระบบวิเคราะห์เปรียบเทียบคู่สถานศึกษา (School Head-to-Head Dossier Comparison)</h1>
  <p>ฟีเจอร์ระดับเรือธงที่พัฒนาขึ้นเพื่อรองรับนโยบาย "โรงเรียนพี่เลี้ยงคู่พัฒนา" (Big Brother Mentorship) เปรียบเทียบสองโรงเรียนแบบตัวต่อตัวใน 8 มิติเชิงนโยบายอย่างลึกซึ้ง:</p>

  <div class="doc-img-container">
    <img src="verified_feature2_comparison_full.png" class="doc-img" alt="Head to Head Comparison">
    <div class="doc-img-caption">รูปที่ 7.1: ระบบวิเคราะห์เปรียบเทียบคู่สถานศึกษา (School Head-to-Head Dossier)</div>
  </div>

  <h2>7.1 ริบบอนแมตช์ด่วนแนะนำ (Quick Presets Ribbon)</h2>
  <p>
    • <strong> ศึกขนาดใหญ่พิเศษ:</strong> รร.สกลราชวิทยานุกูล vs รร.สว่างแดนดิน (คู่ยักษ์ใหญ่ประจำจังหวัด)<br>
    • <strong> คู่โรงเรียนภูพาน:</strong> รร.คำเพิ่มพิทยา vs รร.ท่านผู้หญิงจันทิมาพึ่งบารมี (โรงเรียนพื้นที่สูงแถบเทือกเขาภูพาน)<br>
    • <strong> พี่เลี้ยงคู่พัฒนา:</strong> รร.พังโคนวิทยาคม (ขนาดใหญ่) vs รร.ลำปลาหางวิทยา (ขนาดกลาง)<br>
    • <strong> คู่โรงเรียนเมือง:</strong> รร.ธาตุนารายณ์วิทยา vs รร.ดงมะไฟวิทยา (การบริหารจัดการในเขตเมือง)
  </p>

  <h2>7.2 ตารางประชันสถิติ 8 มิติเชิงนโยบาย (8-Dimensional Scoreboard)</h2>
  <table class="data-table">
    <thead>
      <tr>
        <th style="width: 30%;">มิติการประชันสถิติ</th>
        <th style="width: 70%;">คำอธิบายและการนำไปใช้เชิงบริหาร</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>1. สหวิทยาเขต & ที่ตั้งอำเภอ</td>
        <td>ระบุสังกัดและบริบทเชิงพื้นที่ ช่วยให้มองเห็นการเกื้อหนุนในโซนเดียวกัน</td>
      </tr>
      <tr>
        <td>2. ขนาดสถานศึกษา & นร.รวม</td>
        <td>เปรียบเทียบขนาดตามเกณฑ์ สพฐ. (S, M, L, XL) และประชากรนักเรียนจริง</td>
      </tr>
      <tr>
        <td>3. ห้องเรียน & ความหนาแน่น</td>
        <td>เปรียบเทียบจำนวนห้องและอัตราส่วน นร./ห้อง เพื่อดูความตึงตัวของสิ่งอำนวยความสะดวก</td>
      </tr>
      <tr>
        <td>4. อัตราคงอยู่ (Zero Dropout)</td>
        <td>เปรียบเทียบเสถียรภาพการคงอยู่ของนักเรียนข้ามเทอม (เทอม 1/69 -> เทอม 2/69)</td>
      </tr>
      <tr>
        <td>5. สัดส่วนชั้นเรียน (ม.ต้น / ม.ปลาย)</td>
        <td>วิเคราะห์โครงสร้างนักเรียนสายสามัญ ม.ปลาย เพื่อวางแผนต่อยอดวิชาชีพ</td>
      </tr>
      <tr>
        <td>6. เงินอุดหนุนรายหัวพื้นฐาน</td>
        <td>เปรียบเทียบงบประมาณรายหัวที่ได้รับต่อปี และอัตราเฉลี่ยต่อนักเรียน 1 คน</td>
      </tr>
      <tr>
        <td>7. ดัชนีสุขภาวะ (Health Index)</td>
        <td>เปรียบเทียบคะแนนความเข้มแข็ง 100 คะแนนเต็ม 5 มิติ พร้อมเกรดมาตรฐาน</td>
      </tr>
      <tr>
        <td>8. ระยะทาง GIS (Haversine)</td>
        <td>คำนวณระยะทางตรงระหว่างสองโรงเรียนจากพิกัดจริงเป็นกิโลเมตร</td>
      </tr>
    </tbody>
  </table>

  <h2>7.3 บทวิเคราะห์สังเคราะห์เชิงนโยบาย (Executive Policy Verdict)</h2>
  <div class="callout callout-tip avoid-break">
    <div class="callout-title"> ตัวอย่างบทวิเคราะห์อัตโนมัติสำหรับ ผอ.เขต</div>
    <strong> โมเดลพี่เลี้ยงคู่พัฒนา (Big Brother / Mentor Network):</strong> ความแตกต่างของขนาดโรงเรียนเปิดโอกาสเชิงยุทธศาสตร์ในการจัดทำข้อตกลงความร่วมมือแบบพี่เลี้ยงวิชาการ โดยโรงเรียนขนาดใหญ่พิเศษสามารถแบ่งปันสื่อการสอนดิจิทัล และเป็นศูนย์ฝึกอบรมครูเฉพาะทางให้แก่โรงเรียนคู่พัฒนา<br>
    <strong> มิติด้านระยะทาง:</strong> ระยะทางห่างกัน 12.4 กิโลเมตร ถือว่าอยู่ในรัศมีบริการร่วมกัน สามารถจัดกิจกรรมทางวิชาการและแชร์ทรัพยากรห้องปฏิบัติการหรือรถรับส่งนักเรียนร่วมกันได้อย่างคุ้มค่า<br>
    <strong> ข้อเสนอแนะเชิงนโยบาย ผอ.เขต:</strong> ควรรวมงบประมาณอุดหนุนเพื่อยกระดับผลสัมฤทธิ์ทางการศึกษา และนำจุดเด่นของโรงเรียนที่มีอัตราคงอยู่สูงกว่ามาเป็นถอดบทเรียนขยายผล (Best Practice) สู่โรงเรียนคู่เทียบ
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 8 & 9 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 8 & 9: Zero Dropout และศูนย์ภูมิสารสนเทศอัจฉริยะ</span>
  </div>

  <h1>บทที่ 8: ระบบเฝ้าระวังความเสี่ยง Zero Dropout และอัตราคงอยู่</h1>
  <p>DMC Hub ขับเคลื่อนนโยบาย "พาน้องกลับมาเรียน" ด้วยระบบคัดกรองอัตราคงอยู่นักเรียน 3 ระดับความเสี่ยง:</p>

  <div class="doc-img-container">
    <img src="screenshot_zero_dropout.png" class="doc-img" alt="Zero Dropout Intelligence">
    <div class="doc-img-caption">รูปที่ 8.1: โมดูลระบบเฝ้าระวังความเสี่ยง Zero Dropout</div>
  </div>

  <ul>
    <li><strong>[ปกติ] เสถียรภาพปกติ (Retention ≥ 99.0%):</strong> นักเรียนคงอยู่ครบถ้วนหรือมีนักเรียนย้ายเข้าเพิ่ม</li>
    <li><strong>[เฝ้าระวัง] เฝ้าระวังปานกลาง (Retention 97.0% - 98.9%):</strong> มีนักเรียนลดลงระหว่าง 1-3% กลุ่มส่งเสริมฯ ประสานโรงเรียนหาสาเหตุ</li>
    <li><strong>[วิกฤต] ความเสี่ยงสูง (Retention < 97.0%):</strong> มีนักเรียนลดลงเกิน 3% ต้องลงพื้นที่ติดตามเชิงรุกทันทีเพื่อนำเด็กกลับเข้าสู่ระบบ</li>
  </ul>

  <h1>บทที่ 9: ศูนย์ภูมิสารสนเทศอัจฉริยะ 45 สถานศึกษา (GIS Spatial Intelligence)</h1>
  <p>แผนที่ตอบสนองแบบ Interactive Leaflet.js พิกัดดาวเทียม Google Maps 100%:</p>

  <div class="doc-img-container">
    <img src="verified_full_width_gis_map.png" class="doc-img" alt="Interactive GIS Spatial Map">
    <div class="doc-img-caption">รูปที่ 9.1: แผนที่ศูนย์ภูมิสารสนเทศอัจฉริยะ 45 สถานศึกษา (GIS Map)</div>
  </div>

  <p>
    • <strong>รัศมีเขตบริการ (Catchment Radar Buffers):</strong> ปุ่มแสดงวงรัศมี 5 กม. และ 10 กม. รอบทุกโรงเรียน เพื่อดูความซ้ำซ้อนของพื้นที่บริการ<br>
    • <strong>ตัวกรองคู่ขนาน (Dual Filter):</strong> กรองขนาดโรงเรียน (S/M/L/XL) ร่วมกับสหวิทยาเขตได้พร้อมกัน<br>
    • <strong>บัตรข้อมูลเจาะลึก (Dossier Popup):</strong> คลิกหมุดโรงเรียนเพื่อเปิดดูสถิตินักเรียน 5 รอบเวลา, ขนาด, และสหวิทยาเขตทันที
  </p>

  <div class="doc-img-container">
    <img src="verified_official_gis_popup.png" class="doc-img" alt="Official GIS Popup">
    <div class="doc-img-caption">รูปที่ 9.2: บัตรข้อมูลแบบเจาะลึกเมื่อคลิกหมุดโรงเรียนบนแผนที่ GIS</div>
  </div>

  <h2>9.2 ชั้นข้อมูลทุนเสมอภาค CCT &amp; โครงข่ายโรงเรียนขนาดเล็กในรัศมี 10 กม.</h2>
  <p>ปุ่ม <strong>"เครือข่าย ร.ร.เล็ก &amp; CCT"</strong> แสดงวงกลมกลุ่มเป้าหมายทุนเสมอภาค พร้อมเส้นประสีแดงเชื่อมโรงเรียนขนาดเล็ก (≤ 119 คน) ไปยังโรงเรียน M/L/XL ที่ใกล้ที่สุดในรัศมี 10 กม. พร้อมระยะทางจริง</p>
  <div class="doc-img-container">
    <img src="manual_gis_equity.png" class="doc-img" alt="GIS Equity Network">
    <div class="doc-img-caption">รูปที่ 9.3: ชั้นข้อมูลความเสมอภาค CCT และโครงข่ายโรงเรียนขนาดเล็กในรัศมี 10 กม.</div>
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 10 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 10: ระบบวางแผนเส้นทางตรวจเยี่ยมโรงเรียนอัจฉริยะ</span>
  </div>

  <h1>บทที่ 10: ระบบวางแผนเส้นทางตรวจเยี่ยมโรงเรียนอัจฉริยะ (Executive Route Planner)</h1>
  <p>ระบบช่วยคำนวณเส้นทางตรวจเยี่ยมที่ประหยัดเวลาและพลังงานของผู้บริหารมากที่สุด:</p>

  <div class="doc-img-container">
    <img src="verified_route_planner_full.png" class="doc-img" alt="Route Planner">
    <div class="doc-img-caption">รูปที่ 10.1: ระบบวางแผนเส้นทางตรวจเยี่ยมโรงเรียนอัจฉริยะ (Route Planner)</div>
  </div>

  <div class="callout callout-note avoid-break">
    <div class="callout-title">ℹ ขั้นตอนการใช้งานระบบวางแผนเส้นทาง</div>
    1. <strong>เลือกจุดเริ่มต้น (Start Point):</strong> เลือก 'สำนักงานเขตพื้นที่ฯ สพม.สกลนคร' หรือโรงเรียนใดโรงเรียนหนึ่ง<br>
    2. <strong>เลือกโรงเรียนที่ต้องการตรวจเยี่ยม (Waypoints):</strong> เลือกได้ตั้งแต่ 2 ถึง 8 โรงเรียนในทริปเดียวกัน<br>
    3. <strong>กดปุ่มคำนวณเส้นทาง:</strong> ระบบประมวลผลเส้นทางที่สั้นที่สุด (TSP Algorithm)<br>
    4. <strong>ดูผลลัพธ์สรุป:</strong> แสดงระยะทางรวม (กม.), เวลาเดินทาง, จำนวนนักเรียนรวมที่จะได้พบ<br>
    5. <strong>กดปุ่มเปิดนำทาง:</strong> ส่งลิงก์เข้าสู่ Google Maps Navigation บนสมาร์ทโฟนคนขับรถทันที
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 11 & 12 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 11 & 12: การพยากรณ์ปี 2570 และระบบจำลองงบประมาณ</span>
  </div>

  <h1>บทที่ 11: แบบจำลองการพยากรณ์ประชากรนักเรียนปี 2570 (Predictive Analytics)</h1>
  <p>การคาดการณ์ประชากรล่วงหน้าด้วยวิธีวิทยา Cohort-Component Method เพื่อวางแผนงบประมาณและชั้นเรียน:</p>
  <ul>
    <li><strong>ฐานปกติ (Baseline):</strong> คาดการณ์นักเรียนปี 2570 จำนวน 44,120 คน (ชะลอตัวเล็กน้อย)</li>
    <li><strong>เชิงรุก (Optimistic +3%):</strong> คาดการณ์นักเรียน 45,450 คน หากมีมาตรการห้องเรียนพิเศษดึงดูดนักเรียน</li>
    <li><strong>ชะลอตัว (Pessimistic -3%):</strong> คาดการณ์นักเรียน 42,800 คน หากเกิดภาวะเศรษฐกิจตกต่ำ</li>
  </ul>

  <h1>บทที่ 12: ระบบประมาณการจัดสรรงบประมาณ 15 ปี เรียนฟรี & ทุนเสมอภาค CCT (Budget Simulator)</h1>
  <p>ระบบประมาณการจัดสรรงบประมาณ 3 ชั้น (3-Tier Funding Architecture) ครอบคลุม 45 สถานศึกษา:</p>

  <div class="doc-img-container">
    <img src="verified_feature3_budget_sim_full.png" class="doc-img" alt="Budget and Equity Simulator">
    <div class="doc-img-caption">รูปที่ 12.1: ระบบจำลองงบประมาณ 15 ปี เรียนฟรี & ทุนเสมอภาค CCT (Budget Simulator)</div>
  </div>

  <h2>12.1 โครงสร้างงบประมาณ 3 กลุ่มหลัก</h2>
  <table class="data-table">
    <thead>
      <tr>
        <th style="width: 30%;">กลุ่มงบประมาณ</th>
        <th style="width: 40%;">อัตราการจัดสรรรายคน/ปี</th>
        <th style="width: 30%;">ยอดจัดสรรรวมทั้งเขต</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>1. เงินอุดหนุนรายหัวพื้นฐาน (สพฐ.)</strong></td>
        <td>ม.ต้น 3,800 บาท | ม.ปลาย 4,300 บาท</td>
        <td><strong>179.63 ล้านบาท</strong></td>
      </tr>
      <tr>
        <td><strong>2. 5 รายการเรียนฟรี 15 ปี (สพฐ.)</strong></td>
        <td>ม.ต้น 2,830 บาท | ม.ปลาย 3,530 บาท<br>(หนังสือ, อุปกรณ์, ชุดนักเรียน, กิจกรรมพัฒนาฯ)</td>
        <td><strong>140.52 ล้านบาท</strong></td>
      </tr>
      <tr>
        <td><strong>3. ทุนเสมอภาคยากจนพิเศษ (CCT)</strong></td>
        <td>3,000 บาท/คน (กสศ. & สพฐ. จำลอง 30%)</td>
        <td><strong>40.12 ล้านบาท</strong></td>
      </tr>
      <tr style="background: #fef3c7;">
        <td><strong> แพ็กเกจงบรวมสุทธิ (Grand Total)</strong></td>
        <td><strong>เฉลี่ย 8,084 บาท/คน/ปี</strong></td>
        <td><strong style="color: #b45309;">360.27 ล้านบาท</strong></td>
      </tr>
    </tbody>
  </table>

  <p>
    • <strong>แถบเลื่อนความยากจน CCT:</strong> ปรับค่า 10% - 60% เพื่อจำลองกลุ่มเป้าหมายนักเรียนยากจนพิเศษ<br>
    • <strong>แถบเลื่อนตัวคูณนโยบาย:</strong> ปรับค่า 0% - 20% เพื่อจำลองการเพิ่มงบประมาณกระตุ้นคุณภาพ<br>
    • <strong>4 แท็บมุมมองตาราง:</strong> แพ็กเกจงบรวม, 5 รายการเรียนฟรี, ทุนเสมอภาค CCT, งบรายหัวพื้นฐาน<br>
    • <strong>ส่งออก Excel:</strong> ส่งออกรายงานการจำลองงบประมาณสมบูรณ์ทุกคอลัมน์
  </p>

  <h2>12.3 แบบจำลองผลกระทบงบประมาณปี 2570 &amp; แจ้งเตือนโรงเรียนเปลี่ยนขนาด สพฐ.</h2>
  <p>คำนวณงบประมาณคาดการณ์ปี 2570 เทียบปี 2569 แบบ Real-time พร้อมแจ้งเตือนโรงเรียนที่กำลังจะเปลี่ยนขนาดตามเกณฑ์ สพฐ. (S ≤ 119 | M 120–719 | L 720–1,679 | XL ≥ 1,680)</p>
  <div class="doc-img-container">
    <img src="manual_budget_2570.png" class="doc-img" alt="Budget Impact 2570">
    <div class="doc-img-caption">รูปที่ 12.2: แบบจำลองผลกระทบงบประมาณปี 2570 และแจ้งเตือนการเปลี่ยนขนาดสถานศึกษา สพฐ.</div>
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 13 & 14 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 13 & 14: เรดาร์เตือนภัย 4D และดัชนีสุขภาวะสถานศึกษา</span>
  </div>

  <h1>บทที่ 13: เรดาร์เตือนภัย 4 มิติ และระบบติดตามรุ่น (4D Early Warning & Cohort)</h1>
  <p>เรดาร์เตือนภัยและระบบติดตามรุ่นช่วยให้มองเห็นการเปลี่ยนแปลงของนักเรียนตลอด 6 ชั้นปี:</p>

  <div class="doc-img-container">
    <img src="screenshot_early_warning_radar.png" class="doc-img" alt="Early Warning Radar">
    <div class="doc-img-caption">รูปที่ 13.1: เรดาร์เตือนภัย 4 มิติ (Early Warning Radar)</div>
  </div>

  <div class="doc-img-container">
    <img src="verified_feature2_cohort.png" class="doc-img" alt="Cohort Progression Analysis">
    <div class="doc-img-caption">รูปที่ 13.2: การติดตามนักเรียนตามรุ่น (Cohort Progression Analysis)</div>
  </div>

  <h2>13.2 ตารางเปลี่ยนผ่าน ม.3 → ม.4 รายสหวิทยาเขต (Transition Matrix &amp; Watchlist)</h2>
  <p>วิเคราะห์อัตราการเปลี่ยนผ่านจาก ม.3 (ปี 2568) สู่ ม.4 (ปี 2569) แยกราย 8 สหวิทยาเขต พร้อมจัดอันดับ Top 4 โรงเรียนที่รักษาผู้เรียนสูงสุดและกลุ่มเฝ้าระวังรอยต่อช่วงชั้น</p>
  <div class="doc-img-container">
    <img src="manual_transition_matrix.png" class="doc-img" alt="Transition Matrix">
    <div class="doc-img-caption">รูปที่ 13.3: ตารางเปลี่ยนผ่าน ม.3 → ม.4 รายสหวิทยาเขต และกลุ่มเฝ้าระวัง</div>
  </div>

  <h1>บทที่ 14: ดัชนีสุขภาวะสถานศึกษา 45 โรงเรียน (School Health Index)</h1>
  <p>เกณฑ์ประเมินความเข้มแข็งสถานศึกษา 100 คะแนนเต็ม 5 มิติ:</p>

  <div class="doc-img-container">
    <img src="verified_feature3_health_index.png" class="doc-img" alt="School Health Index">
    <div class="doc-img-caption">รูปที่ 14.1: ตารางดัชนีสุขภาวะสถานศึกษา 45 โรงเรียน (Health Index)</div>
  </div>

  <ul>
    <li>มิติ 1: เสถียรภาพประชากรนักเรียน 5 รอบเวลา (25 คะแนน)</li>
    <li>มิติ 2: อัตราการคงอยู่นักเรียน Zero Dropout (25 คะแนน)</li>
    <li>มิติ 3: สัดส่วนความหนาแน่นห้องเรียนเหมาะสม (20 คะแนน)</li>
    <li>มิติ 4: การเติบโตและการขยายตัวของสถานศึกษา (15 คะแนน)</li>
    <li>มิติ 5: ความพร้อมด้านกายภาพและขนาดสถานศึกษา (15 คะแนน)</li>
  </ul>
  <p>เกรดสถานศึกษา: <strong>A+ (92-100: ยอดเยี่ยม)</strong>, <strong>A (85-91: ดีเด่น)</strong>, <strong>B (75-84: มาตรฐาน)</strong>, <strong>C (<75: เฝ้าระวัง)</strong></p>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 15 & 16 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 15 & 16: ระบบร่างสุนทรพจน์ และ AI Executive Copilot</span>
  </div>

  <h1>บทที่ 15: ระบบร่างสุนทรพจน์ผู้บริหารอัตโนมัติ (Executive Speech Synthesizer (Admin))</h1>
  <p>ระบบสร้างสุนทรพจน์ทางการพร้อมสถิติ DMC จริง ปลดล็อกด้วยรหัสผ่าน <strong>6547</strong> ทันที:</p>

  <div class="doc-img-container">
    <img src="verified_speech_instant_unlocked.png" class="doc-img" alt="Executive Speech Synthesizer">
    <div class="doc-img-caption">รูปที่ 15.1: ระบบร่างสุนทรพจน์ผู้บริหารอัตโนมัติ (ปลดล็อกด้วยรหัส 6547)</div>
  </div>

  <p>
    รูปแบบสุนทรพจน์ 4 หมวด: 1) เปิดประชุมสัมมนาวิชาการและมอบนโยบาย 2) ตรวจเยี่ยมสถานศึกษาและให้กำลังใจ 3) เปิดภาคเรียนใหม่และขับเคลื่อน Zero Dropout 4) พิธีปิดการแข่งขันและมอบรางวัล
  </p>

  <h1>บทที่ 16: ผู้ช่วยอัจฉริยะ ผอ.เขต (AI Executive Policy Copilot (Admin))</h1>
  <p>ปัญญาประดิษฐ์ผู้ช่วยส่วนตัวระดับบริหาร ล็อกด้วยรหัสผ่าน <strong>6547</strong>:</p>

  <div class="doc-img-container">
    <img src="verified_copilot_modern_ui.png" class="doc-img" alt="AI Executive Policy Copilot">
    <div class="doc-img-caption">รูปที่ 16.1: หน้าต่าง AI Executive Policy Copilot สไตล์ Modern Luxury Drawer</div>
  </div>

  <ul>
    <li><strong>โหมด Smart Offline Engine:</strong> ประมวลผลฐานข้อมูล 45 โรงเรียนภายในเครื่องโดยตรง 100% รวดเร็ว ไร้ความเสี่ยงด้านข้อมูล</li>
    <li><strong>โหมด Gemini AI Engine:</strong> เชื่อมต่อคลาวด์อัจฉริยะสำหรับงานสังเคราะห์เชิงลึก ร่างบันทึกข้อความ และการวิเคราะห์ข้ามมิติ</li>
    <li><strong>ปุ่มลัดคำถามยอดนิยม:</strong> 5 เสาหลักยุทธศาสตร์, รร. เสี่ยงมีเด็กหลุดสูงสุด, 5 รร. สุขภาวะยอดเยี่ยม</li>
  </ul>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 17, 18 & 19 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 17, 18 & 19: ข้อมูลเจาะลึก ส่งออกรายงาน และภาคผนวก</span>
  </div>

  <h1>บทที่ 17: ข้อมูลเจาะลึกรายสถานศึกษา (Official School Dossier)</h1>
  <p>คลิกที่ชื่อโรงเรียนทุกจุดในระบบเพื่อเปิดดูบัตรประวัติ Dossier Popup อย่างละเอียด:</p>

  <div class="doc-img-container">
    <img src="verified_official_school_dossier.png" class="doc-img" alt="Official School Dossier Modal">
    <div class="doc-img-caption">รูปที่ 17.1: หน้าต่างข้อมูลเจาะลึกรายสถานศึกษา (School Dossier Modal)</div>
  </div>

  <h1>บทที่ 18: ระบบส่งออกข้อมูลและรายงานผู้บริหาร (Master Excel Reporting)</h1>
  <p>ส่งออกข้อมูล Excel (.xlsx) คุณภาพสูง: Master Dashboard, H2H Comparison, Budget Simulator, และ School Health Index</p>

  <h1>บทที่ 19: ภาคผนวก: ฐานข้อมูลพิกัด GIS 45 โรงเรียน และข้อกำหนดเทคนิค</h1>
  <p>ตารางตัวอย่างพิกัดภูมิศาสตร์ที่สอบทานแล้ว 100% จาก Google Maps ในระบบ <code>gis_data.js</code>:</p>

  <table class="data-table">
    <thead>
      <tr>
        <th style="width: 10%;">ลำดับ</th>
        <th style="width: 30%;">ชื่อสถานศึกษา</th>
        <th style="width: 30%;">สหวิทยาเขต / อำเภอ</th>
        <th style="width: 30%;">พิกัดภูมิศาสตร์ (Lat, Lng)</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>1</td><td>สกลราชวิทยานุกูล</td><td>สกลราช / เมืองสกลนคร</td><td>17.1710764, 104.1498911</td></tr>
      <tr><td>2</td><td>สว่างแดนดิน</td><td>สว่างศึกษา / สว่างแดนดิน</td><td>17.4727145, 103.4682498</td></tr>
      <tr><td>3</td><td>ธาตุนารายณ์วิทยา</td><td>พระธาตุนารายณ์เจงเวง / เมืองสกลนคร</td><td>17.1962666, 104.0846390</td></tr>
      <tr><td>4</td><td>พังโคนวิทยาคม</td><td>ดำรงธรรม / พังโคน</td><td>17.3888350, 103.7144186</td></tr>
      <tr><td>5</td><td>คำเพิ่มพิทยา</td><td>สกลราช / ภูพาน</td><td>16.9958953, 103.9639129</td></tr>
      <tr><td>6</td><td>ท่านผู้หญิงจันทิมาพึ่งบารมี</td><td>สกลราช / ภูพาน</td><td>16.8710933, 103.9367236</td></tr>
      <tr><td>7</td><td>กุดบากพัฒนาศึกษา</td><td>ลุ่มน้ำอูน / กุดบาก</td><td>17.0813598, 103.8178787</td></tr>
      <tr><td>8</td><td>ดงมะไฟวิทยา</td><td>พระธาตุนารายณ์เจงเวง / เมืองสกลนคร</td><td>17.2667517, 104.0032448</td></tr>
      <tr><td>9</td><td>นิคมน้ำอูนเจริญวิทยา</td><td>ลุ่มน้ำอูน / นิคมน้ำอูน</td><td>17.1794662, 103.7190093</td></tr>
      <tr><td>10</td><td>มัธยมวาริชภูมิ</td><td>ลุ่มน้ำอูน / วาริชภูมิ</td><td>17.2917781, 103.6263884</td></tr>
    </tbody>
  </table>

  <div class="callout callout-tip avoid-break">
    <div class="callout-title"> การติดตั้ง Progressive Web App (PWA)</div>
    ผู้บริหารสามารถติดตั้ง DMC Hub ลงบนคอมพิวเตอร์ หรือแท็บเล็ต iPad / Android โดยกดปุ่ม 'Install App' บริเวณแถบ URL ของบราวเซอร์ เพื่อเปิดใช้งานได้เสมือนแอปพลิเคชัน และรองรับการทำงานแบบออฟไลน์ด้วย Service Worker (dmc-hub-v2)
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 20 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 20: ระบบอัปเดตข้อมูลในอนาคต ความปลอดภัย และประสิทธิภาพ</span>
  </div>

  <h1>บทที่ 20: ระบบอัปเดตข้อมูลในอนาคต ความปลอดภัย และประสิทธิภาพ</h1>
  <p>ระบบ DMC Hub ได้รับการยกระดับสถาปัตยกรรมเพื่อรองรับไฟล์ข้อมูล DMC รอบใหม่ในอนาคต (เช่น ปี 2570) อย่างยั่งยืน รวดเร็ว และปลอดภัย:</p>
  <ul>
    <li><strong>Data Pipeline (<code>periods.json</code> + <code>build_data.py</code>):</strong> รองรับ Auto-Discovery ไฟล์ <code>*-schoolmis.csv</code> รอบใหม่ อ่านด้วย <code>csv.reader</code> (UTF-8 / CP874) ตรวจครบ 45/45 โรงเรียน พร้อมส่งออก Compact JSON (<code>138.2 KB</code>), <code>PERIODS_META</code> และ <code>EXTERNAL_GROUNDING_META</code> (รองรับ <code>cct_actual.csv</code> และ <code>feeder_p6.csv</code>)</li>
    <li><strong>In-Browser CSV Validator:</strong> เครื่องมือตรวจสอบไฟล์ CSV รอบใหม่ในหน้าตั้งค่า ตรวจเช็ก 45/45 โรงเรียนและแจ้งเตือนความผิดปกติ (≥ 15%) ก่อนนำเข้าระบบ</li>
    <li><strong>ประสิทธิภาพ (Performance):</strong> โหลดไลบรารี Excel (<code>xlsx.full.min.js</code> ขนาด 881 KB) แบบ Lazy-Load เฉพาะตอนกดปุ่ม Export</li>
    <li><strong>ความปลอดภัย (Security) &amp; CI:</strong> ยืนยันรหัสผู้บริหารด้วย SHA-256 Hash, เพิ่ม Subresource Integrity (<code>sha384</code>) บน CDN (Leaflet + Chart.js 4.6.2) และตรวจอัตโนมัติผ่าน GitHub Actions (<code>.github/workflows/validate.yml</code>)</li>
  </ul>

  <div class="doc-img-container">
    <img src="manual_csv_validator.png" class="doc-img" alt="CSV Validator">
    <div class="doc-img-caption">รูปที่ 20.1: เครื่องมือตรวจสอบไฟล์ DMC รอบใหม่บนเบราว์เซอร์ (In-Browser CSV Validator)</div>
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 21 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 21: ศูนย์ติดตามสถิติการใช้งานและ Event Log (Telemetry Admin (Admin))</span>
  </div>

  <h1>บทที่ 21: ศูนย์ติดตามสถิติการใช้งานและ Event Log (Telemetry Admin (Admin))</h1>
  <p>ระบบบันทึกสถิติการใช้งานแบบไม่ระบุตัวตน (Anonymous Device Telemetry) เชื่อมต่อฐานข้อมูล <strong>Supabase</strong> (<code>dmc_event_logs</code>) เพื่อติดตามการใช้งานจากทุกอุปกรณ์แบบ Real-time:</p>
  <ul>
    <li><strong>การระบุอุปกรณ์ (No-Login):</strong> สร้าง <code>device_id</code> (<code>DEV-...</code>) และ <code>session_id</code> (<code>SES-...</code>) พร้อมดึง IP, จังหวัด และ ISP แบบย่อ (<code>AIS</code>, <code>True</code>, <code>3BB</code>, <code>NT</code>) อัตโนมัติ 1 ครั้งต่อเซสชัน</li>
    <li><strong>Event ที่บันทึกอัตโนมัติ:</strong> <code>session_start</code>, <code>menu_click</code>, <code>gis_action</code>, <code>export_excel</code>, <code>print_pdf</code>, <code>school_filter</code>, <code>csv_validate</code>, <code>executive_gate</code></li>
    <li><strong>ความปลอดภัย:</strong> เปิดใช้ Row Level Security (Append-Only) บน Supabase และเข้าดูหน้า Telemetry Admin แบบเต็มหน้าจอ (ธีมคราม–ทอง–น้ำเงิน) ผ่านรหัส PIN <code>6547</code> พร้อมส่งออก CSV ได้ทันที</li>
  </ul>

  <div class="doc-img-container">
    <img src="manual_telemetry_admin.png" class="doc-img" alt="Telemetry Admin Dashboard">
    <div class="doc-img-caption">รูปที่ 21.1: ศูนย์ติดตามสถิติการใช้งานและ Event Log แบบเต็มหน้าจอ (ธีมคราม–ทอง–น้ำเงิน สพม.สกลนคร)</div>
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 22 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 22: ศูนย์ความรู้ ประกาศ และคู่มือ DMC (Knowledge Hub &amp; Admin CMS)</span>
  </div>

  <h1>บทที่ 22: ศูนย์ความรู้ ประกาศ และคู่มือ DMC (Knowledge Hub &amp; Admin CMS)</h1>
  <p>ศูนย์ความรู้ (DMC Knowledge Hub) เป็นศูนย์กลางข้อมูลข่าวสารและระเบียบปฏิบัติสำหรับโรงเรียนทั้ง 45 แห่ง แยกพื้นที่ออกจากหน้าแดชบอร์ดผู้บริหารและเชื่อมต่อฐานข้อมูล Supabase แบบ Real-time:</p>
  <ul>
    <li><strong>แท็บ 1 — ประกาศ &amp; ปฏิทินรอบจัดเก็บ (<code>dmc_announcements</code>):</strong> แสดงประกาศปักหมุด กำหนดวันปิดรอบจัดเก็บ DMC และลิงก์หนังสือราชการแนบ</li>
    <li><strong>แท็บ 2 — คลังคู่มือ &amp; ลิงก์ดาวน์โหลด (<code>dmc_docs</code>):</strong> รวมคู่มือปฏิบัติงาน แบบฟอร์ม และไฟล์มาตรฐานแยกตามหมวดหมู่และปีการศึกษา</li>
    <li><strong>แท็บ 3 — ถาม–ตอบ DMC (Grounded Q&amp;A / <code>dmc_faqs</code>):</strong> คลังคำถามที่พบบ่อยพร้อมคำตอบที่สอบทานแล้วและอ้างอิงแหล่งที่มาจริงจากคู่มือ สพฐ.</li>
    <li><strong>Admin CMS (Stealth Menu):</strong> ปลดล็อกเมนู Admin (กดจุดTrigger ลับด้านล่างซ้าย หรือ <code>Ctrl+Shift+A</code>) เพื่อเพิ่ม/ลบประกาศ เอกสาร และ FAQ ผ่านหน้าเว็บได้ทันที</li>
  </ul>

  <div class="doc-img-container">
    <img src="manual_v24_knowledge_hub.png" class="doc-img" alt="Knowledge Hub">
    <div class="doc-img-caption">รูปที่ 22.1: หน้าต่างเต็มจอ ศูนย์ความรู้ ประกาศ และคู่มือ DMC (Knowledge Hub)</div>
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 23 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 23: วงจรติดตาม Zero Dropout และรายงานหลักฐาน (Evidence Pack A4)</span>
  </div>

  <h1>บทที่ 23: วงจรติดตามช่วยเหลือเด็กหลุดออกจากระบบ (Zero Dropout Action Loop)</h1>
  <p>ยกระดับระบบจากแดชบอร์ดแสดงสถิติสู่เครื่องมือปฏิบัติการปิดวงจรความเสี่ยง (Closed-Loop Actionability) เชื่อมต่อตาราง <code>dmc_dropout_cases</code> บน Supabase:</p>
  <ul>
    <li><strong>กระบวนการ 4 ขั้นตอน:</strong> 1) ตรวจพบความเสี่ยง (<code>detected</code>) → 2) แจ้งประสานโรงเรียน (<code>notified</code>) → 3) ลงพื้นที่/แนะแนว (<code>visited</code>) → 4) คงอยู่ในระบบสำเร็จ (<code>resolved</code>)</li>
    <li><strong>PDPA-by-Design:</strong> จัดเก็บเฉพาะระดับสถานศึกษาและรหัสเคสอ้างอิง (<code>ZD-69-xxx</code>) ไม่เก็บเลขบัตรประชาชน 13 หลัก หรือข้อมูลบุคลากร</li>
    <li><strong>One-Click Evidence Pack (A4):</strong> ปุ่ม <strong>พิมพ์หลักฐาน A4</strong> สร้างเอกสารรายงานพร้อมตราประทับเวลา สรุปผลสัมฤทธิ์และมูลค่างบรายหัวที่รักษาไว้ได้ (~3,800 บาท/คน/ปี)</li>
  </ul>

  <div class="doc-img-container">
    <img src="manual_v24_zero_dropout_loop.png" class="doc-img" alt="Zero Dropout Action Loop">
    <div class="doc-img-caption">รูปที่ 23.1: วงจรติดตามช่วยเหลือเด็กหลุดออกจากระบบ (Zero Dropout Action Loop)</div>
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 24 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 24: การยกระดับสู่มาตรฐานสากลและส่งประกวดนวัตกรรม (v2.4)</span>
  </div>

  <h1>บทที่ 24: การยกระดับสู่มาตรฐานสากล (v2.4 International Standards)</h1>
  <ul>
    <li><strong>5-Second Executive Health Strip:</strong> แถบสรุป 3 ตัวเลขตัดสินใจทันทีบนสุดของหน้าแรก (สถานศึกษาเฝ้าระวัง / งบรายหัวเสี่ยงสูญเสีย / ผลสัมฤทธิ์ Zero Dropout Loop)</li>
    <li><strong>Minimalist SVG &amp; Zero Colored Card Borders:</strong> ปราศจาก Emoji 100% ใช้ไอคอน SVG เส้นบาง (<code>stroke-width: 1.75</code>) และการ์ดพื้นผิวสะอาดขอบ Neutral</li>
    <li><strong>Spatial Equity Index (0–100):</strong> คำนวณความเหลื่อมล้ำเชิงพื้นที่จาก ระยะทางห่าง สพท. (35%) + ขนาดโรงเรียน (25%) + สัดส่วนทุน CCT (25%) + ความผันผวนประชากร (15%)</li>
    <li><strong>Supabase Auth RBAC + PIN Fallback:</strong> รองรับการล็อกอิน Email/Password เพื่อรับ JWT (<code>auth.role() = 'authenticated'</code>) ควบคู่รหัส PIN <code>6547</code></li>
  </ul>

  <div class="doc-img-container">
    <img src="manual_v24_exec_strip.png" class="doc-img" alt="5-Second Executive Strip">
    <div class="doc-img-caption">รูปที่ 24.1: แถบสรุปผู้บริหาร 5 วินาทีแรก (5-Second Executive Health Strip)</div>
  </div>
  <div class="doc-img-container">
    <img src="manual_v24_spatial_equity.png" class="doc-img" alt="Spatial Equity Index">
    <div class="doc-img-caption">รูปที่ 24.2: ดัชนีความต้องการจำเป็นพิเศษเชิงพื้นที่ (Spatial Equity Index 0–100)</div>
  </div>
  <div class="doc-img-container">
    <img src="manual_v24_auth_rbac.png" class="doc-img" alt="Supabase Auth RBAC">
    <div class="doc-img-caption">รูปที่ 24.3: หน้าต่างยืนยันสิทธิ์แบบคู่ขนาน (PIN Fallback &amp; Supabase Auth RBAC)</div>
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 25 ==================== -->
  <div class="header-bar">
    <span>คู่มือการใช้งานระบบ DMC Hub สพม.สกลนคร</span>
    <span>บทที่ 25: สถาปัตยกรรมขยายผล 245 เขตพื้นที่ฯ (District-as-Config)</span>
  </div>

  <h1>บทที่ 25: สถาปัตยกรรมขยายผล 245 เขตพื้นที่การศึกษา (District-as-Config)</h1>
  <ul>
    <li><strong>District-as-Config (<code>district_config.json</code>):</strong> แยกข้อมูลเฉพาะเขต (ชื่อเขตพื้นที่ฯ, พิกัด สพท., รหัสโรงเรียน, อำเภอ, สหวิทยาเขต) ออกจากโค้ดประมวลผล <code>build_data.py</code> เขตพื้นที่ฯ อื่นสามารถนำไฟล์ DMC CSV ของเขตตนเองมาสร้างระบบได้ทันทีโดยไม่ต้องแก้โค้ดหลัก</li>
    <li><strong>Zero-Overlap Governance:</strong> ล็อกขอบเขตเฉพาะ 3 แกนหลัก (นักเรียน-งบประมาณ-GIS) ไม่ซ้ำซ้อนกับระบบบุคคลส่วนกลาง (HRMS.obec / SCS)</li>
    <li><strong>เอกสารส่งประกวดนวัตกรรม (<code>BEST_PRACTICE_DOSSIER.md</code>):</strong> สรุปกรอบแนวคิด Impact Metrics และสถาปัตยกรรมครบถ้วนพร้อมยื่นประกวด สพฐ. และรางวัลเลิศรัฐ (ก.พ.ร.)</li>
  </ul>

  <div style="text-align: center; margin-top: 10mm; font-size: 8.5pt; color: #94a3b8;">
    สำนักงานเขตพื้นที่การศึกษามัธยมศึกษาสกลนคร (สพม.สกลนคร) • DMC Hub Version 2.4 (Competition &amp; International Standard)
  </div>

</body>
</html>'''

    with open("manual_publication.html", "w", encoding="utf-8") as f:
        f.write(html_content)
    print("manual_publication.html created successfully.")

    # 2. Render to PDF using Playwright Chromium
    pdf_out = "คู่มือการใช้งานระบบ_DMC_Hub_สพม_สกลนคร_ฉบับสมบูรณ์.pdf"
    html_abs_url = f"file:///{os.path.abspath('manual_publication.html').replace(os.sep, '/')}"

    print(f"Launching Playwright to render PDF: {pdf_out} ...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(html_abs_url, wait_until="networkidle")
        page.wait_for_timeout(3000) # Wait for web fonts & images

        page.pdf(
            path=pdf_out,
            format="A4",
            print_background=True,
            margin={
                "top": "15mm",
                "bottom": "15mm",
                "left": "12mm",
                "right": "12mm"
            },
            display_header_footer=False
        )
        browser.close()
    
    print(f"PDF generated successfully: {pdf_out}")

    # 3. Verify PDF with PyMuPDF
    doc_pdf = fitz.open(pdf_out)
    print(f"Total PDF pages: {len(doc_pdf)}")
    doc_pdf.close()

if __name__ == "__main__":
    build_pdf_manual()
