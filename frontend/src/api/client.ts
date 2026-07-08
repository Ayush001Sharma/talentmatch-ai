import axios from 'axios'
// The openapi-typescript package generates the shapes, but we use Axios for the runtime.

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

export const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Authentication-ready interceptor
apiClient.interceptors.request.use(
  (config) => {
    // const token = localStorage.getItem('token')
    // if (token && config.headers) {
    //   config.headers.Authorization = `Bearer ${token}`
    // }
    return config
  },
  (error) => Promise.reject(error)
)

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // if (error.response?.status === 401) {
    //   window.location.href = '/login'
    // }
    return Promise.reject(error)
  }
)

export type components = {
  schemas: {
    JobRead: any; // We will define these more explicitly if we don't rely entirely on the generated ones, or we can extract from the paths.
  }
}

