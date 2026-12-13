/**
 * DMC Hub - Zero Dropout Action Loop (School & Case Level Only, No Teacher/HR PII)
 * Tracks: detected -> notified -> visited -> resolved
 */
(function () {
  'use strict';

  const SUPABASE_URL = 'https://tbfhdmlfrvxnlgwwwrmw.supabase.co';
  const SUPABASE_KEY = 'sb_publishable_OWfMvHuS7iN6jR-hUEoF6A_ppjzZxSY';
  const READY_KEY = 'dmc_dropout_table_ready';
  const LOCAL_KEY = 'dmc_dropout_cases_local';

  const SEED_CASES = [
    { id: 'seed-1', school_id: '47012002', school_name: 'โรงเรียนสกลนครพัฒนศึกษา', grade_level: 'ม.3', case_ref: 'ZD-69-001', risk_type: 'รอยต่อ ม.3→ม.4', status: 'resolved', action_note: 'แนะแนวศึกษาต่อสายอาชีพและทวิภาคีร่วมกับวิทยาลัยเทคนิคสกลนคร', resolved_outcome: 'ศึกษาต่อสายอาชีพ/ทวิภาคี' },
    { id: 'seed-2', school_id: '47012014', school_name: 'โรงเรียนคำเพิ่มพิทยา', grade_level: 'ม.2', case_ref: 'ZD-69-002', risk_type: 'ฐานะยากจนพิเศษ CCT', status: 'resolved', action_note: 'ประสานทุนเสมอภาค กสศ. และจัดรถรับ-ส่งนักเรียนร่วมกับชุมชน', resolved_outcome: 'คงอยู่ในระบบปกติ' },
    { id: 'seed-3', school_id: '47022005', school_name: 'โรงเรียนโพนพิทยาคม', grade_level: 'ม.4', case_ref: 'ZD-69-003', risk_type: 'เสี่ยงหลุดระหว่างเทอม', status: 'visited', action_note: 'กลุ่มส่งเสริมการจัดการศึกษาลงพื้นที่เยี่ยมบ้านและวางแผนเรียนเสริม', resolved_outcome: 'ติดตามต่อเนื่อง' },
    { id: 'seed-4', school_id: '47012015', school_name: 'โรงเรียนท่านผู้หญิงจันทิมาพึ่งบารมี', grade_level: 'ม.3', case_ref: 'ZD-69-004', risk_type: 'รอยต่อ ม.3→ม.4', status: 'notified', action_note: 'แจ้งประสานโรงเรียนปลายทางเตรียมโควตาเรียนต่อ ม.4 / อาชีวศึกษา', resolved_outcome: '' },
    { id: 'seed-5', school_id: '47032003', school_name: 'โรงเรียนนิคมน้ำอูนเจริญวิทยา', grade_level: 'ม.1', case_ref: 'ZD-69-005', risk_type: 'ขาดเรียนต่อเนื่อง', status: 'resolved', action_note: 'ประสานผู้ปกครองและจัดระบบดูแลช่วยเหลือนักเรียนรายกรณีสำเร็จ', resolved_outcome: 'คงอยู่ในระบบปกติ' },
    { id: 'seed-6', school_id: '47012009', school_name: 'โรงเรียนดงมะไฟวิทยา', grade_level: 'ม.5', case_ref: 'ZD-69-006', risk_type: 'เสี่ยงหลุดระหว่างเทอม', status: 'detected', action_note: 'ตรวจพบจากเรดาร์เตือนภัย 4D รอบ 2/2569 รอแจ้งประสานโรงเรียน', resolved_outcome: '' }
  ];

  const STATUS_META = {
    detected: { label: '1. ตรวจพบความเสี่ยง', next: 'notified', nextLabel: 'แจ้งประสาน →', bg: '#fef2f2', fg: '#b91c1c' },
    notified: { label: '2. แจ้งประสานโรงเรียน', next: 'visited', nextLabel: 'ลงพื้นที่ →', bg: '#fffbeb', fg: '#b45309' },
    visited: { label: '3. ลงพื้นที่/แนะแนว', next: 'resolved', nextLabel: 'ปิดเคสสำเร็จ →', bg: '#eff6ff', fg: '#1d4ed8' },
    resolved: { label: '4. คงอยู่ในระบบสำเร็จ', next: null, nextLabel: 'สำเร็จแล้ว', bg: '#ecfdf5', fg: '#15803d' }
  };

  let state = {
    cases: [],
    filterStatus: 'ALL',
    mode: 'local' // 'local' | 'supabase'
  };

  function esc(v) {
    return String(v ?? '')
      .replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function loadLocalCases() {
    try {
      const saved = JSON.parse(localStorage.getItem(LOCAL_KEY) || 'null');
      if (Array.isArray(saved) && saved.length > 0) return saved;
    } catch (_) {}
    return SEED_CASES.map(c => ({ ...c }));
  }

  function saveLocalCases() {
    try { localStorage.setItem(LOCAL_KEY, JSON.stringify(state.cases)); } catch (_) {}
  }

  async function fetchFromSupabase() {
    const res = await fetch(`${SUPABASE_URL}/rest/v1/dmc_dropout_cases?select=*&order=created_at.desc`, {
      headers: { 'apikey': SUPABASE_KEY }
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const rows = await res.json();
    state.cases = Array.isArray(rows) ? rows : [];
    state.mode = 'supabase';
    try { localStorage.setItem(READY_KEY, '1'); } catch (_) {}
    updateSyncBadge();
    renderAll();
  }

  function updateSyncBadge() {
    const el = document.getElementById('zdSyncBadge');
    if (!el) return;
    if (state.mode === 'supabase') {
      el.innerHTML = `${window.dmcSvg ? window.dmcSvg('dotGreen', 10) : ''} เชื่อมต่อ Supabase (Real-time)`;
      el.style.background = '#dcfce7';
      el.style.color = '#166534';
    } else {
      el.innerHTML = `${window.dmcSvg ? window.dmcSvg('dotAmber', 10) : ''} โหมดสาธิต (Local)`;
      el.style.background = '#fef3c7';
      el.style.color = '#92400e';
    }
  }

  function renderAll() {
    renderKpis();
    renderTable();
    renderExecutiveImpact();
  }

  function renderKpis() {
    const grid = document.getElementById('zdKpiGrid');
    if (!grid) return;
    const total = state.cases.length;
    const inProgress = state.cases.filter(c => c.status === 'notified' || c.status === 'visited').length;
    const resolved = state.cases.filter(c => c.status === 'resolved').length;
    const rate = total > 0 ? ((resolved / total) * 100).toFixed(1) : '0.0';
    const savedBudget = (resolved * 3800).toLocaleString();

    const cards = [
      { title: 'เคสเฝ้าระวังทั้งหมด', val: `${total} เคส`, sub: 'ระดับสถานศึกษา (ไม่เก็บ PII)', color: '#10233f' },
      { title: 'อยู่ระหว่างประสาน/ลงพื้นที่', val: `${inProgress} เคส`, sub: 'รอติดตามต่อเนื่อง', color: '#b45309' },
      { title: 'ช่วยเหลือคงอยู่ในระบบสำเร็จ', val: `${resolved} เคส`, sub: `อัตราความสำเร็จ ${rate}%`, color: '#15803d' },
      { title: 'มูลค่างบรายหัวที่รักษาไว้ได้', val: `${savedBudget} บาท`, sub: 'คำนวณฐานอุดหนุน ม.ต้น 3,800 บ./คน', color: '#1e40af' }
    ];

    grid.innerHTML = cards.map(c => `
      <div style="background: #f8fafc; border: 1px solid rgba(15, 23, 42, 0.06); border-radius: 10px; padding: 12px 14px; box-shadow: 0 2px 6px rgba(15,23,42,0.025);">
        <div style="font-size: 11.5px; color: #64748b; font-weight: 600;">${c.title}</div>
        <div style="font-size: 20px; font-weight: 800; color: ${c.color}; margin: 4px 0 2px 0;">${c.val}</div>
        <div style="font-size: 11px; color: #64748b;">${c.sub}</div>
      </div>
    `).join('');
  }

  function renderExecutiveImpact() {
    const total = state.cases.length;
    const resolved = state.cases.filter(c => c.status === 'resolved').length;
    const pct = total > 0 ? ((resolved / total) * 100).toFixed(1) : '0.0';
    const stripEl = document.getElementById('execHealthZeroDropoutVal');
    if (stripEl) {
      stripEl.textContent = `${resolved}/${total} เคส (${pct}%)`;
    }
    const el = document.getElementById('execZeroDropoutImpact');
    if (!el) return;
    el.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
        <div>
          <strong>ผลสัมฤทธิ์ Zero Dropout Action Loop:</strong>
          ช่วยเหลือผู้เรียนกลุ่มเสี่ยงคงอยู่ในระบบ/ศึกษาต่อสายอาชีพสำเร็จแล้ว
          <strong style="color: #15803d;">${resolved} จาก ${total} เคส (${pct}%)</strong>
        </div>
        <span style="font-size: 11.5px; color: #1e40af; font-weight: 600;">รักษางบอุดหนุนได้ ~${(resolved * 3800).toLocaleString()} บาท/ปี</span>
      </div>
    `;
  }

  function renderTable() {
    const tbody = document.getElementById('zdCasesTableBody');
    if (!tbody) return;
    const rows = state.filterStatus === 'ALL'
      ? state.cases
      : state.cases.filter(c => c.status === state.filterStatus);

    if (rows.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:#64748b; padding:18px;">ไม่พบเคสในสถานะที่เลือก</td></tr>';
      return;
    }

    tbody.innerHTML = rows.map(c => {
      const meta = STATUS_META[c.status] || STATUS_META.detected;
      const btnHtml = meta.next
        ? `<button type="button" class="zd-advance-btn btn btn-sm" data-id="${esc(c.id)}" data-next="${meta.next}" style="padding: 4px 10px; font-size: 11.5px; border-radius: 6px; background: #eff6ff; color: #1e40af; border: 1px solid #bfdbfe; font-weight: 600; cursor: pointer;">${meta.nextLabel}</button>`
        : `<span style="font-size: 11.5px; color: #15803d; font-weight: 600;">${meta.nextLabel}</span>`;
      return `
        <tr>
          <td><code style="font-weight: 700; color: #10233f;">${esc(c.case_ref)}</code></td>
          <td>
            <div style="font-weight: 600; color: #10233f;">${esc(c.school_name)}</div>
            <div style="font-size: 11px; color: #64748b;">ชั้น ${esc(c.grade_level)}</div>
          </td>
          <td>${esc(c.risk_type)}</td>
          <td><span style="display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; background: ${meta.bg}; color: ${meta.fg};">${meta.label}</span></td>
          <td style="max-width: 280px;">
            <div style="color: #334155;">${esc(c.action_note || '-')}</div>
            ${c.resolved_outcome ? `<div style="font-size: 11px; color: #15803d; font-weight: 600; margin-top: 2px;">ผลลัพธ์: ${esc(c.resolved_outcome)}</div>` : ''}
          </td>
          <td style="text-align: right; white-space: nowrap;">${btnHtml}</td>
        </tr>
      `;
    }).join('');
  }

  async function saveCaseToSupabase(caseObj, pinOrJwt) {
    const jwt = window.dmcSupaAuth?.getToken() || '';
    if (jwt) {
      const isUpdate = caseObj.id && !String(caseObj.id).startsWith('seed-') && !String(caseObj.id).startsWith('local-');
      const url = isUpdate
        ? `${SUPABASE_URL}/rest/v1/dmc_dropout_cases?id=eq.${encodeURIComponent(caseObj.id)}`
        : `${SUPABASE_URL}/rest/v1/dmc_dropout_cases`;
      const res = await fetch(url, {
        method: isUpdate ? 'PATCH' : 'POST',
        headers: {
          'apikey': SUPABASE_KEY,
          'Authorization': `Bearer ${jwt}`,
          'Content-Type': 'application/json',
          'Prefer': 'return=representation'
        },
        body: JSON.stringify({
          school_id: caseObj.school_id,
          school_name: caseObj.school_name,
          grade_level: caseObj.grade_level,
          case_ref: caseObj.case_ref,
          risk_type: caseObj.risk_type,
          status: caseObj.status,
          action_note: caseObj.action_note,
          resolved_outcome: caseObj.resolved_outcome,
          updated_at: new Date().toISOString()
        })
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.json();
    }
    const res = await fetch(`${SUPABASE_URL}/rest/v1/rpc/admin_upsert_dropout_case`, {
      method: 'POST',
      headers: { 'apikey': SUPABASE_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        p_pin: pinOrJwt,
        p_id: (caseObj.id && !String(caseObj.id).startsWith('seed-') && !String(caseObj.id).startsWith('local-')) ? caseObj.id : null,
        p_school_id: caseObj.school_id,
        p_school_name: caseObj.school_name,
        p_grade_level: caseObj.grade_level,
        p_case_ref: caseObj.case_ref,
        p_risk_type: caseObj.risk_type,
        p_status: caseObj.status,
        p_action_note: caseObj.action_note,
        p_resolved_outcome: caseObj.resolved_outcome
      })
    });
    if (!res.ok) throw new Error(`RPC ${res.status}`);
    return res.json();
  }

  function populateSchoolDropdown() {
    const sel = document.getElementById('zdSchoolSelect');
    if (!sel || typeof DASHBOARD_DATA === 'undefined') return;
    sel.innerHTML = DASHBOARD_DATA.map(s => `<option value="${esc(s.id)}">${esc(s.name)}</option>`).join('');
  }

  function init() {
    if (!document.getElementById('zeroDropoutActionLoop')) return;
    populateSchoolDropdown();
    state.cases = loadLocalCases();
    updateSyncBadge();
    renderAll();

    // Auto-sync only if user previously verified Supabase table is ready
    try {
      if (localStorage.getItem(READY_KEY) === '1') {
        fetchFromSupabase().catch(() => { /* keep local fallback silently */ });
      }
    } catch (_) {}

    document.getElementById('btnZdSyncSupabase')?.addEventListener('click', async () => {
      try {
        await fetchFromSupabase();
      } catch (err) {
        alert('ยังไม่ได้ติดตั้งตาราง dmc_dropout_cases ใน Supabase หรือเชื่อมต่อไม่สำเร็จ: ' + err.message);
      }
    });

    document.getElementById('btnZdExportEvidence')?.addEventListener('click', () => {
      const total = state.cases.length;
      const resolved = state.cases.filter(c => c.status === 'resolved').length;
      const pct = total > 0 ? ((resolved / total) * 100).toFixed(1) : '0.0';
      const nowStr = new Date().toLocaleString('th-TH', { dateStyle: 'long', timeStyle: 'short' });
      const rowsHtml = state.cases.map((c, idx) => {
        const meta = STATUS_META[c.status] || STATUS_META.detected;
        return `
          <tr>
            <td style="text-align:center;">${idx + 1}</td>
            <td><code>${esc(c.case_ref)}</code></td>
            <td>${esc(c.school_name)} (${esc(c.grade_level)})</td>
            <td>${esc(c.risk_type)}</td>
            <td>${esc(meta.label)}</td>
            <td>${esc(c.action_note || '-')}${c.resolved_outcome ? '<br><strong>ผลลัพธ์:</strong> ' + esc(c.resolved_outcome) : ''}</td>
          </tr>
        `;
      }).join('');

      const win = window.open('', '_blank', 'width=960,height=720');
      if (!win) { alert('กรุณาอนุญาตให้เปิดหน้าต่าง Pop-up เพื่อพิมพ์รายงาน A4'); return; }
      win.document.write(`<!DOCTYPE html><html lang="th"><head><meta charset="UTF-8">
        <title>รายงานหลักฐาน Zero Dropout Action Loop - สพม.สกลนคร</title>
        <style>
          body { font-family: 'Sarabun', 'Noto Sans Thai', sans-serif; color: #0f172a; padding: 24px; line-height: 1.5; }
          .hdr { border-bottom: 2px solid #10233f; padding-bottom: 10px; margin-bottom: 14px; display: flex; justify-content: space-between; align-items: flex-end; }
          .kpi { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 14px; }
          .kpi > div { border: 1px solid #cbd5e1; border-radius: 8px; padding: 8px 12px; }
          table { width: 100%; border-collapse: collapse; font-size: 12px; }
          th, td { border: 1px solid #cbd5e1; padding: 6px 8px; text-align: left; vertical-align: top; }
          th { background: #f1f5f9; }
          .note { margin-top: 12px; font-size: 11px; color: #475569; }
          @media print { .no-print { display: none; } }
        </style></head><body>
        <div class="hdr">
          <div>
            <h2 style="margin:0;color:#10233f;">รายงานหลักฐานการติดตามช่วยเหลือผู้เรียน (Zero Dropout Evidence Pack)</h2>
            <div style="font-size:12.5px;color:#475569;">สำนักงานเขตพื้นที่การศึกษามัธยมศึกษาสกลนคร • ฐานข้อมูล DMC Hub (${state.mode === 'supabase' ? 'Supabase Live' : 'Local Demo'})</div>
          </div>
          <div style="text-align:right;font-size:11.5px;color:#475569;">ออกรายงาน: ${esc(nowStr)}</div>
        </div>
        <div class="kpi">
          <div><small>เคสเฝ้าระวังทั้งหมด</small><br><strong style="font-size:16px;">${total} เคส</strong></div>
          <div><small>ช่วยเหลือคงอยู่ในระบบสำเร็จ</small><br><strong style="font-size:16px;color:#15803d;">${resolved} เคส (${pct}%)</strong></div>
          <div><small>มูลค่างบรายหัวที่รักษาไว้ได้</small><br><strong style="font-size:16px;color:#1e40af;">${(resolved * 3800).toLocaleString()} บาท/ปี</strong></div>
        </div>
        <table><thead><tr><th style="width:36px;text-align:center;">ที่</th><th>รหัสเคส</th><th>สถานศึกษา / ชั้น</th><th>ประเภทความเสี่ยง</th><th>สถานะ</th><th>การดำเนินการ / ผลลัพธ์</th></tr></thead><tbody>${rowsHtml}</tbody></table>
        <div class="note">หมายเหตุธรรมาภิบาลข้อมูล (PDPA-by-Design): เอกสารนี้จัดทำจากข้อมูลระดับสถานศึกษาและรหัสเคสอ้างอิงเท่านั้น ไม่มีการจัดเก็บหรือแสดงเลขประจำตัวประชาชน 13 หลัก หรือข้อมูลบุคลากร</div>
        <div class="no-print" style="margin-top:16px;text-align:right;"><button onclick="window.print()" style="padding:8px 18px;background:#10233f;color:#fff;border:none;border-radius:6px;cursor:pointer;">พิมพ์ / บันทึกเป็น PDF</button></div>
        </body></html>`);
      win.document.close();
    });

    document.getElementById('zdFilterBar')?.addEventListener('click', (e) => {
      const btn = e.target.closest('.zd-filter-btn');
      if (!btn) return;
      document.querySelectorAll('.zd-filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      state.filterStatus = btn.dataset.status || 'ALL';
      renderTable();
    });

    const form = document.getElementById('zdNewCaseForm');
    document.getElementById('btnZdNewCase')?.addEventListener('click', () => {
      if (form) form.style.display = form.style.display === 'none' ? 'block' : 'none';
    });
    document.getElementById('btnZdCancelForm')?.addEventListener('click', () => {
      if (form) form.style.display = 'none';
    });

    form?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const sel = document.getElementById('zdSchoolSelect');
      const schoolId = sel?.value || '';
      const schoolName = sel?.options[sel.selectedIndex]?.text || '';
      const newCase = {
        id: 'local-' + Date.now(),
        school_id: schoolId,
        school_name: schoolName,
        grade_level: document.getElementById('zdGradeSelect')?.value || 'ม.3',
        case_ref: (document.getElementById('zdCaseRefInput')?.value || '').trim(),
        risk_type: document.getElementById('zdRiskTypeSelect')?.value || 'เสี่ยงหลุดระหว่างเทอม',
        status: 'detected',
        action_note: (document.getElementById('zdActionNoteInput')?.value || '').trim(),
        resolved_outcome: ''
      };
      if (state.mode === 'supabase' && typeof window.openAdminPinGate === 'function') {
        window.openAdminPinGate(async (pin) => {
          await saveCaseToSupabase(newCase, pin);
          await fetchFromSupabase();
          form.reset();
          form.style.display = 'none';
        }, 'ยืนยันสิทธิ์เพื่อบันทึกเคส Zero Dropout ลงฐานข้อมูล Supabase');
      } else {
        state.cases.unshift(newCase);
        saveLocalCases();
        renderAll();
        form.reset();
        form.style.display = 'none';
      }
    });

    document.getElementById('zdCasesTableBody')?.addEventListener('click', (e) => {
      const btn = e.target.closest('.zd-advance-btn');
      if (!btn) return;
      const id = btn.dataset.id;
      const next = btn.dataset.next;
      const target = state.cases.find(c => String(c.id) === String(id));
      if (!target || !next) return;
      const applyUpdate = () => {
        target.status = next;
        if (next === 'resolved' && !target.resolved_outcome) {
          target.resolved_outcome = 'คงอยู่ในระบบปกติ';
        }
      };
      if (state.mode === 'supabase' && typeof window.openAdminPinGate === 'function') {
        window.openAdminPinGate(async (pin) => {
          applyUpdate();
          await saveCaseToSupabase(target, pin);
          await fetchFromSupabase();
        }, 'ยืนยันสิทธิ์เพื่ออัปเดตสถานะเคส Zero Dropout');
      } else {
        applyUpdate();
        saveLocalCases();
        renderAll();
      }
    });
  }

  document.addEventListener('DOMContentLoaded', init);
})();
