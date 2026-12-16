import axios, { AxiosError, InternalAxiosRequestConfig } from "axios"

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    "Content-Type": "application/json",
  },
})

let accessToken: string | null = null

export function setAccessToken(token: string | null) {
  accessToken = token
  if (token) {
    api.defaults.headers.common["Authorization"] = `Bearer ${token}`
  } else {
    delete api.defaults.headers.common["Authorization"]
  }
}

api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    if (accessToken) {
      config.headers.Authorization = `Bearer ${accessToken}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    if (error.response?.status === 401) {
      setAccessToken(null)
      if (typeof window !== "undefined") {
        window.location.href = "/login"
      }
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  login: (email: string, password: string) =>
    api.post("/auth/login", new URLSearchParams({ username: email, password })),
  register: (data: { email: string; password: string; full_name?: string }) =>
    api.post("/auth/register", data),
  me: () => api.get("/auth/me"),
  updateMe: (data: { full_name?: string }) => api.patch("/auth/me", data),
}

export const resumeApi = {
  upload: (file: File, isPrimary: boolean = false) => {
    const formData = new FormData()
    formData.append("file", file)
    formData.append("is_primary", String(isPrimary))
    return api.post("/resumes/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    })
  },
  list: () => api.get("/resumes/"),
  get: (id: number) => api.get(`/resumes/${id}`),
  update: (id: number, data: Partial<{ is_primary: boolean; desired_roles: string[]; locations: string[]; salary_expectation: object }>) =>
    api.patch(`/resumes/${id}`, data),
  delete: (id: number) => api.delete(`/resumes/${id}`),
  reparse: (id: number) => api.post(`/resumes/${id}/reparse`),
}

export const jobsApi = {
  getPreferences: () => api.get("/jobs/preferences"),
  updatePreferences: (data: any) => api.patch("/jobs/preferences", data),
  getDashboard: () => api.get("/jobs/dashboard"),
  listApplications: (params?: { status?: string; portal?: string; limit?: number; offset?: number }) =>
    api.get("/jobs/applications", { params }),
  getApplication: (id: number) => api.get(`/jobs/applications/${id}`),
  updateApplication: (id: number, data: any) => api.patch(`/jobs/applications/${id}`, data),
  bulkAction: (data: { application_ids: number[]; action: string }) =>
    api.post("/jobs/applications/bulk-action", data),
  startSearch: (data: { name?: string; criteria: any }) => api.post("/jobs/search", data),
  getSearchHistory: () => api.get("/jobs/search/history"),
  matchJob: (jobId: number, resumeId: number) => api.post(`/jobs/match/${jobId}`, { resume_id: resumeId }),
  applyToJob: (jobId: number, resumeId: number, portal: string) =>
    api.post(`/jobs/apply/${jobId}`, { resume_id: resumeId, portal }),
  answerScreening: (applicationId: number, question: string) =>
    api.post(`/jobs/screening-answer/${applicationId}`, { question }),
  getPortals: () => api.get("/jobs/portals"),
}

export const credentialsApi = {
  list: () => api.get("/credentials/"),
  create: (data: { portal: string; email: string; password: string }) =>
    api.post("/credentials/", data),
  update: (id: number, data: { password?: string; is_active?: boolean }) =>
    api.patch(`/credentials/${id}`, data),
  delete: (id: number) => api.delete(`/credentials/${id}`),
  test: (id: number) => api.post(`/credentials/${id}/test`),
}