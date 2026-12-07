
const API_BASE_URL = 'http://127.0.0.1:5000/api/v1';

// Helper validasi status HTTP dan parsing JSON
const handleJsonResponse = async (response) => {
  if (!response.ok) {
    let errBody = {};

    try {
      errBody = await response.json();
    } catch {
      errBody = {};
    }

    const rawErr = errBody.message ?? errBody.errors;
    const detail = typeof rawErr === 'string'
      ? rawErr
      : rawErr
        ? JSON.stringify(rawErr)
        : `HTTP Error ${response.status}`;

    throw new Error(detail);
  }

  return await response.json();
};

// 1. GET dengan Query Parameters (?page, ?per_page, ?search)
export const fetchResource = async (endpoint, { page = 1, perPage = 5, search = '' } = {}) => {
  const params = new URLSearchParams({
    page: page,
    per_page: perPage,
    search: search.trim()
  });

  const response = await fetch(`${API_BASE_URL}/lahans?${params.toString()}`, {
    method: 'GET',
    headers: { 'Accept': 'application/json' }
  });

  return await handleJsonResponse(response);
};

// 2. POST dengan Serialisasi JSON (JSON.stringify)
export const createResource = async (endpoint, payload) => {
  const response = await fetch(`${API_BASE_URL}/lahans`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    },
    body: JSON.stringify(payload)
  });

  return await handleJsonResponse(response);
};

// 3. PUT untuk Pembaruan Data berdasarkan ID
export const updateResource = async (endpoint, id, payload) => {
  const response = await fetch(`${API_BASE_URL}/lahans/${id}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    },
    body: JSON.stringify(payload)
  });

  return await handleJsonResponse(response);
};

// 4. DELETE untuk Menghapus Data berdasarkan ID
export const deleteResource = async (endpoint, id) => {
  const response = await fetch(`${API_BASE_URL}/lahans/${id}`, {
    method: 'DELETE',
    headers: { 'Accept': 'application/json' }
  });

  return await handleJsonResponse(response);
};

// 5. POST Audit Trail ke MongoDB (/api/v1/logs)
export const sendActivityLog = async (action, metadata) => {
  try {
    const response = await fetch(`${API_BASE_URL}/logs`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      },
      body: JSON.stringify({
        user_id: '1125',
        action,
        metadata
      })
    });

    return await handleJsonResponse(response);
  } catch (err) {
    console.warn('[MongoDB Log] Gagal mencatat aktivitas:', err.message);
  }
};
