import axios from 'axios';
import { jwtDecode } from 'jwt-decode';

// Auto-detect environment and set API URL
const isBrowser = typeof window !== 'undefined';
const isProduction = process.env.NODE_ENV === 'production';
const isVercel = process.env.VERCEL === '1';

// Priority:
// 1. Environment variable (for production deployment)
// 2. Current window location (for browser)
// 3. Default localhost (for local development)
const getApiBaseUrl = () => {
  if (process.env.NEXT_PUBLIC_API_URL) {
    return process.env.NEXT_PUBLIC_API_URL;
  }
  
  if (isBrowser && isProduction) {
    // In production browser, use relative API path (handled by Next.js rewrites)
    return '/api';
  }
  
  if (isBrowser) {
    // In development browser
    return 'http://127.0.0.1:8000/api';
  }
  
  // Server-side default
  return 'http://127.0.0.1:8000/api';
};

const API_BASE_URL = getApiBaseUrl();

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  // Enable credentials for JWT cookies if needed
  withCredentials: false,
});

// Request interceptor to add JWT token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle token refresh
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        const refreshToken = localStorage.getItem('refresh_token');
        const response = await axios.post(`${API_BASE_URL}/auth/token/refresh/`, {
          refresh: refreshToken,
        });
        
        const { access } = response.data;
        localStorage.setItem('access_token', access);
        
        originalRequest.headers.Authorization = `Bearer ${access}`;
        return apiClient(originalRequest);
      } catch (refreshError) {
        // Refresh failed, logout user
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }
    
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  login: (email: string, password: string) =>
    apiClient.post('/auth/token/', { email, password }),
  
  refresh: (refresh: string) =>
    apiClient.post('/auth/token/refresh/', { refresh }),
  
  verify: (token: string) =>
    apiClient.post('/auth/token/verify/', { token }),
  
  getCurrentUser: () =>
    apiClient.get('/accounts/me/'),
  
  updateProfile: (data: any) =>
    apiClient.patch('/accounts/me/update/', data),
  
  togglePrivacy: () =>
    apiClient.post('/accounts/toggle-privacy/'),
};

// Expert API
export const expertApi = {
  getDashboard: () =>
    apiClient.get('/profiles/expert/dashboard/'),
  
  getProfile: () =>
    apiClient.get('/profiles/expert/profile/'),
  
  updateProfile: (data: any) =>
    apiClient.patch('/profiles/expert/profile/', data),
  
  getProjects: () =>
    apiClient.get('/profiles/expert/projects/'),
  
  createProject: (data: any) =>
    apiClient.post('/profiles/expert/projects/', data),
  
  updateProject: (id: number, data: any) =>
    apiClient.patch(`/profiles/expert/projects/${id}/`, data),
  
  deleteProject: (id: number) =>
    apiClient.delete(`/profiles/expert/projects/${id}/`),
  
  getExperiences: () =>
    apiClient.get('/profiles/expert/experiences/'),
  
  createExperience: (data: any) =>
    apiClient.post('/profiles/expert/experiences/', data),
  
  getPreferences: () =>
    apiClient.get('/profiles/expert/preferences/'),
  
  createPreference: (data: any) =>
    apiClient.post('/profiles/expert/preferences/', data),
  
  updatePreference: (id: number, data: any) =>
    apiClient.patch(`/profiles/expert/preferences/${id}/`, data),
  
  deletePreference: (id: number) =>
    apiClient.delete(`/profiles/expert/preferences/${id}/`),
};

// Visionary API
export const visionaryApi = {
  getDashboard: () =>
    apiClient.get('/profiles/visionary/dashboard/'),
  
  getProfile: () =>
    apiClient.get('/profiles/visionary/profile/'),
  
  updateProfile: (data: any) =>
    apiClient.patch('/profiles/visionary/profile/', data),
  
  getLearningTargets: () =>
    apiClient.get('/profiles/visionary/learning-targets/'),
  
  createLearningTarget: (data: any) =>
    apiClient.post('/profiles/visionary/learning-targets/', data),
  
  getGrowthLogs: () =>
    apiClient.get('/profiles/visionary/growth-logs/'),
  
  createGrowthLog: (data: any) =>
    apiClient.post('/profiles/visionary/growth-logs/', data),
  
  getVisionBlocks: () =>
    apiClient.get('/profiles/visionary/vision-blocks/'),
  
  createVisionBlock: (data: any) =>
    apiClient.post('/profiles/visionary/vision-blocks/', data),
  
  getCertifications: () =>
    apiClient.get('/profiles/visionary/certifications/'),
  
  createCertification: (data: any) =>
    apiClient.post('/profiles/visionary/certifications/', data),
};

// Founder API
export const founderApi = {
  getDashboard: () =>
    apiClient.get('/profiles/founder/dashboard/'),
  
  getProfile: () =>
    apiClient.get('/profiles/founder/profile/'),
  
  updateProfile: (data: any) =>
    apiClient.patch('/profiles/founder/profile/', data),
};

// Company API
export const companyApi = {
  getAll: () =>
    apiClient.get('/profiles/companies/'),
  
  getBySlug: (slug: string) =>
    apiClient.get(`/profiles/companies/${slug}/`),
  
  getAdminDashboard: (slug: string) =>
    apiClient.get(`/profiles/companies/${slug}/admin/`),
  
  getTeam: (slug: string) =>
    apiClient.get(`/profiles/companies/${slug}/team/`),
};

// Workspace API
export const workspaceApi = {
  getTeams: () =>
    apiClient.get('/workspace/teams/'),
  
  getMyTeams: () =>
    apiClient.get('/workspace/teams/my/'),
  
  createTeam: (data: any) =>
    apiClient.post('/workspace/teams/create/', data),
  
  getTeam: (slug: string) =>
    apiClient.get(`/workspace/teams/${slug}/`),
  
  updateTeam: (slug: string, data: any) =>
    apiClient.patch(`/workspace/teams/${slug}/update/`, data),
  
  joinTeam: (slug: string, data: any) =>
    apiClient.post(`/workspace/teams/${slug}/join/`, data),
  
  getTeamRequests: (slug: string) =>
    apiClient.get(`/workspace/teams/${slug}/requests/`),
  
  handleJoinRequest: (requestId: number, action: 'accept' | 'reject') =>
    apiClient.post(`/workspace/join-requests/${requestId}/${action}/`),
  
  getMyJoinRequests: () =>
    apiClient.get('/workspace/my-join-requests/'),
  
  getTeamMessages: (slug: string) =>
    apiClient.get(`/workspace/teams/${slug}/messages/`),
  
  markMessagesRead: () =>
    apiClient.post('/workspace/messages/mark-read/'),
  
  getExpertDashboard: () =>
    apiClient.get('/workspace/expert/dashboard/'),
  
  getVisionaryDashboard: () =>
    apiClient.get('/workspace/visionary/dashboard/'),
};

// Network API
export const networkApi = {
  search: (query: string, role?: string) =>
    apiClient.get('/network/search/', { params: { q: query, role } }),
  
  getPosts: () =>
    apiClient.get('/network/posts/'),
  
  getMyPosts: () =>
    apiClient.get('/network/my-posts/'),
  
  createPost: (data: any) =>
    apiClient.post('/network/my-posts/', data),
  
  updatePost: (id: number, data: any) =>
    apiClient.patch(`/network/my-posts/${id}/`, data),
  
  deletePost: (id: number) =>
    apiClient.delete(`/network/my-posts/${id}/`),
  
  getPublicProfile: (username: string) =>
    apiClient.get(`/network/profile/${username}/`),
};

// Opportunities API
export const opportunitiesApi = {
  getFeed: () =>
    apiClient.get('/opportunities/feed/'),
  
  getJobs: (params?: any) =>
    apiClient.get('/opportunities/jobs/', { params }),
  
  getJob: (slug: string) =>
    apiClient.get(`/opportunities/jobs/${slug}/`),
  
  getMyJobs: () =>
    apiClient.get('/opportunities/my-jobs/'),
  
  createJob: (data: any) =>
    apiClient.post('/opportunities/my-jobs/', data),
  
  updateJob: (id: number, data: any) =>
    apiClient.patch(`/opportunities/my-jobs/${id}/`, data),
  
  deleteJob: (id: number) =>
    apiClient.delete(`/opportunities/my-jobs/${id}/`),
  
  applyToJob: (slug: string, data: any) =>
    apiClient.post(`/opportunities/jobs/${slug}/apply/`, data),
  
  getMyApplications: () =>
    apiClient.get('/opportunities/my-applications/'),
  
  getJobApplicants: (slug: string) =>
    apiClient.get(`/opportunities/jobs/${slug}/applicants/`),
  
  getApplicantBoard: (slug: string) =>
    apiClient.get(`/opportunities/jobs/${slug}/applicant-board/`),
  
  updateApplicationStatus: (applicationId: number, status: string) =>
    apiClient.post(`/opportunities/applications/${applicationId}/status/`, { status }),
};

export default apiClient;
