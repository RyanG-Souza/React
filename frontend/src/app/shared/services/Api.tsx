import axios from 'axios';

const BASE_URL = process.env.REACT_APP_API_URL;

export const api = axios.create({
  baseURL: BASE_URL,
  timeout: 10000,
});

api.interceptors.request.use(
  (config) => {
    const clientId = localStorage.getItem('client_id_data');

    if (clientId) {
      const item = JSON.parse(clientId);
      config.headers['X-Client-ID'] = item.value;
    }

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

;