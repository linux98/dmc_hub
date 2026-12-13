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

  const SUPA_TOKEN_KEY = 'dmc_supa_access_token';
  const SUPA_EMAIL_KEY = 'dmc_supa_user_email';

  function getSupaAccessToken() {
    try { return sessionStorage.getItem(SUPA_TOKEN_KEY) || ''; } catch (_) { return ''; }
  }
  function getSupaUserEmail() {
    try { return sessionStorage.getItem(SUPA_EMAIL_KEY) || ''; } catch (_) { return ''; }
  }

  function buildSupabaseHeaders(key, extra = {}) {
    const headers = { 'apikey': key, ...extra };
    const userJwt = getSupaAccessToken();
    if (userJwt) {
      headers['Authorization'] = `Bearer ${userJwt}`;
    } else if (key && !key.startsWith('sb_publishable_')) {
      headers['Authorization'] = `Bearer ${key}`;
    }
    return headers;
  }

  window.dmcSupaAuth = {
    getToken: getSupaAccessToken,
    getEmail: getSupaUserEmail,
    async signIn(email, password) {
      const cfg = getSupabaseConfig();
      if (!isSupabaseConfigured(cfg)) throw new Error('ยังไม่ได้ตั้งค่า Supabase URL / Key');
      const res = await fetch(`${cfg.supabaseUrl}/auth/v1/token?grant_type=password`, {
        method: 'POST',
        headers: { 'apikey': cfg.supabaseAnonKey, 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: String(email || '').trim(), password: String(password || '') })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.access_token) {
        throw new Error(data.error_description || data.msg || 'อีเมลหรือรหัสผ่านไม่ถูกต้อง');
      }
      try {
        sessionStorage.setItem(SUPA_TOKEN_KEY, data.access_token);
        sessionStorage.setItem(SUPA_EMAIL_KEY, data.user?.email || email);
      } catch (_) {}
      return data;
    },
    signOut() {
      try {
        sessionStorage.removeItem(SUPA_TOKEN_KEY);
        sessionStorage.removeItem(SUPA_EMAIL_KEY);
      } catch (_) {}
    }
  };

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

  let usageSparkChart = null;

  function renderUsageDashboard(source, rows) {
    cachedEvents = rows || [];
    const badgeEl = document.getElementById('usageConnBadge');
    if (badgeEl) {
      if (source === 'supabase') {
        badgeEl.innerHTML = `${window.dmcSvg ? window.dmcSvg('dotGreen', 10) : ''} LIVE • เชื่อมต่อ Supabase (ข้อมูลรวมทุกเครื่อง)`;
        badgeEl.style.background = '#dcfce7';
        badgeEl.style.color = '#166534';
        badgeEl.style.border = '1px solid #86efac';
      } else {
        badgeEl.innerHTML = `${window.dmcSvg ? window.dmcSvg('dotAmber', 10) : ''} LOCAL PREVIEW • แสดง Log เครื่องนี้`;
        badgeEl.style.background = '#fef3c7';
        badgeEl.style.color = '#92400e';
        badgeEl.style.border = '1px solid #fde68a';
      }
    }

    const uniqueDevices = new Set(cachedEvents.map(r => r.device_id));
    const uniqueSessions = new Set(cachedEvents.map(r => r.session_id));

    const targetCounts = {};
    const osCounts = {};
    const deviceStats = {};
    cachedEvents.forEach(r => {
      const key = r.event_type === 'menu_click'
        ? (r.event_detail?.label || r.event_target || 'menu')
        : `${r.event_type}:${r.event_target || '-'}`;
      targetCounts[key] = (targetCounts[key] || 0) + 1;
      const osKey = `${r.os || 'Other'} (${r.browser || 'Other'})`;
      osCounts[osKey] = (osCounts[osKey] || 0) + 1;

      if (!deviceStats[r.device_id]) {
        deviceStats[r.device_id] = {
          id: r.device_id,
          count: 0,
          os: r.os || 'Other',
          browser: r.browser || 'Other',
          region: (r.region || '').replace(/,\s*TH$/i, '') || 'Thailand',
          isp: formatShortIsp(r.isp) || 'Direct'
        };
      }
      deviceStats[r.device_id].count += 1;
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

    // Charts (Crypto Admin Dark Navy Theme)
    if (typeof Chart !== 'undefined') {
      // 1. Top-Left Spark Area Chart (Highest Volume style)
      const ctxSpark = document.getElementById('usageSparkChart');
      if (ctxSpark) {
        if (usageSparkChart) usageSparkChart.destroy();
        const buckets = {};
        cachedEvents.slice().reverse().forEach(r => {
          const d = new Date(r.created_at);
          const lbl = isNaN(d.getTime()) ? 'now' : `${String(d.getHours()).padStart(2, '0')}:${String(Math.floor(d.getMinutes() / 10) * 10).padStart(2, '0')}`;
          buckets[lbl] = (buckets[lbl] || 0) + 1;
        });
        const sparkLabels = Object.keys(buckets).slice(-12);
        const sparkData = sparkLabels.map(k => buckets[k]);
        const c2d = ctxSpark.getContext('2d');
        const grad = c2d.createLinearGradient(0, 0, 0, 84);
        grad.addColorStop(0, 'rgba(30, 64, 175, 0.32)');
        grad.addColorStop(1, 'rgba(30, 64, 175, 0.0)');
        usageSparkChart = new Chart(ctxSpark, {
          type: 'line',
          data: {
            labels: sparkLabels.length ? sparkLabels : ['00:00'],
            datasets: [{
              data: sparkData.length ? sparkData : [0],
              borderColor: '#1e40af',
              borderWidth: 2.2,
              backgroundColor: grad,
              fill: true,
              tension: 0.35,
              pointRadius: 0
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false }, tooltip: { enabled: true } },
            scales: {
              x: { display: false },
              y: { display: false, beginAtZero: true }
            }
          }
        });
      }

      // 2. Top-Right Ring Gauge (Balance Ring style)
      const osEntries = Object.entries(osCounts).sort((a, b) => b[1] - a[1]).slice(0, 5);
      const totalOs = osEntries.reduce((s, x) => s + x[1], 0) || 1;
      const topPct = osEntries.length ? Math.round((osEntries[0][1] / totalOs) * 100) : 100;
      const ringTxt = document.getElementById('usageRingCenterText');
      if (ringTxt) ringTxt.textContent = `${topPct}%`;

      const ctxDev = document.getElementById('usageDeviceChart');
      if (ctxDev) {
        if (usageDeviceChart) usageDeviceChart.destroy();
        usageDeviceChart = new Chart(ctxDev, {
          type: 'doughnut',
          data: {
            labels: osEntries.map(x => x[0]),
            datasets: [{
              data: osEntries.map(x => x[1]),
              backgroundColor: ['#10233f', '#c59b27', '#1e40af', '#0284c7', '#16a34a'],
              borderWidth: 0
            }]
          },
          options: {
            cutout: '76%',
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } }
          }
        });
      }

      // 3. Bottom-Left Top 8 Features Bar Chart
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
              backgroundColor: top8.map((_, i) => i === 0 ? '#10233f' : (i % 2 === 1 ? '#1e40af' : '#c59b27')),
              borderRadius: 5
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
                ticks: { precision: 0, color: '#64748b', font: { size: 10.5 } },
                grid: { color: '#f1f5f9' }
              },
              y: {
                ticks: { color: '#1e293b', font: { size: 11 } },
                grid: { display: false }
              }
            }
          }
        });
      }
    }

    // 4. Bottom-Right 4 Stacked Device Cards (Indigo-Gold-Blue Official Theme)
    const stackEl = document.getElementById('usageDeviceCardsStack');
    if (stackEl) {
      const top4Devices = Object.values(deviceStats).sort((a, b) => b.count - a.count).slice(0, 4);
      const iconBgColors = ['#10233f', '#c59b27', '#1e40af', '#0284c7'];
      const iconTextColors = ['#facc15', '#10233f', '#ffffff', '#ffffff'];
      stackEl.innerHTML = top4Devices.map((d, idx) => `
        <div style="background: #ffffff; border: 1px solid rgba(15,23,42,0.06); border-radius: 12px; padding: 12px 16px; display: flex; align-items: center; justify-content: space-between; gap: 12px; box-shadow: 0 2px 10px rgba(15,23,42,0.035);">
          <div style="display: flex; align-items: center; gap: 12px; min-width: 0;">
            <div style="width: 34px; height: 34px; border-radius: 10px; background: ${iconBgColors[idx % 4]}; color: ${iconTextColors[idx % 4]}; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 13px; flex-shrink: 0;">${escapeHtml(d.os.slice(0, 2).toUpperCase())}</div>
            <div style="min-width: 0;">
              <div style="font-size: 13px; font-weight: 700; color: #10233f; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">${escapeHtml(d.id)}</div>
              <div style="font-size: 11px; color: #64748b;">${escapeHtml(d.region)} • ${escapeHtml(d.isp)}</div>
            </div>
          </div>
          <div style="text-align: right; flex-shrink: 0;">
            <span style="background: #eff6ff; color: #1e40af; border: 1px solid #bfdbfe; padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 700;">${d.count} Events</span>
          </div>
        </div>
      `).join('') || '<div style="color:#64748b; font-size:12px; padding:12px;">ยังไม่มีข้อมูลอุปกรณ์</div>';
    }

    renderUsageTable();
  }

  function renderUsageTable() {
    const tbody = document.getElementById('usageLogTableBody');
    const filterType = document.getElementById('usageEventFilter')?.value || 'ALL';
    const searchQ = (document.getElementById('usageSearchInput')?.value || '').trim().toLowerCase();
    if (!tbody) return;

    const filtered = cachedEvents.filter(r => {
      const matchType = filterType === 'ALL' || r.event_type === filterType;
      if (!matchType) return false;
      if (!searchQ) return true;
      const hay = `${r.event_target || ''} ${r.device_id || ''} ${r.ip_address || ''} ${r.region || ''} ${r.isp || ''}`.toLowerCase();
      return hay.includes(searchQ);
    }).slice(0, 100);

    if (filtered.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:#6e7b99; padding:18px;">ยังไม่มี Event Log ที่ตรงเงื่อนไข</td></tr>';
      return;
    }

    const iconMap = {
      session_start: { bg: '#c59b27', svg: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg>' },
      menu_click: { bg: '#1e40af', svg: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>' },
      gis_action: { bg: '#0284c7', svg: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"></polygon></svg>' },
      export_excel: { bg: '#16a34a', svg: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>' },
      print_pdf: { bg: '#7c3aed', svg: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 6 2 18 2 18 9"></polyline><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"></path><rect x="6" y="14" width="12" height="8"></rect></svg>' },
      csv_validate: { bg: '#c59b27', svg: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>' },
      executive_gate: { bg: '#dc2626', svg: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>' },
      school_filter: { bg: '#10233f', svg: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path></svg>' }
    };

    tbody.innerHTML = filtered.map(r => {
      const dt = new Date(r.created_at);
      const timeStr = isNaN(dt.getTime()) ? r.created_at : dt.toLocaleString('th-TH');
      const shortIsp = formatShortIsp(r.isp) || '-';
      const shortRegion = (r.region || '').replace(/,\s*TH$/i, '');
      const geoLabel = r.ip_address ? `${r.ip_address}${shortRegion ? ' • ' + shortRegion : ''}` : '-';
      const ico = iconMap[r.event_type] || { bg: '#1e40af', svg: '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"></circle></svg>' };

      let statusLabel = 'Completed';
      let statusBg = '#1ad2a6';
      if (r.event_type === 'executive_gate') { statusLabel = 'Security'; statusBg = '#ef5350'; }
      else if (r.event_type === 'csv_validate' || r.event_type === 'school_filter') { statusLabel = 'Verified'; statusBg = '#f59e0b'; }

      return `
        <tr style="border-bottom: 1px solid #f1f5f9;">
          <td>
            <div style="display: flex; align-items: center; gap: 10px;">
              <div style="width: 28px; height: 28px; border-radius: 8px; background: ${ico.bg}; color: #ffffff; display: flex; align-items: center; justify-content: center; flex-shrink: 0;">${ico.svg}</div>
              <div>
                <div style="font-weight: 700; color: #10233f; font-size: 12px;">${escapeHtml(r.event_target || r.event_type)}</div>
                <div style="font-size: 10.5px; color: #64748b;">${escapeHtml(r.event_type)} • ${escapeHtml(r.os || '-')}</div>
              </div>
            </div>
          </td>
          <td style="font-size: 11.5px; color: #1e40af; font-family: monospace; font-weight: 600;">#${escapeHtml(r.device_id)}</td>
          <td style="font-size: 11.5px; color: #334155; white-space: nowrap;">${escapeHtml(geoLabel)}</td>
          <td style="font-size: 11.5px; color: #64748b; white-space: nowrap;">${escapeHtml(timeStr)}</td>
          <td><span style="display: inline-block; background: ${statusBg}; color: #ffffff; padding: 2px 10px; border-radius: 999px; font-size: 10.5px; font-weight: 700;">${statusLabel}</span></td>
          <td style="font-size: 11.5px; color: #10233f; font-weight: 700; text-align: right; white-space: nowrap;">${escapeHtml(shortIsp)}</td>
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

    let pendingUnlockAction = null;
    const authDesc = authModal.querySelector('p');
    const defaultAuthDesc = authDesc ? authDesc.textContent : '';

    const pinTab = document.getElementById('authModePinTab');
    const supaTab = document.getElementById('authModeSupaTab');
    const pinPanel = document.getElementById('authModePinPanel');
    const supaPanel = document.getElementById('authModeSupaPanel');
    const sessionBanner = document.getElementById('supaAuthSessionBanner');
    const sessionEmailEl = document.getElementById('supaAuthUserEmail');
    const btnSignOut = document.getElementById('btnSupaSignOut');
    const emailInput = document.getElementById('supaAuthEmailInput');
    const passInput = document.getElementById('supaAuthPasswordInput');
    const btnSubmitSupa = document.getElementById('btnSubmitSupaAuth');
    const btnCancelSupa = document.getElementById('btnCancelSupaAuth');
    const supaErrMsg = document.getElementById('supaAuthErrorMsg');

    function setAuthMode(mode) {
      const isPin = mode === 'pin';
      if (pinPanel) pinPanel.style.display = isPin ? 'block' : 'none';
      if (supaPanel) supaPanel.style.display = isPin ? 'none' : 'block';
      if (pinTab) {
        pinTab.style.background = isPin ? '#10233f' : '#f1f5f9';
        pinTab.style.color = isPin ? '#ffffff' : '#475569';
      }
      if (supaTab) {
        supaTab.style.background = isPin ? '#f1f5f9' : '#1e40af';
        supaTab.style.color = isPin ? '#475569' : '#ffffff';
      }
    }

    function refreshSessionBanner() {
      const em = getSupaUserEmail();
      if (sessionBanner && sessionEmailEl) {
        if (em && getSupaAccessToken()) {
          sessionEmailEl.textContent = `RBAC: ${em}`;
          sessionBanner.style.display = 'flex';
        } else {
          sessionBanner.style.display = 'none';
        }
      }
    }

    if (pinTab) pinTab.addEventListener('click', () => setAuthMode('pin'));
    if (supaTab) supaTab.addEventListener('click', () => setAuthMode('supa'));
    if (btnCancelSupa) btnCancelSupa.addEventListener('click', () => { authModal.style.display = 'none'; });
    if (btnSignOut) {
      btnSignOut.addEventListener('click', () => {
        window.dmcSupaAuth.signOut();
        refreshSessionBanner();
      });
    }
    if (btnSubmitSupa) {
      btnSubmitSupa.addEventListener('click', async () => {
        if (supaErrMsg) supaErrMsg.style.display = 'none';
        const em = emailInput ? emailInput.value.trim() : '';
        const pw = passInput ? passInput.value : '';
        if (!em || !pw) {
          if (supaErrMsg) { supaErrMsg.textContent = 'กรุณากรอกอีเมลและรหัสผ่าน'; supaErrMsg.style.display = 'block'; }
          return;
        }
        btnSubmitSupa.disabled = true;
        try {
          await window.dmcSupaAuth.signIn(em, pw);
          refreshSessionBanner();
          authModal.style.display = 'none';
          if (passInput) passInput.value = '';
          const action = pendingUnlockAction || loadAndShowDashboard;
          pendingUnlockAction = null;
          await action();
        } catch (err) {
          if (supaErrMsg) { supaErrMsg.textContent = err.message; supaErrMsg.style.display = 'block'; }
        } finally {
          btnSubmitSupa.disabled = false;
        }
      });
    }

    function openAuth(onSuccess = null, customDesc = '') {
      const action = typeof onSuccess === 'function' ? onSuccess : loadAndShowDashboard;
      if (getSupaAccessToken()) {
        action();
        return;
      }
      pendingUnlockAction = action;
      if (authDesc) authDesc.textContent = customDesc || defaultAuthDesc;
      refreshSessionBanner();
      setAuthMode('pin');
      authModal.style.display = 'flex';
      if (pinErrorMsg) pinErrorMsg.style.display = 'none';
      if (supaErrMsg) supaErrMsg.style.display = 'none';
      if (pinInput) {
        pinInput.value = '';
        setTimeout(() => pinInput.focus(), 100);
      }
    }
    window.openAdminPinGate = openAuth;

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
          badgeEl.innerHTML = `${window.dmcSvg ? window.dmcSvg('dotRed', 10) : ''} เชื่อมต่อ Supabase ไม่สำเร็จ`;
          const errSpan = document.createElement('span');
          errSpan.textContent = `: ${err.message}`;
          badgeEl.appendChild(errSpan);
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
        const action = pendingUnlockAction || loadAndShowDashboard;
        pendingUnlockAction = null;
        await action(pin);
      } else {
        if (pinErrorMsg) pinErrorMsg.style.display = 'block';
        if (pinInput) { pinInput.value = ''; pinInput.focus(); }
      }
    }

    menuBtn.addEventListener('click', (e) => {
      e.preventDefault();
      openAuth(loadAndShowDashboard);
    });
    window.openUsageAnalyticsAuthModal = () => openAuth(loadAndShowDashboard);

    if (btnSubmitPin) btnSubmitPin.addEventListener('click', handlePin);
    if (btnCancelPin) btnCancelPin.addEventListener('click', () => { authModal.style.display = 'none'; });
    if (pinInput) {
      pinInput.addEventListener('input', () => { if (pinInput.value.trim().length === 4) handlePin(); });
      pinInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') handlePin(); });
    }

    if (btnClose) btnClose.addEventListener('click', () => { modal.style.display = 'none'; });
    if (btnRefresh) btnRefresh.addEventListener('click', loadAndShowDashboard);
    if (filterSel) filterSel.addEventListener('change', renderUsageTable);

    const searchInp = document.getElementById('usageSearchInput');
    const searchBtn = document.getElementById('btnUsageSearch');
    if (searchInp) searchInp.addEventListener('input', renderUsageTable);
    if (searchBtn) searchBtn.addEventListener('click', renderUsageTable);

    const cfgDrawer = document.getElementById('supaCfgDrawer');
    const btnToggleDrawer = document.getElementById('btnToggleSupaCfgDrawer');
    const btnQuickCfg = document.getElementById('btnQuickCfgUsage');
    const btnQuickRef = document.getElementById('btnQuickRefreshUsage');
    const toggleDrawer = () => {
      if (cfgDrawer) cfgDrawer.style.display = cfgDrawer.style.display === 'none' ? 'block' : 'none';
    };
    if (btnToggleDrawer) btnToggleDrawer.addEventListener('click', toggleDrawer);
    if (btnQuickCfg) btnQuickCfg.addEventListener('click', toggleDrawer);
    if (btnQuickRef) btnQuickRef.addEventListener('click', loadAndShowDashboard);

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

  function initAdminMenuStealth() {
    let adminNavUnlocked = false;
    const adminEls = () => document.querySelectorAll('.admin-only-nav');
    const trigger = document.getElementById('adminUnlockTrigger');
    const lockBtn = document.getElementById('btnLockAdminNav');

    function setAdminNavVisible(show) {
      adminNavUnlocked = show;
      adminEls().forEach(el => {
        el.style.display = show ? '' : 'none';
      });
    }

    function requestReveal() {
      if (adminNavUnlocked) {
        const hdr = document.getElementById('adminNavHeader');
        if (hdr) hdr.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        return;
      }
      if (typeof window.openAdminPinGate === 'function') {
        window.openAdminPinGate(() => {
          setAdminNavVisible(true);
          window.dmcTrack?.('executive_gate', 'admin_menu_revealed');
        }, 'ยืนยันรหัสผ่านเพื่อแสดงเมนูผู้บริหาร & ผู้ดูแลระบบ (Admin)');
      }
    }

    if (trigger) trigger.addEventListener('click', requestReveal);
    if (lockBtn) {
      lockBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        setAdminNavVisible(false);
      });
    }
    document.addEventListener('keydown', (e) => {
      if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'a') {
        e.preventDefault();
        requestReveal();
      }
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    attachAutoHooks();
    initUsageAnalyticsModal();
    initAdminMenuStealth();
  });
})();
