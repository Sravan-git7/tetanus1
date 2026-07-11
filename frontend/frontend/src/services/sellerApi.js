const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const handleResponse = async (response) => {
  if (!response.ok) {
    let errorDetail = '';
    try {
      const errData = await response.json();
      errorDetail = errData.detail || response.statusText;
    } catch {
      errorDetail = response.statusText;
    }
    throw new Error(`API Error (${response.status}): ${errorDetail}`);
  }
  const result = await response.json();
  if (result && result.success) {
    return result.data;
  }
  throw new Error(result.message || 'API request failed');
};

const withTimeout = (promise, ms = 15000) => {
  const timeout = new Promise((_, reject) =>
    setTimeout(() => reject(new Error('Request timeout')), ms)
  );
  return Promise.race([promise, timeout]);
};

export const fetchSellerDashboard = async () => {
  const response = await withTimeout(
    fetch(`${API_BASE_URL}/api/v1/seller/dashboard`)
  );
  return handleResponse(response);
};

export const fetchSellerProducts = async (params = {}) => {
  const queryParams = new URLSearchParams();
  Object.entries(params).forEach(([key, val]) => {
    if (val !== undefined && val !== null && val !== '') {
      queryParams.append(key, val);
    }
  });
  const response = await withTimeout(
    fetch(`${API_BASE_URL}/api/v1/seller/products?${queryParams.toString()}`)
  );
  return handleResponse(response);
};

export const fetchSellerProductDetails = async (productId) => {
  const response = await withTimeout(
    fetch(`${API_BASE_URL}/api/v1/seller/products/${productId}`)
  );
  return handleResponse(response);
};

export const fetchSellerInventory = async () => {
  const response = await withTimeout(
    fetch(`${API_BASE_URL}/api/v1/seller/inventory`)
  );
  return handleResponse(response);
};

export const fetchSellerMissions = async () => {
  const response = await withTimeout(
    fetch(`${API_BASE_URL}/api/v1/seller/missions`)
  );
  return handleResponse(response);
};

export const fetchSellerBundles = async () => {
  const response = await withTimeout(
    fetch(`${API_BASE_URL}/api/v1/seller/bundles`)
  );
  return handleResponse(response);
};

export const generateSellerBundle = async (mission, budget) => {
  const response = await withTimeout(
    fetch(`${API_BASE_URL}/api/v1/seller/generate-bundle`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ mission, budget }),
    }),
    30000 // 30s for AI generation
  );
  return handleResponse(response);
};

export const fetchSellerAnalytics = async () => {
  const response = await withTimeout(
    fetch(`${API_BASE_URL}/api/v1/seller/analytics`)
  );
  return handleResponse(response);
};

export const fetchSellerNetwork = async () => {
  const response = await withTimeout(
    fetch(`${API_BASE_URL}/api/v1/seller/network`)
  );
  return handleResponse(response);
};

export const fetchSellerEvents = async () => {
  const response = await withTimeout(
    fetch(`${API_BASE_URL}/api/v1/seller/events`)
  );
  return handleResponse(response);
};
