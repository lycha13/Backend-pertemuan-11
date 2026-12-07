
import {
  fetchResource as fetchPpkl,
  createResource as createPpkl,
  updateResource as updatePpkl,
  deleteResource as deletePpkl,
  sendActivityLog as logPpkl
} from './api_service_ppkl.js';

import {
  fetchResource as fetchAnalisis,
  createResource as createAnalisis,
  updateResource as updateAnalisis,
  deleteResource as deleteAnalisis
} from './api_service_analisisdata.js';

import {
  fetchResource as fetchAdm,
  createResource as createAdm,
  updateResource as updateAdm,
  deleteResource as deleteAdm
} from './api_service_administrasi.js';

import {
  renderLoadingState,
  renderEmptyState,
  renderErrorState
} from './state_ui.js';

// ==========================================
// HELPER NORMALISASI DATA
// ==========================================
const normalizeEnvelope = (envelope, listKey, state) => {
  const rawList = Array.isArray(envelope.data)
    ? envelope.data
    : (envelope.data?.[listKey] || []);

  if (envelope.pagination) {
    return { items: rawList, meta: envelope.pagination };
  }

  const filtered = state.search
    ? rawList.filter((row) =>
        JSON.stringify(row).toLowerCase().includes(state.search.toLowerCase())
      )
    : rawList;

  const totalItems = filtered.length;
  const totalPages = Math.max(1, Math.ceil(totalItems / state.perPage));

  if (state.page > totalPages) {
    state.page = totalPages;
  }

  const start = (state.page - 1) * state.perPage;
  const sliced = filtered.slice(start, start + state.perPage);

  return {
    items: sliced,
    meta: {
      current_page: state.page,
      per_page: state.perPage,
      total_items: totalItems,
      total_pages: totalPages
    }
  };
};

// ==========================================
// HELPER PAGINATION
// ==========================================
const renderPaginationControls = (meta, infoEl, prevBtn, nextBtn) => {
  infoEl.textContent =
    `Halaman ${meta.current_page} dari ${meta.total_pages} (Total: ${meta.total_items} item)`;

  prevBtn.disabled = meta.current_page <= 1;
  nextBtn.disabled = meta.current_page >= meta.total_pages;
};

const setPaginationLoading = (prevBtn, nextBtn, loading) => {
  prevBtn.disabled = loading;
  nextBtn.disabled = loading;
};

const setFormLoading = (button, loading, originalText) => {
  if (!button) return;

  button.disabled = loading;
  button.textContent = loading ? 'Menyimpan...' : originalText;
};

// ==========================================
// 1. HALAMAN USER BIASA (READ-ONLY)
// ==========================================
const userState = {
  page: 1,
  perPage: 5,
  search: '',
  endpoint: 'lahans'
};

const getUserFetcher = (endpoint) => {
  if (endpoint === 'lahans') return fetchPpkl;
  if (endpoint === 'tanamans') return fetchAnalisis;
  return fetchAdm;
};

const loadUserCatalog = async () => {
  const thead = document.getElementById('user-thead');
  const tbody = document.getElementById('user-tbody');
  const prevBtn = document.getElementById('user-btn-prev');
  const nextBtn = document.getElementById('user-btn-next');
  const fetcher = getUserFetcher(userState.endpoint);

  renderLoadingState(tbody, 4);
  setPaginationLoading(prevBtn, nextBtn, true);

  try {
    const envelope = await fetcher(userState.endpoint, userState);

    const { items, meta } = normalizeEnvelope(
      envelope,
      userState.endpoint,
      userState
    );

    if (userState.endpoint === 'lahans') {
      thead.innerHTML = `
        <tr>
          <th>ID</th>
          <th>Nama Lahan</th>
          <th>Lokasi</th>
          <th>Luas / Keterangan</th>
        </tr>
      `;

      if (items.length === 0) {
        renderEmptyState(tbody, userState.search, () => {
          document.getElementById('user-search').value = '';
          userState.search = '';
          userState.page = 1;
          loadUserCatalog();
        }, 4);
      } else {
        tbody.innerHTML = items.map((i) => `
          <tr>
            <td>#${i.id}</td>
            <td>${i.name ?? i.nama_lahan ?? '-'}</td>
            <td>${i.location ?? i.lokasi ?? '-'}</td>
            <td>${i.desc ?? i.luas_lahan ?? i.luas ?? '-'}</td>
          </tr>
        `).join('');
      }

    } else if (userState.endpoint === 'tanamans') {
      thead.innerHTML = `
        <tr>
          <th>ID</th>
          <th>ID Lahan</th>
          <th>Nama Tanaman</th>
          <th>Status Pertumbuhan</th>
        </tr>
      `;

      if (items.length === 0) {
        renderEmptyState(tbody, userState.search, () => {
          document.getElementById('user-search').value = '';
          userState.search = '';
          userState.page = 1;
          loadUserCatalog();
        }, 4);
      } else {
        tbody.innerHTML = items.map((i) => `
          <tr>
            <td>#${i.id}</td>
            <td><span class="badge">Lahan #${i.lahan_id ?? '-'}</span></td>
            <td>${i.nama_tanaman || '-'}</td>
            <td>${i.status_pertumbuhan || '-'}</td>
          </tr>
        `).join('');
      }

    } else {
      thead.innerHTML = `
        <tr>
          <th>ID</th>
          <th>Nama Pengelola</th>
          <th>Kontak</th>
          <th>Keterangan</th>
        </tr>
      `;

      if (items.length === 0) {
        renderEmptyState(tbody, userState.search, () => {
          document.getElementById('user-search').value = '';
          userState.search = '';
          userState.page = 1;
          loadUserCatalog();
        }, 4);
      } else {
        tbody.innerHTML = items.map((i) => `
          <tr>
            <td>#${i.id}</td>
            <td>${i.nama_pengelola || i.nama || '-'}</td>
            <td>${i.kontak || '-'}</td>
            <td>${i.jabatan || i.keterangan || '-'}</td>
          </tr>
        `).join('');
      }
    }

    renderPaginationControls(
      meta,
      document.getElementById('user-page-info'),
      prevBtn,
      nextBtn
    );

  } catch (err) {
    renderErrorState(tbody, err.message, loadUserCatalog, 4);
    setPaginationLoading(prevBtn, nextBtn, false);
  }
};

document.getElementById('user-btn-search').addEventListener('click', () => {
  userState.endpoint = document.getElementById('user-modul').value;
  userState.search = document.getElementById('user-search').value;
  userState.page = 1;
  loadUserCatalog();
});

document.getElementById('user-modul').addEventListener('change', () => {
  userState.endpoint = document.getElementById('user-modul').value;
  userState.search = '';
  userState.page = 1;

  document.getElementById('user-search').value = '';

  loadUserCatalog();
});

document.getElementById('user-btn-reset').addEventListener('click', () => {
  userState.endpoint = document.getElementById('user-modul').value;
  document.getElementById('user-search').value = '';

  userState.search = '';
  userState.page = 1;

  loadUserCatalog();
});

document.getElementById('user-btn-prev').addEventListener('click', () => {
  if (userState.page > 1) {
    userState.page--;
    loadUserCatalog();
  }
});

document.getElementById('user-btn-next').addEventListener('click', () => {
  userState.page++;
  loadUserCatalog();
});

// ==========================================
// 2. ADMIN PPKL
// ==========================================
const ppklState = { page: 1, perPage: 5, search: '' };

const tbodyPpkl = document.getElementById('tbody-ppkl');
const feedbackPpkl = document.getElementById('feedback-ppkl');

const loadPpkl = async () => {
  const prevBtn = document.getElementById('prev-ppkl');
  const nextBtn = document.getElementById('next-ppkl');

  renderLoadingState(tbodyPpkl, 5);
  setPaginationLoading(prevBtn, nextBtn, true);

  try {
    const envelope = await fetchPpkl('lahans', ppklState);
    const { items, meta } = normalizeEnvelope(envelope, 'lahans', ppklState);

    if (items.length === 0) {
      renderEmptyState(tbodyPpkl, ppklState.search, () => {
        document.getElementById('search-ppkl').value = '';
        ppklState.search = '';
        ppklState.page = 1;
        loadPpkl();
      }, 5);
    } else {
      tbodyPpkl.innerHTML = items.map((item) => {
        const namaLahan = item.name ?? item.nama_lahan ?? '-';
        const lokasiLahan = item.location ?? item.lokasi ?? '-';
        const ketLahan = item.desc ?? item.luas_lahan ?? item.luas ?? '-';

        return `
          <tr>
            <td>#${item.id}</td>
            <td>${namaLahan}</td>
            <td>${lokasiLahan}</td>
            <td>${ketLahan}</td>
            <td>
              <button type="button" class="btn-warn"
                data-act="edit"
                data-id="${item.id}"
                data-nama="${namaLahan}"
                data-lokasi="${lokasiLahan}">
                Edit Lokasi
              </button>
              <button type="button" class="btn-del"
                data-act="delete"
                data-id="${item.id}">
                Hapus
              </button>
            </td>
          </tr>
        `;
      }).join('');
    }

    renderPaginationControls(
      meta,
      document.getElementById('info-ppkl'),
      prevBtn,
      nextBtn
    );

  } catch (err) {
    renderErrorState(tbodyPpkl, err.message, loadPpkl, 5);
    setPaginationLoading(prevBtn, nextBtn, false);
  }
};

// Tambah data PPKL
document.getElementById('form-ppkl').addEventListener('submit', async (e) => {
  e.preventDefault();

  const button = e.target.querySelector('[type="submit"]');
  const originalText = button?.textContent || 'Simpan';

  const payload = {
    name: document.getElementById('ppkl-nama').value.trim(),
    location: document.getElementById('ppkl-lokasi').value.trim(),
    desc: String(document.getElementById('ppkl-luas').value).trim()
  };

  setFormLoading(button, true, originalText);

  try {
    const res = await createPpkl('lahans', payload);

    feedbackPpkl.style.color = '#15803d';
    feedbackPpkl.textContent = `✔ ${res.message}`;

    e.target.reset();
    ppklState.page = 1;

    await logPpkl('CREATE_LAHAN', {
      module: 'PPKL',
      ...payload
    });

    await loadPpkl();

  } catch (err) {
    feedbackPpkl.style.color = '#dc2626';
    feedbackPpkl.textContent = `✖ ${err.message}`;

  } finally {
    setFormLoading(button, false, originalText);
  }
});

// Edit dan hapus data PPKL
tbodyPpkl.addEventListener('click', async (e) => {
  const target = e.target.closest('[data-act]');
  if (!target) return;

  const act = target.getAttribute('data-act');
  const id = target.getAttribute('data-id');

  if (!act || !id) return;

  try {
    if (act === 'edit') {
      const lokasiBaru = prompt(
        'Masukkan lokasi baru:',
        target.getAttribute('data-lokasi')
      );

      if (!lokasiBaru || !lokasiBaru.trim()) return;

      await updatePpkl('lahans', id, {
        name: target.getAttribute('data-nama'),
        location: lokasiBaru.trim()
      });

      await logPpkl('UPDATE_LAHAN', {
        module: 'PPKL',
        lahan_id: Number(id),
        location: lokasiBaru.trim()
      });

      await loadPpkl();

    } else if (act === 'delete' && confirm(`Hapus lahan ID #${id}?`)) {
      await deletePpkl('lahans', id);

      await logPpkl('DELETE_LAHAN', {
        module: 'PPKL',
        lahan_id: Number(id)
      });

      await loadPpkl();
    }

  } catch (err) {
    alert(err.message);
  }
});

document.getElementById('btn-search-ppkl').addEventListener('click', () => {
  ppklState.search = document.getElementById('search-ppkl').value;
  ppklState.page = 1;
  loadPpkl();
});

document.getElementById('prev-ppkl').addEventListener('click', () => {
  if (ppklState.page > 1) {
    ppklState.page--;
    loadPpkl();
  }
});

document.getElementById('next-ppkl').addEventListener('click', () => {
  ppklState.page++;
  loadPpkl();
});

// ==========================================
// 3. ADMIN ANALISIS DATA
// ==========================================
const analisisState = { page: 1, perPage: 5, search: '' };

const tbodyAnalisis = document.getElementById('tbody-analisis');
const feedbackAnalisis = document.getElementById('feedback-analisis');

// Mengisi dropdown pilihan lahan
const populateLahanDropdown = async () => {
  const selectEl = document.getElementById('analisis-lahan-id');

  try {
    const envelope = await fetchPpkl('lahans', {
      page: 1,
      perPage: 100
    });

    const lahans = Array.isArray(envelope.data)
      ? envelope.data
      : (envelope.data?.lahans || []);

    selectEl.innerHTML =
      '<option value="">-- Pilih Lahan (Relasi 1:N) --</option>' +
      lahans.map((l) => `
        <option value="${l.id}">
          #${l.id} - ${l.name ?? l.nama_lahan} (${l.location ?? l.lokasi})
        </option>
      `).join('');

  } catch (err) {
    console.warn('Gagal memuat pilihan lahan:', err.message);
  }
};

// Memuat data Analisis
const loadAnalisis = async () => {
  const prevBtn = document.getElementById('prev-analisis');
  const nextBtn = document.getElementById('next-analisis');

  renderLoadingState(tbodyAnalisis, 5);
  setPaginationLoading(prevBtn, nextBtn, true);

  try {
    await populateLahanDropdown();

    const envelope = await fetchAnalisis('tanamans', analisisState);
    const { items, meta } = normalizeEnvelope(
      envelope,
      'tanamans',
      analisisState
    );

    if (items.length === 0) {
      renderEmptyState(tbodyAnalisis, analisisState.search, () => {
        document.getElementById('search-analisis').value = '';
        analisisState.search = '';
        analisisState.page = 1;
        loadAnalisis();
      }, 5);
    } else {
      tbodyAnalisis.innerHTML = items.map((item) => `
        <tr>
          <td>#${item.id}</td>
          <td><span class="badge">Lahan #${item.lahan_id}</span></td>
          <td>${item.nama_tanaman}</td>
          <td>${item.status_pertumbuhan}</td>
          <td>
            <button type="button" class="btn-warn"
              data-act="status"
              data-id="${item.id}"
              data-nama="${item.nama_tanaman}"
              data-lahan="${item.lahan_id}"
              data-status="${item.status_pertumbuhan}">
              Ubah Status
            </button>
            <button type="button" class="btn-del"
              data-act="delete"
              data-id="${item.id}">
              Hapus
            </button>
          </td>
        </tr>
      `).join('');
    }

    renderPaginationControls(
      meta,
      document.getElementById('info-analisis'),
      prevBtn,
      nextBtn
    );

  } catch (err) {
    renderErrorState(tbodyAnalisis, err.message, loadAnalisis, 5);
    setPaginationLoading(prevBtn, nextBtn, false);
  }
};

// Tambah data tanaman
document.getElementById('form-analisis').addEventListener('submit', async (e) => {
  e.preventDefault();

  const button = e.target.querySelector('[type="submit"]');
  const originalText = button?.textContent || 'Simpan';

  const payload = {
    lahan_id: Number(document.getElementById('analisis-lahan-id').value),
    nama_tanaman: document.getElementById('analisis-nama').value.trim(),
    status_pertumbuhan: document.getElementById('analisis-status').value
  };

  setFormLoading(button, true, originalText);

  try {
    const res = await createAnalisis('tanamans', payload);

    feedbackAnalisis.style.color = '#15803d';
    feedbackAnalisis.textContent = `✔ ${res.message}`;

    e.target.reset();
    analisisState.page = 1;

    await logPpkl('CREATE_TANAMAN', {
      module: 'Analisis Data',
      ...payload
    });

    await loadAnalisis();

  } catch (err) {
    feedbackAnalisis.style.color = '#dc2626';
    feedbackAnalisis.textContent = `✖ ${err.message}`;

  } finally {
    setFormLoading(button, false, originalText);
  }
});

// Ubah status dan hapus tanaman
tbodyAnalisis.addEventListener('click', async (e) => {
  const target = e.target.closest('[data-act]');
  if (!target) return;

  const act = target.getAttribute('data-act');
  const id = target.getAttribute('data-id');

  if (!act || !id) return;

  try {
    if (act === 'status') {
      const cur = target.getAttribute('data-status');
      const next = cur === 'Sehat' ? 'Siap Panen' : 'Sehat';

      await updateAnalisis('tanamans', id, {
        lahan_id: Number(target.getAttribute('data-lahan')),
        nama_tanaman: target.getAttribute('data-nama'),
        status_pertumbuhan: next
      });

      await logPpkl('UPDATE_TANAMAN', {
        module: 'Analisis Data',
        tanaman_id: Number(id),
        status_pertumbuhan: next
      });

      await loadAnalisis();

    } else if (act === 'delete' && confirm(`Hapus tanaman ID #${id}?`)) {
      await deleteAnalisis('tanamans', id);

      await logPpkl('DELETE_TANAMAN', {
        module: 'Analisis Data',
        tanaman_id: Number(id)
      });

      await loadAnalisis();
    }

  } catch (err) {
    alert(err.message);
  }
});

document.getElementById('btn-search-analisis').addEventListener('click', () => {
  analisisState.search = document.getElementById('search-analisis').value;
  analisisState.page = 1;
  loadAnalisis();
});

document.getElementById('prev-analisis').addEventListener('click', () => {
  if (analisisState.page > 1) {
    analisisState.page--;
    loadAnalisis();
  }
});

document.getElementById('next-analisis').addEventListener('click', () => {
  analisisState.page++;
  loadAnalisis();
});

// ==========================================
// 4. ADMIN ADMINISTRASI
// ==========================================
const admState = { page: 1, perPage: 5, search: '' };

const tbodyAdm = document.getElementById('tbody-adm');
const feedbackAdm = document.getElementById('feedback-adm');

const loadAdm = async () => {
  const prevBtn = document.getElementById('prev-adm');
  const nextBtn = document.getElementById('next-adm');

  renderLoadingState(tbodyAdm, 5);
  setPaginationLoading(prevBtn, nextBtn, true);

  try {
    const envelope = await fetchAdm('administrasi', admState);
    const { items, meta } = normalizeEnvelope(
      envelope,
      'administrasi',
      admState
    );

    if (items.length === 0) {
      renderEmptyState(tbodyAdm, admState.search, () => {
        document.getElementById('search-adm').value = '';
        admState.search = '';
        admState.page = 1;
        loadAdm();
      }, 5);
    } else {
      tbodyAdm.innerHTML = items.map((item) => `
        <tr>
          <td>#${item.id}</td>
          <td>${item.nama_pengelola || item.nama || '-'}</td>
          <td>${item.kontak || '-'}</td>
          <td>${item.jabatan || item.keterangan || '-'}</td>
          <td>
            <button type="button" class="btn-warn"
              data-act="edit"
              data-id="${item.id}"
              data-nama="${item.nama_pengelola || item.nama}"
              data-kontak="${item.kontak}">
              Edit Kontak
            </button>
            <button type="button" class="btn-del"
              data-act="delete"
              data-id="${item.id}">
              Hapus
            </button>
          </td>
        </tr>
      `).join('');
    }

    renderPaginationControls(
      meta,
      document.getElementById('info-adm'),
      prevBtn,
      nextBtn
    );

  } catch (err) {
    renderErrorState(tbodyAdm, err.message, loadAdm, 5);
    setPaginationLoading(prevBtn, nextBtn, false);
  }
};

// Tambah administrasi
document.getElementById('form-adm').addEventListener('submit', async (e) => {
  e.preventDefault();

  const button = e.target.querySelector('[type="submit"]');
  const originalText = button?.textContent || 'Simpan';

  const payload = {
    nama_pengelola: document.getElementById('adm-nama').value.trim(),
    kontak: document.getElementById('adm-kontak').value.trim()
  };

  setFormLoading(button, true, originalText);

  try {
    const res = await createAdm('administrasi', payload);

    feedbackAdm.style.color = '#15803d';
    feedbackAdm.textContent = `✔ ${res.message}`;

    e.target.reset();
    admState.page = 1;

    await logPpkl('CREATE_ADMINISTRASI', {
      module: 'Administrasi',
      ...payload
    });

    await loadAdm();

  } catch (err) {
    feedbackAdm.style.color = '#dc2626';
    feedbackAdm.textContent = `✖ ${err.message}`;

  } finally {
    setFormLoading(button, false, originalText);
  }
});

// Edit dan hapus administrasi
tbodyAdm.addEventListener('click', async (e) => {
  const target = e.target.closest('[data-act]');
  if (!target) return;

  const act = target.getAttribute('data-act');
  const id = target.getAttribute('data-id');

  if (!act || !id) return;

  try {
    if (act === 'edit') {
      const kontakBaru = prompt(
        'Masukkan nomor kontak baru:',
        target.getAttribute('data-kontak')
      );

      if (!kontakBaru || !kontakBaru.trim()) return;

      await updateAdm('administrasi', id, {
        nama_pengelola: target.getAttribute('data-nama'),
        kontak: kontakBaru.trim()
      });

      await logPpkl('UPDATE_ADMINISTRASI', {
        module: 'Administrasi',
        admin_id: Number(id),
        kontak: kontakBaru.trim()
      });

      await loadAdm();

    } else if (act === 'delete' && confirm(`Hapus data administrasi ID #${id}?`)) {
      await deleteAdm('administrasi', id);

      await logPpkl('DELETE_ADMINISTRASI', {
        module: 'Administrasi',
        admin_id: Number(id)
      });

      await loadAdm();
    }

  } catch (err) {
    alert(err.message);
  }
});

document.getElementById('btn-search-adm').addEventListener('click', () => {
  admState.search = document.getElementById('search-adm').value;
  admState.page = 1;
  loadAdm();
});

document.getElementById('prev-adm').addEventListener('click', () => {
  if (admState.page > 1) {
    admState.page--;
    loadAdm();
  }
});

document.getElementById('next-adm').addEventListener('click', () => {
  admState.page++;
  loadAdm();
});

// ==========================================
// 5. NAVIGASI TAB & MUAT AWAL
// ==========================================
const loaders = {
  'view-user': loadUserCatalog,
  'view-ppkl': loadPpkl,
  'view-analisis': loadAnalisis,
  'view-administrasi': loadAdm
};

document.querySelectorAll('.nav-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    const target = btn.getAttribute('data-target');

    document.querySelectorAll('.nav-btn').forEach((b) => {
      b.classList.remove('active');
    });

    document.querySelectorAll('.view-section').forEach((s) => {
      s.classList.remove('active');
    });

    btn.classList.add('active');
    document.getElementById(target).classList.add('active');

    if (loaders[target]) {
      loaders[target]();
    }
  });
});

document.addEventListener('DOMContentLoaded', () => {
  loadUserCatalog();
});
