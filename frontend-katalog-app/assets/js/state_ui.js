
// ==========================================
// LOADING STATE
// ==========================================

export const renderLoadingState = (tbodyElement, colspan = 5) => {
  tbodyElement.innerHTML = `
    <tr>
      <td colspan="${colspan}">
        <div class="state-box loading-state">
          <div class="spinner"></div>
          <p><strong>Memuat data AgriManage...</strong></p>
          <small>Menghubungi REST API Backend (Port 5000)</small>
        </div>
      </td>
    </tr>
  `;
};

// ==========================================
// EMPTY STATE
// ==========================================
export const renderEmptyState = (
  tbodyElement,
  searchQuery = '',
  onResetCallback = null,
  colspan = 5
) => {
  const pesan = searchQuery
    ? `Tidak ditemukan data dengan kata kunci "<strong>${searchQuery}</strong>".`
    : 'Belum ada data yang tersimpan.';

  tbodyElement.innerHTML = `
    <tr>
      <td colspan="${colspan}">
        <div class="state-box empty-state">
          <div class="state-icon">📭</div>
          <p class="state-title">Data Tidak Ditemukan</p>
          <p class="state-desc">${pesan}</p>
          ${
            searchQuery
              ? '<button type="button" id="btn-empty-reset" class="btn-secondary">Reset Pencarian</button>'
              : ''
          }
        </div>
      </td>
    </tr>
  `;

  if (searchQuery && typeof onResetCallback === 'function') {
    tbodyElement
      .querySelector('#btn-empty-reset')
      ?.addEventListener('click', onResetCallback);
  }
};

// ==========================================
// ERROR STATE
// ==========================================
export const renderErrorState = (
  tbodyElement,
  errorMessage,
  onRetryCallback,
  colspan = 5
) => {
  tbodyElement.innerHTML = `
    <tr>
      <td colspan="${colspan}">
        <div class="state-box error-state">
          <div class="state-icon">⚠️</div>
          <p class="state-title">Gagal Mengambil Data!</p>
          <p class="state-desc">${errorMessage}</p>
          <button type="button" id="btn-retry-fetch" class="btn-retry">
            🔄 Coba Lagi (Retry)
          </button>
        </div>
      </td>
    </tr>
  `;

  const retryBtn = tbodyElement.querySelector('#btn-retry-fetch');

  if (retryBtn && typeof onRetryCallback === 'function') {
    retryBtn.addEventListener('click', onRetryCallback);
  }
};
