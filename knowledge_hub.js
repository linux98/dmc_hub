/**
 * DMC Hub - Knowledge Hub (Announcements, Docs, Grounded Q&A) & Admin CMS (Supabase RPC)
 */
(function () {
  'use strict';

  const SUPABASE_URL = 'https://tbfhdmlfrvxnlgwwwrmw.supabase.co';
  const SUPABASE_KEY = 'sb_publishable_OWfMvHuS7iN6jR-hUEoF6A_ppjzZxSY';

  let state = {
    announcements: [],
    docs: [],
    faqs: [],
    activeTab: 'announcements',
    adminTab: 'announcements',
    adminPin: ''
  };

  function escapeHtml(str) {
    return String(str ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function safeUrl(url) {
    const u = String(url || '').trim();
    if (/^https?:\/\//i.test(u)) return u;
    return '';
  }

  async function supaSelect(table, order) {
    const res = await fetch(`${SUPABASE_URL}/rest/v1/${table}?select=*&order=${encodeURIComponent(order)}`, {
      headers: { 'apikey': SUPABASE_KEY }
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
  }

  async function supaRpc(fnName, payload) {
    const res = await fetch(`${SUPABASE_URL}/rest/v1/rpc/${fnName}`, {
      method: 'POST',
      headers: {
        'apikey': SUPABASE_KEY,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(payload)
    });
    const text = await res.text();
    if (!res.ok) {
      let msg = text;
      try { msg = JSON.parse(text).message || text; } catch (_) {}
      throw new Error(msg || `RPC ${res.status}`);
    }
    return text ? JSON.parse(text) : true;
  }

  async function supaAuthRest(method, path, bodyObj) {
    const jwt = window.dmcSupaAuth?.getToken() || '';
    const headers = {
      'apikey': SUPABASE_KEY,
      'Authorization': `Bearer ${jwt}`,
      'Content-Type': 'application/json',
      'Prefer': 'return=representation'
    };
    const res = await fetch(`${SUPABASE_URL}/rest/v1/${path}`, {
      method,
      headers,
      body: bodyObj ? JSON.stringify(bodyObj) : undefined
    });
    const text = await res.text();
    if (!res.ok) {
      let msg = text;
      try { msg = JSON.parse(text).message || text; } catch (_) {}
      throw new Error(msg || `HTTP ${res.status}`);
    }
    return text ? JSON.parse(text) : true;
  }

  async function loadAllKnowledgeData() {
    const [ann, docs, faqs] = await Promise.all([
      supaSelect('dmc_announcements', 'is_pinned.desc,created_at.desc'),
      supaSelect('dmc_docs', 'created_at.desc'),
      supaSelect('dmc_faqs', 'created_at.desc')
    ]);
    state.announcements = ann || [];
    state.docs = docs || [];
    state.faqs = faqs || [];
  }

  const SVG_ICONS = {
    pin: '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 17v5"></path><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"></path></svg>',
    calendar: '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>',
    link: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path><polyline points="15 3 21 3 21 9"></polyline><line x1="10" y1="14" x2="21" y2="3"></line></svg>',
    doc: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="#1e40af" stroke-width="1.75"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>',
    download: '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>',
    help: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="#1e40af" stroke-width="1.75"><circle cx="12" cy="12" r="10"></circle><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>',
    book: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>'
  };

  function formatDeadlineBadge(dateStr) {
    if (!dateStr) return '';
    const target = new Date(dateStr + 'T23:59:59');
    if (isNaN(target.getTime())) return '';
    const diffDays = Math.ceil((target.getTime() - Date.now()) / 86400000);
    if (diffDays < 0) return `<span style="background:#f1f5f9; color:#64748b; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:600; display:inline-flex; align-items:center; gap:4px;">${SVG_ICONS.calendar} ปิดรอบแล้ว (${escapeHtml(dateStr)})</span>`;
    if (diffDays <= 7) return `<span style="background:#fee2e2; color:#dc2626; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700; display:inline-flex; align-items:center; gap:4px;">${SVG_ICONS.calendar} เหลือ ${diffDays} วัน (${escapeHtml(dateStr)})</span>`;
    return `<span style="background:#dbeafe; color:#1e40af; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700; display:inline-flex; align-items:center; gap:4px;">${SVG_ICONS.calendar} กำหนดส่ง ${escapeHtml(dateStr)} (อีก ${diffDays} วัน)</span>`;
  }

  // =========================================================================
  // PUBLIC KNOWLEDGE HUB RENDERERS (3 TABS - BORDERLESS + MINIMAL SVG ICONS)
  // =========================================================================
  function renderAnnouncements() {
    const el = document.getElementById('khAnnouncementsList');
    if (!el) return;
    const q = (document.getElementById('khAnnSearch')?.value || '').trim().toLowerCase();
    const list = state.announcements.filter(a =>
      !q || `${a.title} ${a.body} ${a.category}`.toLowerCase().includes(q)
    );

    if (list.length === 0) {
      el.innerHTML = '<div style="padding:24px; text-align:center; color:#64748b; background:#fff; border-radius:12px; border:1px solid rgba(15,23,42,0.06);">ไม่พบประกาศในขณะนี้</div>';
      return;
    }

    el.innerHTML = list.map(a => {
      const link = safeUrl(a.link_url);
      const dt = new Date(a.created_at).toLocaleDateString('th-TH');
      return `
        <div style="background:#ffffff; border:1px solid rgba(15,23,42,0.06); border-radius:12px; padding:18px; box-shadow:0 2px 12px rgba(15,23,42,0.04);">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px; flex-wrap:wrap;">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
              ${a.is_pinned ? `<span style="background:#fef3c7; color:#92400e; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700; display:inline-flex; align-items:center; gap:4px;">${SVG_ICONS.pin} ปักหมุด</span>` : ''}
              <span style="background:#eff6ff; color:#1e40af; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700;">${escapeHtml(a.category)}</span>
              ${formatDeadlineBadge(a.deadline_date)}
            </div>
            <span style="font-size:11px; color:#64748b;">ประกาศเมื่อ ${escapeHtml(dt)}</span>
          </div>
          <h4 style="margin:10px 0 6px 0; color:#10233f; font-size:15px; font-weight:700;">${escapeHtml(a.title)}</h4>
          <p style="margin:0; color:#334155; font-size:13px; line-height:1.6; white-space:pre-line;">${escapeHtml(a.body)}</p>
          ${link ? `<div style="margin-top:12px;"><a href="${escapeHtml(link)}" target="_blank" rel="noopener noreferrer" style="display:inline-flex; align-items:center; gap:6px; background:#10233f; color:#facc15; padding:6px 14px; border-radius:8px; font-size:12px; font-weight:600; text-decoration:none;">${SVG_ICONS.link}<span>เปิดลิงก์ / หนังสือแนบ</span></a></div>` : ''}
        </div>
      `;
    }).join('');
  }

  function renderDocs() {
    const el = document.getElementById('khDocsGrid');
    if (!el) return;
    const q = (document.getElementById('khDocSearch')?.value || '').trim().toLowerCase();
    const cat = document.getElementById('khDocCatFilter')?.value || 'ALL';

    const list = state.docs.filter(d => {
      const matchCat = cat === 'ALL' || d.category === cat;
      const matchQ = !q || `${d.title} ${d.description} ${d.category}`.toLowerCase().includes(q);
      return matchCat && matchQ;
    });

    if (list.length === 0) {
      el.innerHTML = '<div style="grid-column:1/-1; padding:24px; text-align:center; color:#64748b; background:#fff; border-radius:12px; border:1px solid rgba(15,23,42,0.06);">ไม่พบเอกสารคู่มือที่ค้นหา</div>';
      return;
    }

    el.innerHTML = list.map(d => {
      const link = safeUrl(d.file_url);
      return `
        <div style="background:#ffffff; border:1px solid rgba(15,23,42,0.06); border-radius:12px; padding:18px; display:flex; flex-direction:column; justify-content:space-between; gap:12px; box-shadow:0 2px 12px rgba(15,23,42,0.04);">
          <div>
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:10px;">
              <span style="background:#eff6ff; color:#1e40af; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700;">${escapeHtml(d.category)}</span>
              <span style="background:#fef3c7; color:#92400e; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700;">ปี ${escapeHtml(d.academic_year)}</span>
            </div>
            <h4 style="margin:0 0 6px 0; color:#10233f; font-size:14.5px; font-weight:700; display:flex; align-items:flex-start; gap:8px;">
              <span style="width:26px; height:26px; border-radius:7px; background:#eff6ff; display:inline-flex; align-items:center; justify-content:center; flex-shrink:0;">${SVG_ICONS.doc}</span>
              <span>${escapeHtml(d.title)}</span>
            </h4>
            <p style="margin:0; color:#475569; font-size:12.5px; line-height:1.55;">${escapeHtml(d.description || '-')}</p>
          </div>
          ${link ? `<a href="${escapeHtml(link)}" target="_blank" rel="noopener noreferrer" style="display:inline-flex; align-items:center; justify-content:center; gap:7px; background:linear-gradient(90deg, #10233f, #1e40af); color:#ffffff; border:none; padding:9px 14px; border-radius:8px; font-size:12.5px; font-weight:700; text-decoration:none;">${SVG_ICONS.download}<span>เปิดดู / ดาวน์โหลดเอกสาร</span></a>` : ''}
        </div>
      `;
    }).join('');
  }

  function lookupSchoolStatsAnswer(query) {
    if (!query || query.length < 2 || typeof DASHBOARD_DATA === 'undefined') return '';
    const q = query.trim().toLowerCase();
    const matches = DASHBOARD_DATA.filter(s =>
      (s.name || '').toLowerCase().includes(q) || (s.shortName || '').toLowerCase().includes(q)
    ).slice(0, 3);
    if (matches.length === 0) return '';

    return matches.map(s => {
      const latest = s.y69_2 || s.y69_1 || {};
      const total = latest.total?.total || 0;
      const rooms = latest.total?.rooms || 0;
      const size = total <= 119 ? 'S (ขนาดเล็ก)' : total <= 719 ? 'M (ขนาดกลาง)' : total <= 1679 ? 'L (ขนาดใหญ่)' : 'XL (ขนาดใหญ่พิเศษ)';
      return `
        <div style="background:linear-gradient(135deg, #10233f, #1a365d); color:#fff; border:none; border-radius:12px; padding:16px 18px; margin-bottom:10px; box-shadow:0 4px 16px rgba(16,35,63,0.14);">
          <div style="font-size:11px; color:#facc15; font-weight:700;">ข้อมูลจริงจากฐานข้อมูล DMC Hub (45 โรงเรียน)</div>
          <div style="font-size:15px; font-weight:700; margin:4px 0;">${escapeHtml(s.name)}</div>
          <div style="font-size:12.5px; color:#e2e8f0;">
            อ.${escapeHtml(s.amphoe)} • ${escapeHtml(s.cluster)} | ขนาด: <strong>${size}</strong><br>
            นักเรียนรอบล่าสุด: <strong style="color:#facc15;">${total.toLocaleString()} คน</strong> (${rooms.toLocaleString()} ห้องเรียน)
          </div>
        </div>
      `;
    }).join('');
  }

  function renderFaqs() {
    const el = document.getElementById('khFaqsList');
    const schoolBox = document.getElementById('khSchoolLookupBox');
    if (!el) return;
    const q = (document.getElementById('khFaqSearch')?.value || '').trim().toLowerCase();
    const cat = document.getElementById('khFaqCatFilter')?.value || 'ALL';

    if (schoolBox) {
      schoolBox.innerHTML = q ? lookupSchoolStatsAnswer(q) : '';
    }

    const list = state.faqs.filter(f => {
      const matchCat = cat === 'ALL' || f.category === cat;
      const matchQ = !q || `${f.question} ${f.answer} ${f.tags} ${f.category}`.toLowerCase().includes(q);
      return matchCat && matchQ;
    });

    if (list.length === 0) {
      el.innerHTML = '<div style="padding:24px; text-align:center; color:#64748b; background:#fff; border-radius:12px; border:1px solid rgba(15,23,42,0.06);">ไม่พบหัวข้อถาม–ตอบที่ตรงกับคำค้นหา</div>';
      return;
    }

    el.innerHTML = list.map(f => `
      <details open style="background:#ffffff; border:1px solid rgba(15,23,42,0.06); border-radius:12px; padding:16px 18px; box-shadow:0 2px 10px rgba(15,23,42,0.035);">
        <summary style="cursor:pointer; font-weight:700; color:#10233f; font-size:14px; list-style:none; display:flex; align-items:center; gap:8px;">
          <span style="width:24px; height:24px; border-radius:6px; background:#eff6ff; display:inline-flex; align-items:center; justify-content:center; flex-shrink:0;">${SVG_ICONS.help}</span>
          <span>${escapeHtml(f.question)}</span>
        </summary>
        <div style="margin-top:10px; padding-top:10px; border-top:1px solid #f1f5f9; color:#334155; font-size:13px; line-height:1.65;">
          ${escapeHtml(f.answer)}
        </div>
        <div style="margin-top:10px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; font-size:11px;">
          <span style="background:#eff6ff; color:#1e40af; padding:3px 9px; border-radius:999px; font-weight:600;">${escapeHtml(f.category)}</span>
          <span style="color:#64748b; display:inline-flex; align-items:center; gap:4px;">${SVG_ICONS.book} แหล่งอ้างอิง: <strong>${escapeHtml(f.reference_source)}</strong></span>
        </div>
      </details>
    `).join('');
  }

  function renderActivePublicTab() {
    if (state.activeTab === 'announcements') renderAnnouncements();
    else if (state.activeTab === 'docs') renderDocs();
    else if (state.activeTab === 'faqs') renderFaqs();
  }

  // =========================================================================
  // ADMIN CMS RENDERERS & RPC ACTIONS (PHASE 3)
  // =========================================================================
  function renderAdminList() {
    const listEl = document.getElementById('khAdminItemsList');
    if (!listEl) return;

    if (state.adminTab === 'announcements') {
      listEl.innerHTML = state.announcements.map(a => `
        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; padding:10px 12px; background:#fff; border:1px solid #e2e8f0; border-radius:8px;">
          <div style="min-width:0;">
            <div style="font-weight:700; color:#10233f; font-size:13px;">${a.is_pinned ? (window.dmcSvg ? window.dmcSvg('pin', 13) : '') : ''}${escapeHtml(a.title)}</div>
            <div style="font-size:11px; color:#64748b;">${escapeHtml(a.category)} ${a.deadline_date ? '• ปิดรอบ ' + escapeHtml(a.deadline_date) : ''}</div>
          </div>
          <button type="button" class="kh-admin-del-btn" data-table="dmc_announcements" data-id="${a.id}" style="background:#fee2e2; color:#dc2626; border:1px solid #fecaca; padding:4px 10px; border-radius:6px; font-size:11.5px; font-weight:700; cursor:pointer;">ลบ</button>
        </div>
      `).join('') || '<div style="color:#64748b; font-size:12px;">ยังไม่มีประกาศ</div>';
    } else if (state.adminTab === 'docs') {
      listEl.innerHTML = state.docs.map(d => `
        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; padding:10px 12px; background:#fff; border:1px solid #e2e8f0; border-radius:8px;">
          <div style="min-width:0;">
            <div style="font-weight:700; color:#10233f; font-size:13px;">${window.dmcSvg ? window.dmcSvg('file', 13) : ''}${escapeHtml(d.title)}</div>
            <div style="font-size:11px; color:#64748b;">${escapeHtml(d.category)} • ปี ${escapeHtml(d.academic_year)}</div>
          </div>
          <button type="button" class="kh-admin-del-btn" data-table="dmc_docs" data-id="${d.id}" style="background:#fee2e2; color:#dc2626; border:1px solid #fecaca; padding:4px 10px; border-radius:6px; font-size:11.5px; font-weight:700; cursor:pointer;">ลบ</button>
        </div>
      `).join('') || '<div style="color:#64748b; font-size:12px;">ยังไม่มีเอกสาร</div>';
    } else {
      listEl.innerHTML = state.faqs.map(f => `
        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; padding:10px 12px; background:#fff; border:1px solid #e2e8f0; border-radius:8px;">
          <div style="min-width:0;">
            <div style="font-weight:700; color:#10233f; font-size:13px;">${window.dmcSvg ? window.dmcSvg('book', 13) : ''}${escapeHtml(f.question)}</div>
            <div style="font-size:11px; color:#64748b;">${escapeHtml(f.category)} • ${escapeHtml(f.reference_source)}</div>
          </div>
          <button type="button" class="kh-admin-del-btn" data-table="dmc_faqs" data-id="${f.id}" style="background:#fee2e2; color:#dc2626; border:1px solid #fecaca; padding:4px 10px; border-radius:6px; font-size:11.5px; font-weight:700; cursor:pointer;">ลบ</button>
        </div>
      `).join('') || '<div style="color:#64748b; font-size:12px;">ยังไม่มี FAQ</div>';
    }
  }

  function initKnowledgeHub() {
    const menuPublic = document.getElementById('menuKnowledgeHub');
    const overlayPublic = document.getElementById('knowledgeHubOverlay');
    const btnClosePublic = document.getElementById('btnCloseKnowledgeHub');
    const btnRefreshPublic = document.getElementById('btnRefreshKnowledgeHub');

    const menuAdmin = document.getElementById('menuKnowledgeAdmin');
    const modalAdmin = document.getElementById('knowledgeAdminModal');
    const btnCloseAdmin = document.getElementById('btnCloseKnowledgeAdmin');

    if (!menuPublic || !overlayPublic) return;

    async function openPublicHub() {
      overlayPublic.style.display = 'flex';
      window.dmcTrack?.('menu_click', 'menuKnowledgeHub', { label: 'ศูนย์ความรู้ & ประกาศ DMC' });
      try {
        await loadAllKnowledgeData();
        renderActivePublicTab();
      } catch (err) {
        const el = document.getElementById('khAnnouncementsList');
        if (el) el.innerHTML = `<div style="padding:16px; color:#dc2626; background:#fef2f2; border-radius:8px;">โหลดข้อมูลไม่สำเร็จ: ${escapeHtml(err.message)}</div>`;
      }
    }

    menuPublic.addEventListener('click', (e) => {
      e.preventDefault();
      openPublicHub();
    });
    if (btnClosePublic) btnClosePublic.addEventListener('click', () => { overlayPublic.style.display = 'none'; });
    if (btnRefreshPublic) btnRefreshPublic.addEventListener('click', openPublicHub);

    // Public tabs
    document.querySelectorAll('.kh-tab-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.kh-tab-btn').forEach(b => {
          b.style.background = '#ffffff';
          b.style.color = '#334155';
          b.style.borderColor = '#cbd5e1';
        });
        btn.style.background = '#10233f';
        btn.style.color = '#facc15';
        btn.style.border = 'none';
        btn.style.boxShadow = '0 2px 8px rgba(16,35,63,0.15)';

        state.activeTab = btn.dataset.tab;
        document.getElementById('khPanelAnnouncements').style.display = state.activeTab === 'announcements' ? 'block' : 'none';
        document.getElementById('khPanelDocs').style.display = state.activeTab === 'docs' ? 'block' : 'none';
        document.getElementById('khPanelFaqs').style.display = state.activeTab === 'faqs' ? 'block' : 'none';
        renderActivePublicTab();
      });
    });

    ['khAnnSearch', 'khDocSearch', 'khDocCatFilter', 'khFaqSearch', 'khFaqCatFilter'].forEach(id => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener('input', renderActivePublicTab);
        el.addEventListener('change', renderActivePublicTab);
      }
    });

    // Admin CMS (Phase 3)
    if (menuAdmin && modalAdmin) {
      menuAdmin.addEventListener('click', (e) => {
        e.preventDefault();
        const openCms = async (enteredPin) => {
          state.adminPin = enteredPin || '';
          modalAdmin.style.display = 'flex';
          await loadAllKnowledgeData();
          renderAdminList();
        };
        if (typeof window.openAdminPinGate === 'function') {
          window.openAdminPinGate(openCms, 'ยืนยันรหัสผ่านเพื่อจัดการประกาศ คู่มือ และ FAQ');
        }
      });
    }

    if (btnCloseAdmin) {
      btnCloseAdmin.addEventListener('click', () => {
        state.adminPin = '';
        modalAdmin.style.display = 'none';
      });
    }

    document.querySelectorAll('.kh-admin-tab-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.kh-admin-tab-btn').forEach(b => {
          b.style.background = '#f1f5f9';
          b.style.color = '#334155';
        });
        btn.style.background = '#1e40af';
        btn.style.color = '#ffffff';
        state.adminTab = btn.dataset.tab;
        document.getElementById('khAdminFormAnn').style.display = state.adminTab === 'announcements' ? 'grid' : 'none';
        document.getElementById('khAdminFormDoc').style.display = state.adminTab === 'docs' ? 'grid' : 'none';
        document.getElementById('khAdminFormFaq').style.display = state.adminTab === 'faqs' ? 'grid' : 'none';
        renderAdminList();
      });
    });

    // Save Announcement
    const formAnn = document.getElementById('khAdminFormAnn');
    if (formAnn) {
      formAnn.addEventListener('submit', async (e) => {
        e.preventDefault();
        try {
          const row = {
            title: document.getElementById('khAnnTitle').value,
            body: document.getElementById('khAnnBody').value,
            category: document.getElementById('khAnnCategory').value,
            deadline_date: document.getElementById('khAnnDeadline').value || null,
            link_url: document.getElementById('khAnnLink').value,
            is_pinned: document.getElementById('khAnnPinned').checked
          };
          if (window.dmcSupaAuth?.getToken()) {
            await supaAuthRest('POST', 'dmc_announcements', row);
          } else {
            await supaRpc('dmc_admin_save_announcement', {
              p_pin: state.adminPin, p_id: null,
              p_title: row.title, p_body: row.body, p_category: row.category,
              p_deadline_date: row.deadline_date, p_link_url: row.link_url, p_is_pinned: row.is_pinned
            });
          }
          formAnn.reset();
          await loadAllKnowledgeData();
          renderAdminList();
          renderActivePublicTab();
        } catch (err) {
          alert('บันทึกประกาศไม่สำเร็จ: ' + err.message);
        }
      });
    }

    // Save Doc
    const formDoc = document.getElementById('khAdminFormDoc');
    if (formDoc) {
      formDoc.addEventListener('submit', async (e) => {
        e.preventDefault();
        try {
          const row = {
            title: document.getElementById('khDocTitle').value,
            category: document.getElementById('khDocCategory').value,
            academic_year: document.getElementById('khDocYear').value,
            file_url: document.getElementById('khDocUrl').value,
            description: document.getElementById('khDocDesc').value
          };
          if (window.dmcSupaAuth?.getToken()) {
            await supaAuthRest('POST', 'dmc_docs', row);
          } else {
            await supaRpc('dmc_admin_save_doc', {
              p_pin: state.adminPin, p_id: null,
              p_title: row.title, p_category: row.category, p_academic_year: row.academic_year,
              p_file_url: row.file_url, p_description: row.description
            });
          }
          formDoc.reset();
          await loadAllKnowledgeData();
          renderAdminList();
          renderActivePublicTab();
        } catch (err) {
          alert('บันทึกเอกสารไม่สำเร็จ: ' + err.message);
        }
      });
    }

    // Save FAQ
    const formFaq = document.getElementById('khAdminFormFaq');
    if (formFaq) {
      formFaq.addEventListener('submit', async (e) => {
        e.preventDefault();
        try {
          const row = {
            question: document.getElementById('khFaqQ').value,
            answer: document.getElementById('khFaqA').value,
            category: document.getElementById('khFaqCat').value,
            tags: document.getElementById('khFaqTags').value,
            reference_source: document.getElementById('khFaqRef').value
          };
          if (window.dmcSupaAuth?.getToken()) {
            await supaAuthRest('POST', 'dmc_faqs', row);
          } else {
            await supaRpc('dmc_admin_save_faq', {
              p_pin: state.adminPin, p_id: null,
              p_question: row.question, p_answer: row.answer, p_category: row.category,
              p_tags: row.tags, p_reference_source: row.reference_source
            });
          }
          formFaq.reset();
          await loadAllKnowledgeData();
          renderAdminList();
          renderActivePublicTab();
        } catch (err) {
          alert('บันทึก FAQ ไม่สำเร็จ: ' + err.message);
        }
      });
    }

    // Delete item via RPC
    document.getElementById('khAdminItemsList')?.addEventListener('click', async (e) => {
      const btn = e.target.closest('.kh-admin-del-btn');
      if (!btn) return;
      try {
        if (window.dmcSupaAuth?.getToken()) {
          await supaAuthRest('DELETE', `${btn.dataset.table}?id=eq.${encodeURIComponent(btn.dataset.id)}`);
        } else {
          await supaRpc('dmc_admin_delete_item', {
            p_pin: state.adminPin,
            p_table: btn.dataset.table,
            p_id: Number(btn.dataset.id)
          });
        }
        await loadAllKnowledgeData();
        renderAdminList();
        renderActivePublicTab();
      } catch (err) {
        alert('ลบรายการไม่สำเร็จ: ' + err.message);
      }
    });
  }

  document.addEventListener('DOMContentLoaded', initKnowledgeHub);
})();
