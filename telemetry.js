/**
 * DMC Hub - Anonymous Device Telemetry & Usage Analytics Dashboard (Supabase)
 * Tracks anonymous device IDs, sessions, menu navigation, GIS/Budget actions,
 * and renders a Passcode-protected Usage Analytics Dashboard inside DMC Hub.
 */
(function () {
  'use strict';

  // =========================================================================
  // 1. SUPABASE CONFIGURATION (ใส่ค่า URL และ Anon Key ที่นี่เพื่อให้ทุกเครื่องส่ง Log อัตโนมัติ)
  // =========================================================================
  const DEFAULT_SUPABASE_CONFIG = {
    supabaseUrl: 'https://tbfhdmlfrvxnlgwwwrmw.supabase.co',
    supabaseAnonKey: 'sb_publishable_OWfMvHuS7iN6jR-hUEoF6A_ppjzZxSY'
  };

  function buildSupabaseHeaders(key, extra = {}) {
    const headers = { 'apikey': key, ...extra };
    if (key && !key.startsWith('sb_publishable_')) {
      headers['Authorization'] = `Bearer ${key}`;
    }
    return headers;
  }

  const STORAGE_CFG_KEY = 'dmc_supabase_config';
  const STORAGE_DEV_KEY = 'dmc_device_id';
  const STORAGE_LOC_KEY = 'dmc_local_event_logs';
  const SESSION_ID_KEY = 'dmc_session_id';

  function getSupabaseConfig() {
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_CFG_KEY) || '{}');
      return {
        supabaseUrl: (saved.supabaseUrl || DEFAULT_SUPABASE_CONFIG.supabaseUrl || '').trim().replace(/\/+$/, ''),
        supabaseAnonKey: (saved.supabaseAnonKey || DEFAULT_SUPABASE_CONFIG.supabaseAnonKey || '').trim()
      };
    } catch (_) {
      return { ...DEFAULT_SUPABASE_CONFIG };
    }
  }

  function isSupabaseConfigured(cfg) {
    return Boolean(cfg && cfg.supabaseUrl && cfg.supabaseAnonKey);
  }

  function getOrCreateId(storage, key, prefix) {
    try {
      let id = storage.getItem(key);
      if (!id) {
        const raw = (window.crypto && crypto.randomUUID)
          ? crypto.randomUUID().slice(0, 8).toUpperCase()
          : Math.random().toString(36).slice(2, 10).toUpperCase();
        id = `${prefix}-${raw}`;
        storage.setItem(key, id);
      }
      return id;
    } catch (_) {
      return `${prefix}-ANON`;
    }
  }

  function getDeviceContext() {
    const ua = navigator.userAgent || '';
    let os = 'Other';
    if (/Windows/i.test(ua)) os = 'Windows';
    else if (/iPhone|iPad|iPod/i.test(ua)) os = 'iOS';
    else if (/Android/i.test(ua)) os = 'Android';
    else if (/Mac OS X/i.test(ua)) os = 'macOS';
    else if (/Linux/i.test(ua)) os = 'Linux';

    let browser = 'Other';
    if (/Edg\//i.test(ua)) browser = 'Edge';
    else if (/Chrome\//i.test(ua) && !/Edg\//i.test(ua)) browser = 'Chrome';
    else if (/Safari\//i.test(ua) && !/Chrome\//i.test(ua)) browser = 'Safari';
    else if (/Firefox\//i.test(ua)) browser = 'Firefox';

    const isPwa = window.matchMedia && window.matchMedia('(display-mode: standalone)').matches;
    return {
      os,
      browser,
      screen: `${window.screen?.width || 0}x${window.screen?.height || 0}`,
      mode: isPwa ? 'pwa' : 'web'
    };
  }

  function escapeHtml(str) {
    return String(str ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  // =========================================================================
  // 2. CORE EVENT TRACKER (Local Ring Buffer + Supabase REST POST)
  // =========================================================================
  const deviceId = getOrCreateId(localStorage, STORAGE_DEV_KEY, 'DEV');
  const sessionId = getOrCreateId(sessionStorage, SESSION_ID_KEY, 'SES');
  const deviceCtx = getDeviceContext();
  const GEO_CACHE_KEY = 'dmc_geo_cache';

  let geoInfo = (() => {
    try {
      return JSON.parse(sessionStorage.getItem(GEO_CACHE_KEY) || 'null');
    } catch (_) {
      return null;
    }
  })();

  let geoPromise = null;
  function resolveGeoOnce() {
    if (geoInfo && geoInfo.ip_address) return Promise.resolve(geoInfo);
    if (geoPromise) return geoPromise;

    const fetchWithTimeout = (url, ms = 2500) => {
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), ms);
      return fetch(url, { signal: ctrl.signal }).finally(() => clearTimeout(timer));
    };

    geoPromise = fetchWithTimeout('https://ipinfo.io/json')
      .then(r => {
        if (!r.ok) throw new Error('ipinfo HTTP ' + r.status);
        return r.json();
      })
      .then(d => {
        if (d && d.ip) {
          return {
            ip_address: d.ip,
            region: [d.region || d.city, d.country].filter(Boolean).join(', '),
            isp: d.org || ''
          };
        }
        throw new Error('ipinfo invalid');
      })
      .catch(() =>
        fetchWithTimeout('https://get.geojs.io/v1/ip/geo.json')
          .then(r => r.json())
          .then(d => ({
            ip_address: d.ip || '',
            region: [d.region || d.city, d.country_code].filter(Boolean).join(', '),
            isp: d.organization_name || d.organization || ''
          }))
          .catch(() => ({ ip_address: '', region: '', isp: '' }))
      )
      .then(info => {
        geoInfo = info;
        try {
          if (info.ip_address) sessionStorage.setItem(GEO_CACHE_KEY, JSON.stringify(info));
        } catch (_) {}
        return info;
      });

    return geoPromise;
  }

  function saveToLocalBuffer(entry) {
    try {
      const list = JSON.parse(localStorage.getItem(STORAGE_LOC_KEY) || '[]');
      list.unshift(entry);
      if (list.length > 200) list.length = 200;
      localStorage.setItem(STORAGE_LOC_KEY, JSON.stringify(list));
    } catch (_) {}
  }

  window.dmcTrack = function dmcTrack(eventType, eventTarget = '', eventDetail = {}) {
    const entry = {
      created_at: new Date().toISOString(),
      device_id: deviceId,
      session_id: sessionId,
      event_type: String(eventType || 'unknown'),
      event_target: String(eventTarget || ''),
      event_detail: eventDetail || {},
      os: deviceCtx.os,
      browser: deviceCtx.browser,
      screen: deviceCtx.screen,
      mode: deviceCtx.mode,
      ip_address: geoInfo?.ip_address || '',
      region: geoInfo?.region || '',
      isp: geoInfo?.isp || ''
    };

    saveToLocalBuffer(entry);

    const cfg = getSupabaseConfig();
    if (!isSupabaseConfigured(cfg)) return;

    fetch(`${cfg.supabaseUrl}/rest/v1/dmc_event_logs`, {
      method: 'POST',
      headers: buildSupabaseHeaders(cfg.supabaseAnonKey, {
        'Content-Type': 'application/json',
        'Prefer': 'return=minimal'
      }),
      body: JSON.stringify(entry)
    }).then(r => r.text()).catch(() => {});
  };

  // =========================================================================
  // 3. AUTOMATIC NON-INTRUSIVE GLOBAL HOOKS
  // =========================================================================
  function attachAutoHooks() {
    resolveGeoOnce().finally(() => {
      window.dmcTrack('session_start', 'index.html', { referrer: document.referrer ? 'external' : 'direct' });
    });

    // Menu navigation clicks
    document.querySelectorAll('.nav-item').forEach(item => {
      item.addEventListener('click', () => {
        const label = item.querySelector('span:not(.nav-icon)')?.textContent?.trim() || item.id;
        window.dmcTrack('menu_click', item.id || label, { label });
      });
    });

    // Delegated clicks for high-value actions
    const trackedButtons = {
      btnToggleBuffer5: ['gis_action', 'buffer_5km'],
      btnToggleBuffer10: ['gis_action', 'buffer_10km'],
      btnToggleEquityOverlay: ['gis_action', 'equity_small_school_network'],
      btnToggleSynergyNetwork: ['gis_action', 'synergy_network'],
      btnToggleRoutePlanner: ['gis_action', 'route_planner'],
      btnResetMapView: ['gis_action', 'reset_map'],
      exportAllPeriodsBtn: ['export_excel', 'all_5_periods'],
      exportActiveViewBtn: ['export_excel', 'active_comparison'],
      btnExecutiveMasterExcel: ['export_excel', 'executive_master'],
      btnExecutivePrintPdf: ['print_pdf', 'executive_brief'],
      btnOpenOnePager: ['print_pdf', 'one_pager_a4'],
      openExecutiveSpeechBtn: ['executive_gate', 'speech_synthesizer'],
      btnOpenCopilot: ['executive_gate', 'ai_copilot']
    };

    document.addEventListener('click', (e) => {
      const btn = e.target.closest('button, a');
      if (!btn) return;
      if (btn.id && trackedButtons[btn.id]) {
        const [evType, evTarget] = trackedButtons[btn.id];
        window.dmcTrack(evType, evTarget, { id: btn.id });
      }
    });

    // Track CSV Validator usage & school selector changes
    const csvInput = document.getElementById('csvValidatorInput');
    if (csvInput) {
      csvInput.addEventListener('change', () => {
        const fname = csvInput.files?.[0]?.name || 'unknown.csv';
        window.dmcTrack('csv_validate', fname);
      });
    }

    const schoolSel = document.getElementById('schoolSelector');
    if (schoolSel) {
      schoolSel.addEventListener('change', () => {
        window.dmcTrack('school_filter', schoolSel.value);
      });
    }
  }

  // =========================================================================
  // 4. USAGE ANALYTICS DASHBOARD MODAL (PASSCODE PROTECTED)
  // =========================================================================
  let usageMenuChart = null;
  let usageDeviceChart = null;
  let cachedEvents = [];

  async function fetchUsageEvents() {
    const cfg = getSupabaseConfig();
    if (!isSupabaseConfigured(cfg)) {
      try {
        return {
          source: 'local',
          rows: JSON.parse(localStorage.getItem(STORAGE_LOC_KEY) || '[]')
        };
      } catch (_) {
        return { source: 'local', rows: [] };
      }
    }

    const res = await fetch(`${cfg.supabaseUrl}/rest/v1/dmc_event_logs?select=*&order=created_at.desc&limit=500`, {
      headers: buildSupabaseHeaders(cfg.supabaseAnonKey)
    });
    if (!res.ok) throw new Error(`Supabase HTTP ${res.status}`);
    const rows = await res.json();
    return { source: 'supabase', rows };
  }

  function formatShortIsp(raw) {
    if (!raw) return '';
    let s = String(raw).replace(/^AS\d+\s+/i, '').trim();
    if (/advanced wireless|ais/i.test(s)) return 'AIS';
    if (/true\s*(internet|move|online)?/i.test(s)) return 'True';
    if (/triple\s*t|3bb/i.test(s)) return '3BB';
    if (/national telecom|tot\b|cat\b/i.test(s)) return 'NT';
    if (/dtac|total access/i.test(s)) return 'DTAC';
    s = s.replace(/\s*(company\s*limited|co\.,?\s*ltd\.?|public|pcl\.?)/gi, '').trim();
    return s.length > 16 ? s.slice(0, 15) + '…' : s;
  }

  function renderUsageDashboard(source, rows) {
    cachedEvents = rows || [];
    const badgeEl = document.getElementById('usageConnBadge');
    if (badgeEl) {
      if (source === 'supabase') {
        badgeEl.textContent = '🟢 LIVE • เชื่อมต่อ Supabase (ข้อมูลรวมทุกเครื่อง)';
        badgeEl.style.background = 'rgba(14, 203, 129, 0.14)';
        badgeEl.style.color = '#0ecb81';
        badgeEl.style.border = '1px solid rgba(14, 203, 129, 0.35)';
      } else {
        badgeEl.textContent = '🟡 LOCAL PREVIEW • แสดง Log เครื่องนี้';
        badgeEl.style.background = 'rgba(246, 70, 93, 0.14)';
        badgeEl.style.color = '#f6465d';
        badgeEl.style.border = '1px solid rgba(246, 70, 93, 0.35)';
      }
    }

    const uniqueDevices = new Set(cachedEvents.map(r => r.device_id));
    const uniqueSessions = new Set(cachedEvents.map(r => r.session_id));

    const targetCounts = {};
    const osCounts = {};
    cachedEvents.forEach(r => {
      const key = r.event_type === 'menu_click'
        ? (r.event_detail?.label || r.event_target || 'menu')
        : `${r.event_type}:${r.event_target || '-'}`;
      targetCounts[key] = (targetCounts[key] || 0) + 1;
      const osKey = `${r.os || 'Other'} (${r.browser || 'Other'})`;
      osCounts[osKey] = (osCounts[osKey] || 0) + 1;
    });

    const topEntry = Object.entries(targetCounts).sort((a, b) => b[1] - a[1])[0];

    const kpiEvents = document.getElementById('usageKpiEvents');
    const kpiDevices = document.getElementById('usageKpiDevices');
    const kpiSessions = document.getElementById('usageKpiSessions');
    const kpiTop = document.getElementById('usageKpiTopAction');

    if (kpiEvents) kpiEvents.textContent = cachedEvents.length.toLocaleString();
    if (kpiDevices) kpiDevices.textContent = uniqueDevices.size.toLocaleString();
    if (kpiSessions) kpiSessions.textContent = uniqueSessions.size.toLocaleString();
    if (kpiTop) kpiTop.textContent = topEntry ? `${topEntry[0]} (${topEntry[1]})` : '-';

    // Charts (Stock-Ticker / Trading Terminal Dark Theme)
    if (typeof Chart !== 'undefined') {
      const top8 = Object.entries(targetCounts).sort((a, b) => b[1] - a[1]).slice(0, 8);
      const ctxMenu = document.getElementById('usageMenuChart');
      if (ctxMenu) {
        if (usageMenuChart) usageMenuChart.destroy();
        usageMenuChart = new Chart(ctxMenu, {
          type: 'bar',
          data: {
            labels: top8.map(x => x[0]),
            datasets: [{
              label: 'จำนวนครั้ง',
              data: top8.map(x => x[1]),
              backgroundColor: top8.map((_, i) => i === 0 ? '#4361ee' : (i % 2 === 1 ? '#0ecb81' : '#f6465d')),
              borderRadius: 4
            }]
          },
          options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
              x: {
                beginAtZero: true,
                ticks: { precision: 0, color: '#7c849b' },
                grid: { color: 'rgba(255, 255, 255, 0.05)' }
              },
              y: {
                ticks: { color: '#b8bfcf', font: { size: 11 } },
                grid: { display: false }
              }
            }
          }
        });
      }

      const osEntries = Object.entries(osCounts).sort((a, b) => b[1] - a[1]).slice(0, 6);
      const ctxDev = document.getElementById('usageDeviceChart');
      if (ctxDev) {
        if (usageDeviceChart) usageDeviceChart.destroy();
        usageDeviceChart = new Chart(ctxDev, {
          type: 'doughnut',
          data: {
            labels: osEntries.map(x => x[0]),
            datasets: [{
              data: osEntries.map(x => x[1]),
              backgroundColor: ['#4361ee', '#0ecb81', '#f6465d', '#8b5cf6', '#f59e0b', '#38bdf8'],
              borderColor: '#2a2d3d',
              borderWidth: 2
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: {
                position: 'bottom',
                labels: { boxWidth: 12, color: '#b8bfcf', font: { size: 11 } }
              }
            }
          }
        });
      }
    }

    renderUsageTable();
  }

  function renderUsageTable() {
    const tbody = document.getElementById('usageLogTableBody');
    const filterType = document.getElementById('usageEventFilter')?.value || 'ALL';
    if (!tbody) return;

    const filtered = cachedEvents.filter(r => filterType === 'ALL' || r.event_type === filterType).slice(0, 100);
    if (filtered.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:#94a3b8; padding:16px;">ยังไม่มี Event Log ในหมวดนี้</td></tr>';
      return;
    }

    tbody.innerHTML = filtered.map(r => {
      const dt = new Date(r.created_at);
      const timeStr = isNaN(dt.getTime()) ? r.created_at : dt.toLocaleString('th-TH');
      const shortIsp = formatShortIsp(r.isp);
      const shortRegion = (r.region || '').replace(/,\s*TH$/i, '');
      const geoLabel = r.ip_address
        ? `${r.ip_address}${shortRegion ? ' • ' + shortRegion : ''}${shortIsp ? ' (' + shortIsp + ')' : ''}`
        : '-';
      const isAlertEvent = r.event_type === 'executive_gate' || r.event_type === 'csv_validate';
      const badgeColor = isAlertEvent ? '#f6465d' : '#0ecb81';
      return `
        <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.05);">
          <td style="white-space:nowrap; font-size:11.5px; color:#7c849b;">${escapeHtml(timeStr)}</td>
          <td><code style="font-size:11px; background:rgba(67,97,238,0.18); color:#818cf8; border:1px solid rgba(67,97,238,0.35); padding:2px 7px; border-radius:4px;">${escapeHtml(r.device_id)}</code></td>
          <td><span style="display:inline-block; color:${badgeColor}; font-size:11.5px; font-weight:700;">${escapeHtml(r.event_type)}</span></td>
          <td style="font-weight:600; color:#ffffff;">${escapeHtml(r.event_target || '-')}</td>
          <td style="font-size:11.5px; color:#b8bfcf; white-space:nowrap;">${escapeHtml(geoLabel)}</td>
          <td style="font-size:11.5px; color:#7c849b; white-space:nowrap;">${escapeHtml(r.os || '-')} / ${escapeHtml(r.browser || '-')}</td>
        </tr>
      `;
    }).join('');
  }

  function initUsageAnalyticsModal() {
    const menuBtn = document.getElementById('menuUsageAnalytics');
    const authModal = document.getElementById('usageAuthModal');
    const pinInput = document.getElementById('usagePinInput');
    const btnSubmitPin = document.getElementById('btnSubmitUsagePin');
    const btnCancelPin = document.getElementById('btnCancelUsagePin');
    const pinErrorMsg = document.getElementById('usagePinErrorMsg');

    const modal = document.getElementById('usageAnalyticsModal');
    const btnClose = document.getElementById('btnCloseUsageModal');
    const btnRefresh = document.getElementById('btnRefreshUsageLogs');
    const btnExportCsv = document.getElementById('btnExportUsageCsv');
    const filterSel = document.getElementById('usageEventFilter');

    const urlInput = document.getElementById('supabaseUrlInput');
    const keyInput = document.getElementById('supabaseAnonKeyInput');
    const btnSaveCfg = document.getElementById('btnSaveSupabaseConfig');
    const btnClearCfg = document.getElementById('btnClearSupabaseConfig');

    if (!menuBtn || !modal || !authModal) return;

    function openAuth() {
      authModal.style.display = 'flex';
      if (pinErrorMsg) pinErrorMsg.style.display = 'none';
      if (pinInput) {
        pinInput.value = '';
        setTimeout(() => pinInput.focus(), 100);
      }
    }

    async function loadAndShowDashboard() {
      modal.style.display = 'flex';
      const cfg = getSupabaseConfig();
      if (urlInput) urlInput.value = cfg.supabaseUrl;
      if (keyInput) keyInput.value = cfg.supabaseAnonKey;

      try {
        const { source, rows } = await fetchUsageEvents();
        renderUsageDashboard(source, rows);
      } catch (err) {
        const badgeEl = document.getElementById('usageConnBadge');
        if (badgeEl) {
          badgeEl.textContent = `🔴 เชื่อมต่อ Supabase ไม่สำเร็จ: ${err.message}`;
          badgeEl.style.background = '#fee2e2';
          badgeEl.style.color = '#991b1b';
        }
      }
    }

    async function handlePin() {
      const pin = pinInput ? pinInput.value.trim() : '';
      const ok = window.verifyExecutivePasscode ? await window.verifyExecutivePasscode(pin) : false;
      if (ok) {
        authModal.style.display = 'none';
        if (pinInput) pinInput.value = '';
        await loadAndShowDashboard();
      } else {
        if (pinErrorMsg) pinErrorMsg.style.display = 'block';
        if (pinInput) { pinInput.value = ''; pinInput.focus(); }
      }
    }

    menuBtn.addEventListener('click', (e) => {
      e.preventDefault();
      openAuth();
    });
    window.openUsageAnalyticsAuthModal = openAuth;

    if (btnSubmitPin) btnSubmitPin.addEventListener('click', handlePin);
    if (btnCancelPin) btnCancelPin.addEventListener('click', () => { authModal.style.display = 'none'; });
    if (pinInput) {
      pinInput.addEventListener('input', () => { if (pinInput.value.trim().length === 4) handlePin(); });
      pinInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') handlePin(); });
    }

    if (btnClose) btnClose.addEventListener('click', () => { modal.style.display = 'none'; });
    if (btnRefresh) btnRefresh.addEventListener('click', loadAndShowDashboard);
    if (filterSel) filterSel.addEventListener('change', renderUsageTable);

    if (btnSaveCfg) {
      btnSaveCfg.addEventListener('click', () => {
        const u = urlInput ? urlInput.value.trim().replace(/\/+$/, '') : '';
        const k = keyInput ? keyInput.value.trim() : '';
        try {
          localStorage.setItem(STORAGE_CFG_KEY, JSON.stringify({ supabaseUrl: u, supabaseAnonKey: k }));
          loadAndShowDashboard();
        } catch (err) {
          alert('บันทึกไม่สำเร็จ: ' + err.message);
        }
      });
    }

    if (btnClearCfg) {
      btnClearCfg.addEventListener('click', () => {
        try { localStorage.removeItem(STORAGE_CFG_KEY); } catch (_) {}
        if (urlInput) urlInput.value = '';
        if (keyInput) keyInput.value = '';
        loadAndShowDashboard();
      });
    }

    if (btnExportCsv) {
      btnExportCsv.addEventListener('click', () => {
        const header = ['created_at', 'device_id', 'session_id', 'event_type', 'event_target', 'ip_address', 'region', 'isp', 'os', 'browser', 'screen', 'mode'];
        const csvRows = [header.join(',')].concat(
          cachedEvents.map(r => header.map(h => `"${String(r[h] ?? '').replace(/"/g, '""')}"`).join(','))
        );
        const blob = new Blob(['\uFEFF' + csvRows.join('\r\n')], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `DMC_Hub_Usage_Logs_${new Date().toISOString().slice(0, 10)}.csv`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
      });
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    attachAutoHooks();
    initUsageAnalyticsModal();
  });
})();
