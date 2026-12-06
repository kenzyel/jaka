/* ==========================================================================
   JAKA Local Video Controller
   Enables importing locally downloaded videos (drag & drop, file picker, or
   native PC browse) into Workspace, Full Video Studio, AI Short Clips,
   Manual Video Trimmer, and MP3 Extraction.
   ========================================================================== */

(function () {
  const ALLOWED_EXTS = ['.mp4', '.mov', '.mkv', '.webm', '.avi', '.m4v'];

  window.__jakaLocalState = {
    active: false,
    action: 'type_local_video',
    filePath: '',
    itemId: '',
    info: null,
    uploading: false,
  };

  function _formatBytes(bytes) {
    const b = Number(bytes || 0);
    if (!b) return '0 B';
    const units = ['B', 'KB', 'MB', 'GB'];
    let i = 0;
    let val = b;
    while (val >= 1024 && i < units.length - 1) {
      val /= 1024;
      i += 1;
    }
    return `${val.toFixed(i >= 2 ? 1 : 0)} ${units[i]}`;
  }

  function _formatDuration(sec) {
    const s = Math.max(0, Math.round(Number(sec || 0)));
    if (!s) return '00:00';
    const hrs = Math.floor(s / 3600);
    const mins = Math.floor((s % 3600) / 60);
    const rem = s % 60;
    if (hrs > 0) {
      return `${String(hrs).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(rem).padStart(2, '0')}`;
    }
    return `${String(mins).padStart(2, '0')}:${String(rem).padStart(2, '0')}`;
  }

  function _hasAllowedExt(name) {
    const low = String(name || '').toLowerCase();
    return ALLOWED_EXTS.some(ext => low.endsWith(ext));
  }

  function _toast(msg, type = 'info') {
    if (typeof window.showToast === 'function') {
      window.showToast(msg, type);
    } else if (typeof window.showNoticeModal === 'function' && type === 'error') {
      window.showNoticeModal('Local Video', msg);
    }
  }

  function _renderLocalSelectedCard() {
    const st = window.__jakaLocalState;
    const dropInner = document.getElementById('jakaLocalDropPrompt');
    const selectedCard = document.getElementById('jakaLocalSelectedCard');
    const uploadProgress = document.getElementById('jakaLocalUploadStatus');
    if (!dropInner || !selectedCard) return;

    if (uploadProgress) {
      uploadProgress.classList.toggle('hidden', !st.uploading);
    }

    if (!st.info || (!st.filePath && !st.itemId)) {
      dropInner.classList.remove('hidden');
      selectedCard.classList.add('hidden');
      return;
    }

    dropInner.classList.add('hidden');
    selectedCard.classList.remove('hidden');

    const titleEl = document.getElementById('jakaLocalFileName');
    const metaEl = document.getElementById('jakaLocalFileMeta');
    const srtBadge = document.getElementById('jakaLocalSrtBadge');

    if (titleEl) titleEl.textContent = st.info.filename || st.info.title || 'Local Video';
    const parts = [];
    if (st.info.duration > 0) parts.push(_formatDuration(st.info.duration));
    if (st.info.width && st.info.height) parts.push(`${st.info.width}×${st.info.height}`);
    if (st.info.fps) parts.push(`${Math.round(st.info.fps)}fps`);
    if (st.info.file_size) parts.push(_formatBytes(st.info.file_size));
    if (metaEl) metaEl.textContent = parts.join('  •  ') || 'Ready to process locally';

    if (srtBadge) {
      srtBadge.classList.toggle('hidden', !st.info.has_adjacent_srt);
    }
    if (window.lucide && typeof window.lucide.createIcons === 'function') {
      window.lucide.createIcons();
    }
  }

  function _syncLocalControlDrawers() {
    const st = window.__jakaLocalState;
    const urlWrap = document.getElementById('jakaUrlCapsuleWrap');
    const localPanel = document.getElementById('jakaLocalVideoPanel');
    const subWrap = document.getElementById('subFeatureWrap');
    const qualityPill = document.getElementById('drawer-quality-pill');
    const aiDrawer = document.getElementById('drawer-ai-clip');
    const trimDrawer = document.getElementById('drawer-trimmer');
    const vidRatioDrawer = document.getElementById('drawer-video-ratio');
    const localActionWrap = document.getElementById('jakaLocalActionWrap');
    const heroBtnLocal = document.getElementById('heroModeTabLocal');
    const heroBtnStudio = document.getElementById('heroModeTabStudio');
    const heroBtnClipper = document.getElementById('heroModeTabClipper');
    const topBtnLocal = document.getElementById('tabBtnLocal');

    if (urlWrap) urlWrap.classList.toggle('hidden', st.active);
    if (localPanel) localPanel.classList.toggle('hidden', !st.active);
    if (localActionWrap) localActionWrap.classList.toggle('hidden', !st.active);

    if (heroBtnLocal) {
      heroBtnLocal.classList.toggle('is-local-active', st.active);
      heroBtnLocal.setAttribute('aria-selected', st.active ? 'true' : 'false');
    }
    if (topBtnLocal) {
      topBtnLocal.classList.toggle('active', st.active);
      topBtnLocal.setAttribute('aria-selected', st.active ? 'true' : 'false');
    }

    if (!st.active) {
      return;
    }

    if (heroBtnStudio) {
      heroBtnStudio.classList.remove('is-active');
      heroBtnStudio.setAttribute('aria-selected', 'false');
    }
    if (heroBtnClipper) {
      heroBtnClipper.classList.remove('is-active');
      heroBtnClipper.setAttribute('aria-selected', 'false');
    }

    if (subWrap) subWrap.classList.add('hidden');
    if (qualityPill) qualityPill.classList.add('hidden');

    const act = st.action || 'type_local_video';
    if (aiDrawer) aiDrawer.classList.toggle('hidden', act !== 'type_local_ai_clip');
    if (trimDrawer) trimDrawer.classList.toggle('hidden', act !== 'type_local_clip');
    if (vidRatioDrawer) vidRatioDrawer.classList.toggle('hidden', act !== 'type_local_video');

    // Update active pill inside local action selector
    document.querySelectorAll('[data-local-action]').forEach(btn => {
      const isMatch = btn.dataset.localAction === act;
      btn.classList.toggle('is-active', isMatch);
      btn.setAttribute('aria-pressed', isMatch ? 'true' : 'false');
    });

    const btnTxt = document.getElementById('mainBtnText');
    if (btnTxt) {
      if (act === 'type_local_ai_clip') btnTxt.textContent = 'Generate Clips';
      else if (act === 'type_local_clip') btnTxt.textContent = 'Trim Video';
      else if (act === 'type_local_mp3') btnTxt.textContent = 'Extract MP3';
      else btnTxt.textContent = 'Import Video';
    }

    _renderLocalSelectedCard();
  }

  window.setJakaLocalAction = function (action) {
    window.__jakaLocalState.action = action || 'type_local_video';
    _syncLocalControlDrawers();
  };

  window.setJakaLocalMode = function (enabled, presetAction) {
    const want = Boolean(enabled);
    if (want) {
      // Ensure we are on the main hero studio section
      if (typeof window.switchMainTab === 'function' && window.currentMainTab !== 'studio' && window.currentMainTab !== 'clipper') {
        window.switchMainTab('studio');
      }
      window.__jakaLocalState.active = true;
      if (presetAction) {
        window.__jakaLocalState.action = presetAction;
      }
      _syncLocalControlDrawers();
    } else {
      window.__jakaLocalState.active = false;
      _syncLocalControlDrawers();
      // Restore standard subFeatureWrap visibility
      const subWrap = document.getElementById('subFeatureWrap');
      if (subWrap && window.currentMainTab !== 'clipper') {
        subWrap.classList.remove('hidden');
      }
    }
  };

  window.clearJakaLocalSelection = function () {
    window.__jakaLocalState.filePath = '';
    window.__jakaLocalState.itemId = '';
    window.__jakaLocalState.info = null;
    const inp = document.getElementById('jakaLocalFileInput');
    if (inp) inp.value = '';
    _renderLocalSelectedCard();
  };

  window.browseJakaLocalVideo = async function (importDirectly = false) {
    const st = window.__jakaLocalState;
    try {
      st.uploading = true;
      _renderLocalSelectedCard();
      const res = await fetch('/api/local/browse-video', { method: 'POST' });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Could not open file browser');
      }
      if (data.status === 'cancelled' || !data.path) {
        return;
      }

      if (importDirectly) {
        _toast('Importing local video to Workspace...', 'info');
        const impRes = await fetch('/api/local/import-path', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ file_path: data.path }),
        });
        const impData = await impRes.json();
        if (!impRes.ok) {
          throw new Error(impData.detail || 'Failed to import local video');
        }
        _toast(`Added "${impData.workspace_name}" to Workspace`, 'success');
        if (typeof window.loadVaultProjects === 'function') {
          await window.loadVaultProjects();
        }
        return;
      }

      st.filePath = data.path;
      st.itemId = '';
      st.info = data.info || { filename: data.path.split(/[\\/]/).pop(), title: 'Local Video' };
      st.active = true;
      _syncLocalControlDrawers();
      _toast(`Loaded local video: ${st.info.filename}`, 'success');
    } catch (err) {
      _toast(err.message || 'Failed to browse local video', 'error');
    } finally {
      st.uploading = false;
      _renderLocalSelectedCard();
    }
  };

  window.uploadJakaLocalFile = async function (file, importDirectly = false) {
    if (!file) return;
    if (!_hasAllowedExt(file.name)) {
      _toast(`Unsupported video format. Use: ${ALLOWED_EXTS.join(', ')}`, 'error');
      return;
    }

    const st = window.__jakaLocalState;
    const vaultStatusEl = document.getElementById('jakaVaultDropStatus');
    try {
      st.uploading = true;
      _renderLocalSelectedCard();
      if (importDirectly && vaultStatusEl) {
        vaultStatusEl.textContent = `Uploading "${file.name}" (${_formatBytes(file.size)})...`;
      }

      const qs = new URLSearchParams({
        filename: file.name,
        import_to_workspace: importDirectly ? 'true' : 'false',
      });
      const res = await fetch(`/api/local/upload?${qs.toString()}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/octet-stream' },
        body: file,
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Failed to upload local video');
      }

      if (importDirectly) {
        _toast(`Imported "${data.workspace_name || file.name}" to Workspace`, 'success');
        if (typeof window.loadVaultProjects === 'function') {
          await window.loadVaultProjects();
        }
        return;
      }

      st.filePath = data.file_path || '';
      st.itemId = '';
      st.info = data.info || { filename: file.name, title: file.name.replace(/\.[^.]+$/, ''), file_size: file.size };
      st.active = true;
      _syncLocalControlDrawers();
      _toast(`Video ready: ${st.info.filename}`, 'success');
    } catch (err) {
      _toast(err.message || 'Local video upload failed', 'error');
    } finally {
      st.uploading = false;
      _renderLocalSelectedCard();
      if (vaultStatusEl) {
        vaultStatusEl.textContent = 'Drop MP4, MOV, MKV, or WebM here to add directly to Workspace';
      }
    }
  };

  window.uploadJakaLocalSubtitle = async function (file) {
    if (!file) return;
    const st = window.__jakaLocalState;
    if (!st.filePath) {
      _toast('Select or upload a local video before attaching an .srt subtitle.', 'error');
      return;
    }
    try {
      const qs = new URLSearchParams({ video_path: st.filePath });
      const res = await fetch(`/api/local/upload-subtitle?${qs.toString()}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/octet-stream' },
        body: file,
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Failed to attach subtitle');
      }
      if (st.info) st.info.has_adjacent_srt = true;
      _renderLocalSelectedCard();
      _toast(`Attached subtitle: ${file.name}`, 'success');
    } catch (err) {
      _toast(err.message || 'Subtitle upload failed', 'error');
    }
  };

  window.sendVaultItemToLocalAiClipper = function (fileItem, proj) {
    if (!fileItem) return;
    const st = window.__jakaLocalState;
    st.filePath = fileItem.file_path || '';
    st.itemId = fileItem.id || '';
    st.info = {
      filename: fileItem.filename || fileItem.title || 'video.mp4',
      title: (proj && proj.workspace_name) || fileItem.title || 'Local Video',
      duration: fileItem.duration || 0,
      width: fileItem.width || 0,
      height: fileItem.height || 0,
      file_size: fileItem.file_size || 0,
      has_adjacent_srt: false,
    };
    window.setJakaLocalMode(true, 'type_local_ai_clip');
    window.scrollTo({ top: 0, behavior: 'smooth' });
    _toast(`Loaded "${st.info.filename}" into AI Clipper`, 'success');
  };

  window.__jakaCreativeState = {
    subtitleStyle: 'none',
    niche: 'auto',
    hookStyle: 'auto',
    hookText: '',
  };

  const CREATIVE_MENU_IDS = ['subtitleStyleMenu', 'nicheMenu', 'hookMenu'];

  function _closeCreativeMenus(exceptId) {
    CREATIVE_MENU_IDS.forEach(id => {
      if (id === exceptId) return;
      const el = document.getElementById(id);
      if (el) el.setAttribute('data-open', 'false');
    });
  }

  window.toggleJakaCreativeMenu = function (menuId, event) {
    if (event) event.stopPropagation();
    const menu = document.getElementById(menuId);
    if (!menu) return;
    const isOpen = menu.getAttribute('data-open') === 'true';
    _closeCreativeMenus(isOpen ? null : menuId);
    menu.setAttribute('data-open', isOpen ? 'false' : 'true');
  };

  window.selectJakaSubtitleStyle = function (styleId, label) {
    window.__jakaCreativeState.subtitleStyle = styleId || 'none';
    const lbl = document.getElementById('currentSubtitleStyleLabel');
    if (lbl) lbl.textContent = label || 'Sub: Off';
    document.querySelectorAll('#subtitleStyleMenu [data-substyle]').forEach(el => {
      el.classList.toggle('active', el.dataset.substyle === styleId);
    });
    _closeCreativeMenus(null);
  };

  window.selectJakaNiche = function (nicheId, label) {
    window.__jakaCreativeState.niche = nicheId || 'auto';
    const lbl = document.getElementById('currentNicheLabel');
    if (lbl) lbl.textContent = nicheId === 'auto' ? 'Niche: Auto' : `Niche: ${label}`;
    document.querySelectorAll('#nicheMenu [data-niche]').forEach(el => {
      el.classList.toggle('active', el.dataset.niche === nicheId);
    });
    const customInp = document.getElementById('customNicheInput');
    if (customInp && nicheId !== 'custom') customInp.value = '';
    _closeCreativeMenus(null);
  };

  window.applyCustomJakaNiche = function () {
    const inp = document.getElementById('customNicheInput');
    const val = (inp ? inp.value : '').trim();
    if (!val) {
      window.selectJakaNiche('auto', 'Auto');
      return;
    }
    window.__jakaCreativeState.niche = val;
    const lbl = document.getElementById('currentNicheLabel');
    if (lbl) lbl.textContent = `Niche: ${val.length > 14 ? val.slice(0, 14) + '…' : val}`;
    document.querySelectorAll('#nicheMenu [data-niche]').forEach(el => el.classList.remove('active'));
    _closeCreativeMenus(null);
  };

  window.selectJakaHookStyle = function (hookId, label) {
    window.__jakaCreativeState.hookStyle = hookId || 'auto';
    const lbl = document.getElementById('currentHookLabel');
    const hasCustom = Boolean((window.__jakaCreativeState.hookText || '').trim());
    if (lbl) lbl.textContent = hasCustom ? `${label || 'Hook'} + Text` : (label || 'Hook: Auto');
    document.querySelectorAll('#hookMenu [data-hookstyle]').forEach(el => {
      el.classList.toggle('active', el.dataset.hookstyle === hookId);
    });
    _closeCreativeMenus(null);
  };

  window.updateJakaHookText = function (val) {
    const clean = String(val || '').trim();
    window.__jakaCreativeState.hookText = clean;
    const lbl = document.getElementById('currentHookLabel');
    if (lbl) {
      const base = (lbl.textContent || 'Hook: Auto').replace(/\s*\+\s*Text$/, '');
      lbl.textContent = clean ? `${base} + Text` : base;
    }
  };

  function _syncMobileBottomNav(activeKey) {
    document.querySelectorAll('#jakaMobileBottomNav .jaka-mob-nav-btn').forEach(btn => {
      btn.classList.toggle('is-active', btn.dataset.mobNav === activeKey);
    });
  }

  // Patch switchMainTab so clicking Studio or AI Clipper exits Local Video mode cleanly & updates mobile nav
  const _origSwitchMainTab = window.switchMainTab;
  if (typeof _origSwitchMainTab === 'function') {
    window.switchMainTab = function (tab, options = {}) {
      if ((tab === 'studio' || tab === 'clipper') && window.__jakaLocalState.active && !options.keepLocal) {
        window.__jakaLocalState.active = false;
        _syncLocalControlDrawers();
        const subWrap = document.getElementById('subFeatureWrap');
        if (subWrap && tab === 'studio') subWrap.classList.remove('hidden');
      }
      _syncMobileBottomNav(tab);
      return _origSwitchMainTab.call(this, tab, options);
    };
  }

  const _origSetJakaLocalMode = window.setJakaLocalMode;
  window.setJakaLocalMode = function (enabled, presetAction) {
    const res = _origSetJakaLocalMode(enabled, presetAction);
    if (enabled) _syncMobileBottomNav('local');
    return res;
  };

  // =========================================================================
  // JAKA Brand Kit Controller (Settings Pane + Startup Default Subtitle Sync)
  // =========================================================================
  window.__jakaBrandKit = null;

  const SUB_STYLE_LABELS = {
    none: 'Sub: Off',
    amber_karaoke: 'Sub: Amber',
    selene: 'Sub: Selene',
    crisp_clean: 'Sub: Crisp',
    pill_box: 'Sub: Pill Box',
    condensed_impact: 'Sub: Impact',
    word_focus: 'Sub: Focus',
  };

  function _readBrandKitForm() {
    const enabled = Boolean(document.getElementById('bkEnabledToggle')?.checked);
    const handle_text = (document.getElementById('bkHandleInput')?.value || '').trim();
    const position = document.getElementById('bkPositionSelect')?.value || 'top_right';
    const opacity = Number(document.getElementById('bkOpacitySlider')?.value || 82);
    const scale = Number(document.getElementById('bkScaleSlider')?.value || 100);
    const accent_color = document.getElementById('bkAccentColor')?.value || '#f59e0b';
    const default_subtitle_style = document.getElementById('bkDefaultSubSelect')?.value || 'none';
    const logo_url = (window.__jakaBrandKit && window.__jakaBrandKit.logo_url) || '';
    return { enabled, handle_text, position, opacity, scale, accent_color, default_subtitle_style, logo_url };
  }

  window.updateBrandKitLivePreview = function () {
    const cfg = _readBrandKitForm();
    const opLbl = document.getElementById('bkOpacityLabel');
    const scLbl = document.getElementById('bkScaleLabel');
    if (opLbl) opLbl.textContent = `${cfg.opacity}%`;
    if (scLbl) scLbl.textContent = `${cfg.scale}%`;

    const wm = document.getElementById('bkPreviewWatermark');
    if (wm) {
      if (!cfg.enabled || (!cfg.handle_text && !cfg.logo_url)) {
        wm.innerHTML = '';
        wm.classList.add('hidden');
      } else {
        wm.classList.remove('hidden');
        wm.setAttribute('data-pos', cfg.position);
        wm.style.opacity = String(Math.max(0.15, Math.min(1, cfg.opacity / 100)));
        wm.style.transform = `scale(${Math.max(0.55, Math.min(1.4, (cfg.scale / 100) * 0.72))})`;
        const logoHtml = cfg.logo_url ? `<img src="${cfg.logo_url}" alt="" class="jaka-brand-wm-logo" />` : '';
        const textHtml = cfg.handle_text ? `<span class="jaka-brand-wm-text">${cfg.handle_text.replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]))}</span>` : '';
        wm.innerHTML = `<div class="jaka-brand-wm-pill" style="border-color:${cfg.accent_color}">${logoHtml}${textHtml}</div>`;
      }
    }

    const subDemo = document.getElementById('bkPreviewSubDemo');
    if (subDemo) {
      subDemo.classList.toggle('hidden', cfg.default_subtitle_style === 'none');
      subDemo.setAttribute('data-sub-style', cfg.default_subtitle_style);
    }
  };

  function _populateBrandKitForm(bk) {
    window.__jakaBrandKit = bk || {};
    const setVal = (id, v) => { const el = document.getElementById(id); if (el) el.value = v; };
    const chk = document.getElementById('bkEnabledToggle');
    if (chk) chk.checked = Boolean(bk.enabled);
    setVal('bkHandleInput', bk.handle_text || '');
    setVal('bkPositionSelect', bk.position || 'top_right');
    setVal('bkOpacitySlider', String(bk.opacity ?? 82));
    setVal('bkScaleSlider', String(bk.scale ?? 100));
    setVal('bkAccentColor', bk.accent_color || '#f59e0b');
    setVal('bkDefaultSubSelect', bk.default_subtitle_style || 'none');

    const statusTxt = document.getElementById('bkLogoStatusText');
    const delBtn = document.getElementById('bkDeleteLogoBtn');
    const hasLogo = Boolean(bk.logo_url);
    if (statusTxt) statusTxt.textContent = hasLogo ? 'Logo active' : 'No logo uploaded';
    if (delBtn) delBtn.classList.toggle('hidden', !hasLogo);

    // Sync Home AI Clipper default subtitle pill if user hasn't picked one manually yet
    if (bk.default_subtitle_style && bk.default_subtitle_style !== 'none' && window.__jakaCreativeState && window.__jakaCreativeState.subtitleStyle === 'none') {
      window.selectJakaSubtitleStyle(bk.default_subtitle_style, SUB_STYLE_LABELS[bk.default_subtitle_style] || 'Sub: On');
    }

    window.updateBrandKitLivePreview();
    if (window.lucide) window.lucide.createIcons();
  }

  window.loadBrandKitSettingsUI = async function () {
    try {
      const res = await fetch('/api/brand-kit');
      if (!res.ok) return;
      const data = await res.json();
      _populateBrandKitForm(data.brand_kit || {});
    } catch (_) {}
  };

  window.saveBrandKitSettings = async function () {
    const cfg = _readBrandKitForm();
    try {
      const res = await fetch('/api/brand-kit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(cfg),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Could not save Brand Kit');
      _populateBrandKitForm(data.brand_kit || cfg);
      if (cfg.default_subtitle_style) {
        window.selectJakaSubtitleStyle(cfg.default_subtitle_style, SUB_STYLE_LABELS[cfg.default_subtitle_style] || 'Sub: Off');
      }
      _toast('Brand Kit saved', 'success');
    } catch (err) {
      _toast(err.message || 'Failed to save Brand Kit', 'error');
    }
  };

  window.uploadBrandKitLogo = async function (inputEl) {
    const file = inputEl && inputEl.files && inputEl.files[0];
    if (!file) return;
    try {
      const qs = new URLSearchParams({ filename: file.name });
      const res = await fetch(`/api/brand-kit/logo?${qs.toString()}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/octet-stream' },
        body: file,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Logo upload failed');
      _populateBrandKitForm(data.brand_kit || {});
      _toast('Brand logo uploaded', 'success');
    } catch (err) {
      _toast(err.message || 'Logo upload failed', 'error');
    } finally {
      if (inputEl) inputEl.value = '';
    }
  };

  window.deleteBrandKitLogo = async function () {
    try {
      const res = await fetch('/api/brand-kit/logo', { method: 'DELETE' });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Could not remove logo');
      _populateBrandKitForm(data.brand_kit || {});
      _toast('Brand logo removed', 'info');
    } catch (err) {
      _toast(err.message || 'Failed to remove logo', 'error');
    }
  };

  // =========================================================================
  // JAKA Batch Queue Controller (Multi-URL & Multi-Local-Video Sequential Queue)
  // =========================================================================
  const batchState = {
    active: false,
    mode: 'download',
    stagedFiles: [], // [{ filePath, title }]
    activeBatchId: null,
    pollTimer: null,
  };

  function _renderBatchStagedList() {
    const wrap = document.getElementById('jakaBatchStagedList');
    if (!wrap) return;
    if (!batchState.stagedFiles.length) {
      wrap.classList.add('hidden');
      wrap.innerHTML = '';
      return;
    }
    wrap.classList.remove('hidden');
    wrap.innerHTML = batchState.stagedFiles.map((f, idx) => `
      <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-teal-500/15 border border-teal-400/35 text-[11px] text-teal-200">
        <span class="truncate max-w-[160px]">${f.title.replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]))}</span>
        <button type="button" onclick="removeJakaBatchStagedFile(${idx})" class="text-teal-300 hover:text-red-300 cursor-pointer font-bold">×</button>
      </span>
    `).join('');
  }

  window.removeJakaBatchStagedFile = function (idx) {
    batchState.stagedFiles.splice(idx, 1);
    _renderBatchStagedList();
    window.updateJakaBatchCount();
  };

  window.updateJakaBatchCount = function () {
    const ta = document.getElementById('jakaBatchUrlsInput');
    const lines = (ta ? ta.value : '').split(/\r?\n/).map(s => s.trim()).filter(Boolean);
    const total = lines.length + batchState.stagedFiles.length;
    const badge = document.getElementById('jakaBatchCountBadge');
    if (badge) badge.textContent = `${total} ${total === 1 ? 'item' : 'items'}`;
  };

  window.setJakaBatchActionMode = function (mode) {
    batchState.mode = mode || 'download';
    document.querySelectorAll('[data-batch-mode]').forEach(btn => {
      btn.classList.toggle('is-active', btn.dataset.batchMode === batchState.mode);
    });
  };

  window.setJakaBatchMode = function (enabled) {
    const want = Boolean(enabled);
    if (want) {
      if (typeof window.switchMainTab === 'function' && window.currentMainTab !== 'studio' && window.currentMainTab !== 'clipper') {
        window.switchMainTab('studio');
      }
      window.__jakaLocalState.active = false;
      batchState.active = true;
    } else {
      batchState.active = false;
    }

    const urlWrap = document.getElementById('jakaUrlCapsuleWrap');
    const localPanel = document.getElementById('jakaLocalVideoPanel');
    const batchPanel = document.getElementById('jakaBatchPanel');
    const mainBar = document.getElementById('mainInputCapsuleContainer');
    const btnBatch = document.getElementById('heroModeTabBatch');
    const btnStudio = document.getElementById('heroModeTabStudio');
    const btnClipper = document.getElementById('heroModeTabClipper');
    const btnLocal = document.getElementById('heroModeTabLocal');

    if (batchPanel) batchPanel.classList.toggle('hidden', !batchState.active);
    if (btnBatch) {
      btnBatch.classList.toggle('is-active', batchState.active);
      btnBatch.setAttribute('aria-selected', batchState.active ? 'true' : 'false');
    }

    if (batchState.active) {
      if (urlWrap) urlWrap.classList.add('hidden');
      if (localPanel) localPanel.classList.add('hidden');
      if (mainBar) mainBar.classList.add('hidden');
      if (btnStudio) btnStudio.classList.remove('is-active');
      if (btnClipper) btnClipper.classList.remove('is-active');
      if (btnLocal) btnLocal.classList.remove('is-local-active');
      window.updateJakaBatchCount();
    } else {
      if (mainBar) mainBar.classList.remove('hidden');
      if (urlWrap && !window.__jakaLocalState.active) urlWrap.classList.remove('hidden');
    }
    if (window.lucide) window.lucide.createIcons();
  };

  // Ensure exiting Batch mode when switching to Studio / AI Clipper / Local Video
  const _origSwitchForBatch = window.switchMainTab;
  if (typeof _origSwitchForBatch === 'function') {
    window.switchMainTab = function (tab, options = {}) {
      if (batchState.active && (tab === 'studio' || tab === 'clipper')) {
        window.setJakaBatchMode(false);
      }
      return _origSwitchForBatch.call(this, tab, options);
    };
  }
  const _origLocalForBatch = window.setJakaLocalMode;
  window.setJakaLocalMode = function (enabled, presetAction) {
    if (enabled && batchState.active) window.setJakaBatchMode(false);
    return _origLocalForBatch(enabled, presetAction);
  };

  window.handleJakaBatchFilesSelected = async function (inputEl) {
    const files = Array.from((inputEl && inputEl.files) || []);
    if (!files.length) return;
    _toast(`Staging ${files.length} local video(s)...`, 'info');
    for (const file of files) {
      if (!_hasAllowedExt(file.name)) continue;
      try {
        const qs = new URLSearchParams({ filename: file.name, import_to_workspace: 'false' });
        const res = await fetch(`/api/local/upload?${qs.toString()}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/octet-stream' },
          body: file,
        });
        const data = await res.json();
        if (res.ok && data.file_path) {
          batchState.stagedFiles.push({ filePath: data.file_path, title: file.name });
        }
      } catch (_) {}
    }
    if (inputEl) inputEl.value = '';
    _renderBatchStagedList();
    window.updateJakaBatchCount();
    _toast(`Ready in Batch Queue (${batchState.stagedFiles.length} local video)`, 'success');
  };

  function _renderBatchSnapshot(snap) {
    if (!snap) return;
    const card = document.getElementById('jakaBatchProgressCard');
    const title = document.getElementById('jakaBatchProgressTitle');
    const sub = document.getElementById('jakaBatchProgressSub');
    const bar = document.getElementById('jakaBatchOverallBar');
    const list = document.getElementById('jakaBatchItemsList');
    const cancelBtn = document.getElementById('btnCancelBatchQueue');
    if (card) card.classList.remove('hidden');

    const isDone = ['completed', 'partial', 'failed', 'cancelled'].includes(snap.status);
    if (title) {
      title.textContent = snap.status === 'completed'
        ? 'Batch Queue Completed!'
        : (snap.status === 'partial' ? 'Batch Finished (Partial)' : (snap.status === 'cancelled' ? 'Batch Queue Cancelled' : `Processing Batch Queue (${snap.overall_progress || 0}%)`));
    }
    if (sub) sub.textContent = `${snap.completed_count || 0} / ${snap.total_count || 0} completed${snap.failed_count ? ` • ${snap.failed_count} failed` : ''}`;
    if (bar) bar.style.width = `${Math.max(0, Math.min(100, Number(snap.overall_progress || 0)))}%`;
    if (cancelBtn) cancelBtn.classList.toggle('hidden', isDone);

    if (list) {
      list.innerHTML = (snap.items || []).map((it) => {
        const st = it.status || 'queued';
        const pillCls = st === 'completed'
          ? 'text-teal-300 bg-teal-500/15 border-teal-400/35'
          : (st === 'failed' ? 'text-red-300 bg-red-500/15 border-red-400/35' : (st === 'processing' ? 'text-amber-300 bg-amber-500/15 border-amber-400/35' : 'text-slate-400 bg-slate-800 border-white/10'));
        const openLink = it.project_id
          ? `<button type="button" onclick="openProjectPage('${it.project_id}')" class="text-[10.5px] font-semibold text-amber-400 hover:text-amber-300 cursor-pointer shrink-0">Open →</button>`
          : '';
        const errNote = it.error ? `<div class="text-[10px] text-red-400 truncate mt-0.5">${it.error.replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]))}</div>` : '';
        return `
          <div class="p-2 rounded-xl bg-slate-900/80 border border-white/[0.07]">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[11.5px] text-white truncate flex-1">${String(it.label || '').replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]))}</span>
              <span class="px-1.5 py-0.5 rounded border text-[9.5px] font-mono uppercase ${pillCls} shrink-0">${st}${st === 'processing' ? ` ${Math.round(it.progress || 0)}%` : ''}</span>
              ${openLink}
            </div>
            ${errNote}
          </div>
        `;
      }).join('');
    }
  }

  function _pollBatchStatus(batchId) {
    if (batchState.pollTimer) clearInterval(batchState.pollTimer);
    batchState.pollTimer = setInterval(async () => {
      try {
        const res = await fetch(`/api/batch/status/${encodeURIComponent(batchId)}`);
        if (!res.ok) return;
        const snap = await res.json();
        _renderBatchSnapshot(snap);
        if (['completed', 'partial', 'failed', 'cancelled'].includes(snap.status)) {
          clearInterval(batchState.pollTimer);
          batchState.pollTimer = null;
          if (typeof window.loadVaultProjects === 'function') window.loadVaultProjects();
        }
      } catch (_) {}
    }, 1400);
  }

  window.startJakaBatchQueue = async function () {
    const ta = document.getElementById('jakaBatchUrlsInput');
    const urlLines = (ta ? ta.value : '').split(/\r?\n/).map(s => s.trim()).filter(Boolean);
    const items = [
      ...urlLines.map(u => ({ url: u })),
      ...batchState.stagedFiles.map(f => ({ local_file_path: f.filePath, title: f.title })),
    ];
    if (!items.length) {
      _toast('Paste at least 1 URL or add local videos first.', 'error');
      return;
    }
    const creative = window.__jakaCreativeState || {};
    const payload = {
      items: items.slice(0, 25),
      mode: batchState.mode,
      quality: typeof window.selectedQuality !== 'undefined' ? window.selectedQuality : '1080',
      aspect_ratio: batchState.mode === 'ai_clip' ? (typeof window.selectedRatio !== 'undefined' ? window.selectedRatio : '9:16') : 'original',
      num_clips: typeof window.selectedClipCount !== 'undefined' ? window.selectedClipCount : 5,
      niche: creative.niche && creative.niche !== 'auto' ? creative.niche : undefined,
      hook_style: creative.hookStyle && creative.hookStyle !== 'auto' ? creative.hookStyle : undefined,
      hook_text: creative.hookText || undefined,
      subtitle_style: creative.subtitleStyle && creative.subtitleStyle !== 'none' ? creative.subtitleStyle : undefined,
    };
    try {
      const res = await fetch('/api/batch/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Failed to start Batch Queue');
      batchState.activeBatchId = data.batch_id;
      batchState.stagedFiles = [];
      if (ta) ta.value = '';
      _renderBatchStagedList();
      window.updateJakaBatchCount();
      _renderBatchSnapshot(data.batch);
      _pollBatchStatus(data.batch_id);
      _toast(`Batch Queue started (${items.length} items)`, 'success');
    } catch (err) {
      _toast(err.message || 'Could not start Batch Queue', 'error');
    }
  };

  window.cancelJakaBatchQueue = async function () {
    if (!batchState.activeBatchId) return;
    try {
      const res = await fetch(`/api/batch/cancel/${encodeURIComponent(batchState.activeBatchId)}`, { method: 'POST' });
      const data = await res.json();
      if (res.ok && data.batch) _renderBatchSnapshot(data.batch);
      _toast('Batch Queue cancelled', 'info');
    } catch (_) {}
  };

  // =========================================================================
  // JAKA Mobile Companion & QR Code Controller
  // =========================================================================
  window.openMobileQrSettings = function () {
    if (typeof window.switchMainTab === 'function') window.switchMainTab('settings');
    setTimeout(() => {
      if (typeof window.selectSettingsCategory === 'function') window.selectSettingsCategory('mobile');
    }, 60);
  };

  window.loadMobileQrSettingsUI = async function () {
    try {
      const res = await fetch('/api/system/mobile-access');
      if (!res.ok) return;
      const info = await res.json();
      const box = document.getElementById('jakaMobileQrBox');
      const urlInp = document.getElementById('jakaMobileLanUrlInput');
      const badge = document.getElementById('jakaLanStatusBadge');
      const toggle = document.getElementById('jakaLanModeToggle');
      const hint = document.getElementById('jakaLanModeHint');
      if (box && info.qr_svg) box.innerHTML = info.qr_svg;
      if (urlInp) urlInp.value = info.lan_url || info.localhost_url || 'http://localhost:8000';
      if (toggle) toggle.checked = Boolean(info.lan_configured);
      if (badge) {
        if (info.lan_active) {
          badge.textContent = `LAN Active (${info.lan_ip}:${info.port})`;
          badge.className = 'px-2 py-0.5 rounded-full text-[10.5px] font-semibold bg-teal-500/15 border border-teal-400/35 text-teal-300';
        } else {
          badge.textContent = 'Localhost Only (Enable LAN Mode below)';
          badge.className = 'px-2 py-0.5 rounded-full text-[10.5px] font-semibold bg-amber-500/15 border border-amber-400/35 text-amber-300';
        }
      }
      if (hint) {
        hint.textContent = info.lan_active
          ? 'Ready! Scan the QR code from your phone on the same Wi-Fi to browse, clip, or download videos directly to your phone.'
          : 'Turn on LAN Mode and restart JAKA (start.bat) so phones on the same Wi-Fi can scan & connect.';
      }
    } catch (_) {}
  };

  window.toggleJakaLanMode = async function (enabled) {
    try {
      const res = await fetch('/api/system/lan-mode', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ enabled: Boolean(enabled) }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Could not update LAN mode');
      await window.loadMobileQrSettingsUI();
      _toast(data.message || 'LAN Mode updated', 'success');
    } catch (err) {
      _toast(err.message || 'Failed to toggle LAN mode', 'error');
    }
  };

  window.copyJakaLanUrl = function () {
    const inp = document.getElementById('jakaMobileLanUrlInput');
    if (!inp) return;
    navigator.clipboard?.writeText(inp.value).then(() => _toast('Copied phone URL', 'success'));
  };

  // =========================================================================
  // JAKA Social Caption, Title & Hashtag Pack Modal Controller
  // =========================================================================
  const spState = { ctx: {}, pack: null, platform: 'tiktok' };

  function _renderSocialPackPlatform() {
    const plat = spState.platform || 'tiktok';
    document.querySelectorAll('#socialPackModal [data-sp-plat]').forEach(btn => {
      btn.classList.toggle('is-active', btn.dataset.spPlat === plat);
    });
    const data = spState.pack && spState.pack.platforms && spState.pack.platforms[plat];
    if (!data) return;
    const tEl = document.getElementById('spFieldTitle');
    const cEl = document.getElementById('spFieldCaption');
    const hEl = document.getElementById('spFieldHashtags');
    if (tEl) tEl.value = data.title || '';
    if (cEl) cEl.value = data.caption || '';
    if (hEl) hEl.value = (data.hashtags || []).join(' ');
  }

  window.selectSocialPackPlatform = function (plat) {
    spState.platform = plat || 'tiktok';
    _renderSocialPackPlatform();
  };

  window.closeSocialPackModal = function () {
    document.getElementById('socialPackModal')?.classList.add('hidden');
  };

  window.regenerateSocialPack = async function () {
    const btn = document.getElementById('btnRegenSocialPack');
    const badge = document.getElementById('socialPackModeBadge');
    const niche = document.getElementById('spNicheSelect')?.value || 'auto';
    const language = document.getElementById('spLangSelect')?.value || 'id';
    try {
      if (btn) btn.disabled = true;
      if (badge) badge.textContent = 'Generating...';
      const res = await fetch('/api/social-pack/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          project_id: spState.ctx.project_id || undefined,
          clip_id: spState.ctx.clip_id || undefined,
          title: spState.ctx.title || '',
          niche,
          hook_style: (window.__jakaCreativeState && window.__jakaCreativeState.hookStyle) || 'auto',
          hook_text: (window.__jakaCreativeState && window.__jakaCreativeState.hookText) || '',
          language,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Could not generate caption pack');
      spState.pack = data.pack;
      if (badge) badge.textContent = (data.pack.mode || 'offline').startsWith('ai_') ? 'AI Generated' : 'Instant Pack';
      _renderSocialPackPlatform();
    } catch (err) {
      _toast(err.message || 'Caption pack failed', 'error');
    } finally {
      if (btn) btn.disabled = false;
    }
  };

  window.openSocialPackModal = function (ctx = {}) {
    spState.ctx = ctx || {};
    const modal = document.getElementById('socialPackModal');
    if (modal) modal.classList.remove('hidden');
    if (window.lucide) window.lucide.createIcons();
    window.regenerateSocialPack();
  };

  window.copySocialPackField = function (field) {
    const map = { title: 'spFieldTitle', caption: 'spFieldCaption', hashtags: 'spFieldHashtags' };
    const el = document.getElementById(map[field]);
    if (!el) return;
    navigator.clipboard?.writeText(el.value).then(() => _toast(`Copied ${field}`, 'success'));
  };

  window.copySocialPackAll = function () {
    const t = document.getElementById('spFieldTitle')?.value || '';
    const c = document.getElementById('spFieldCaption')?.value || '';
    const h = document.getElementById('spFieldHashtags')?.value || '';
    const txt = spState.platform === 'shorts' ? `${t}\n\n${c}\n\n${h}`.trim() : `${c}\n\n${h}`.trim();
    navigator.clipboard?.writeText(txt).then(() => _toast('Copied full ready-to-post pack!', 'success'));
  };

  // =========================================================================
  // JAKA PWA Registration & Native Install Prompt (Windows / Android / iOS)
  // =========================================================================
  let _deferredPwaPrompt = null;

  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('/sw.js', { scope: '/' }).catch(() => {});
    });
  }

  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    _deferredPwaPrompt = e;
    const hint = document.getElementById('jakaPwaStatusHint');
    if (hint) hint.textContent = 'Ready to install natively!';
  });

  window.addEventListener('appinstalled', () => {
    _deferredPwaPrompt = null;
    const hint = document.getElementById('jakaPwaStatusHint');
    if (hint) hint.textContent = 'JAKA is installed as an App.';
    _toast('JAKA installed as an app!', 'success');
  });

  window.triggerJakaPwaInstall = async function () {
    if (_deferredPwaPrompt) {
      _deferredPwaPrompt.prompt();
      try {
        const res = await _deferredPwaPrompt.userChoice;
        if (res && res.outcome === 'accepted') {
          _toast('Installing JAKA App...', 'success');
        }
      } catch (_) {}
      _deferredPwaPrompt = null;
      return;
    }
    const isIos = /iphone|ipad|ipod/i.test(navigator.userAgent || '');
    if (isIos) {
      _toast('Di iPhone/iPad: tekan tombol Share (↑) di Safari → "Add to Home Screen".', 'info');
    } else {
      _toast('Klik ikon Install di address bar Chrome/Edge, atau jalankan JAKA-Desktop.vbs untuk aplikasi Windows.', 'info');
    }
  };

  document.addEventListener('click', () => _closeCreativeMenus(null));
  document.addEventListener('DOMContentLoaded', () => {
    window.loadBrandKitSettingsUI();
  });

  function _bindDropzone(el, onFile) {
    if (!el) return;
    ['dragenter', 'dragover'].forEach(ev => {
      el.addEventListener(ev, e => {
        e.preventDefault();
        e.stopPropagation();
        el.classList.add('is-dragover');
      });
    });
    ['dragleave', 'drop'].forEach(ev => {
      el.addEventListener(ev, e => {
        e.preventDefault();
        e.stopPropagation();
        el.classList.remove('is-dragover');
      });
    });
    el.addEventListener('drop', e => {
      const files = e.dataTransfer && e.dataTransfer.files;
      if (files && files.length > 0) {
        onFile(files[0]);
      }
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    const heroDrop = document.getElementById('jakaLocalDropzone');
    const heroInput = document.getElementById('jakaLocalFileInput');
    const srtInput = document.getElementById('jakaLocalSrtInput');
    const vaultDrop = document.getElementById('jakaVaultDropBar');
    const vaultInput = document.getElementById('jakaVaultLocalInput');

    _bindDropzone(heroDrop, file => window.uploadJakaLocalFile(file, false));
    _bindDropzone(vaultDrop, file => window.uploadJakaLocalFile(file, true));

    if (heroInput) {
      heroInput.addEventListener('change', () => {
        if (heroInput.files && heroInput.files[0]) {
          window.uploadJakaLocalFile(heroInput.files[0], false);
        }
      });
    }
    if (srtInput) {
      srtInput.addEventListener('change', () => {
        if (srtInput.files && srtInput.files[0]) {
          window.uploadJakaLocalSubtitle(srtInput.files[0]);
        }
      });
    }
    if (vaultInput) {
      vaultInput.addEventListener('change', () => {
        if (vaultInput.files && vaultInput.files[0]) {
          window.uploadJakaLocalFile(vaultInput.files[0], true);
          vaultInput.value = '';
        }
      });
    }
  });
})();
