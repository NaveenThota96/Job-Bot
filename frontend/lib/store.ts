import { create } from "zustand"
import { persist } from "zustand/middleware"
import type { User, Resume, JobApplication, JobPreference, PortalCredential, DashboardStats, SearchSession, MatchResult } from "@/types"

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  setAuth: (user: User, token: string) => void
  logout: () => void
  updateUser: (user: Partial<User>) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      setAuth: (user, token) => set({ user, token, isAuthenticated: true }),
      logout: () => set({ user: null, token: null, isAuthenticated: false }),
      updateUser: (userData) =>
        set((state) => ({
          user: state.user ? { ...state.user, ...userData } : null,
        })),
    }),
    {
      name: "auth-storage",
      partialize: (state) => ({ user: state.user, token: state.token, isAuthenticated: state.isAuthenticated }),
    }
  )
)

interface ResumeState {
  resumes: Resume[]
  primaryResume: Resume | null
  isLoading: boolean
  setResumes: (resumes: Resume[]) => void
  addResume: (resume: Resume) => void
  updateResume: (id: number, data: Partial<Resume>) => void
  removeResume: (id: number) => void
  setPrimaryResume: (resume: Resume | null) => void
  setLoading: (loading: boolean) => void
}

export const useResumeStore = create<ResumeState>((set) => ({
  resumes: [],
  primaryResume: null,
  isLoading: false,
  setResumes: (resumes) => {
    const primary = resumes.find((r) => r.is_primary) || null
    set({ resumes, primaryResume: primary })
  },
  addResume: (resume) =>
    set((state) => {
      const resumes = [...state.resumes, resume]
      const primary = resume.is_primary ? resume : state.primaryResume
      return { resumes, primaryResume: primary }
    }),
  updateResume: (id, data) =>
    set((state) => {
      const resumes = state.resumes.map((r) => (r.id === id ? { ...r, ...data } : r))
      const primary = resumes.find((r) => r.is_primary) || null
      return { resumes, primaryResume: primary }
    }),
  removeResume: (id) =>
    set((state) => {
      const resumes = state.resumes.filter((r) => r.id !== id)
      const primary = state.primaryResume?.id === id ? null : state.primaryResume
      return { resumes, primaryResume: primary }
    }),
  setPrimaryResume: (resume) => set({ primaryResume: resume }),
  setLoading: (loading) => set({ isLoading: loading }),
}))

interface JobState {
  applications: JobApplication[]
  dashboardStats: DashboardStats | null
  searchHistory: SearchSession[]
  currentSearch: SearchSession | null
  matchResults: Record<number, MatchResult>
  isLoading: boolean
  setApplications: (apps: JobApplication[]) => void
  addApplication: (app: JobApplication) => void
  updateApplication: (id: number, data: Partial<JobApplication>) => void
  removeApplication: (id: number) => void
  setDashboardStats: (stats: DashboardStats) => void
  setSearchHistory: (history: SearchSession[]) => void
  setCurrentSearch: (search: SearchSession | null) => void
  setMatchResult: (jobId: number, result: MatchResult) => void
  setLoading: (loading: boolean) => void
}

export const useJobStore = create<JobState>((set) => ({
  applications: [],
  dashboardStats: null,
  searchHistory: [],
  currentSearch: null,
  matchResults: {},
  isLoading: false,
  setApplications: (applications) => set({ applications }),
  addApplication: (app) => set((state) => ({ applications: [app, ...state.applications] })),
  updateApplication: (id, data) =>
    set((state) => ({
      applications: state.applications.map((a) => (a.id === id ? { ...a, ...data } : a)),
    })),
  removeApplication: (id) =>
    set((state) => ({
      applications: state.applications.filter((a) => a.id !== id),
    })),
  setDashboardStats: (stats) => set({ dashboardStats: stats }),
  setSearchHistory: (history) => set({ searchHistory: history }),
  setCurrentSearch: (search) => set({ currentSearch: search }),
  setMatchResult: (jobId, result) =>
    set((state) => ({ matchResults: { ...state.matchResults, [jobId]: result } })),
  setLoading: (loading) => set({ isLoading: loading }),
}))

interface PreferenceState {
  preferences: JobPreference | null
  setPreferences: (prefs: JobPreference) => void
  updatePreferences: (data: Partial<JobPreference>) => void
}

export const usePreferenceStore = create<PreferenceState>((set) => ({
  preferences: null,
  setPreferences: (preferences) => set({ preferences }),
  updatePreferences: (data) =>
    set((state) => ({
      preferences: state.preferences ? { ...state.preferences, ...data } : null,
    })),
}))

interface CredentialState {
  credentials: PortalCredential[]
  setCredentials: (creds: PortalCredential[]) => void
  addCredential: (cred: PortalCredential) => void
  updateCredential: (id: number, data: Partial<PortalCredential>) => void
  removeCredential: (id: number) => void
}

export const useCredentialStore = create<CredentialState>((set) => ({
  credentials: [],
  setCredentials: (credentials) => set({ credentials }),
  addCredential: (cred) => set((state) => ({ credentials: [...state.credentials, cred] })),
  updateCredential: (id, data) =>
    set((state) => ({
      credentials: state.credentials.map((c) => (c.id === id ? { ...c, ...data } : c)),
    })),
  removeCredential: (id) =>
    set((state) => ({
      credentials: state.credentials.filter((c) => c.id !== id),
    })),
}))

interface UIState {
  sidebarOpen: boolean
  theme: "light" | "dark" | "system"
  toasts: Toast[]
  setSidebarOpen: (open: boolean) => void
  toggleSidebar: () => void
  setTheme: (theme: "light" | "dark" | "system") => void
  addToast: (toast: Omit<Toast, "id">) => void
  removeToast: (id: string) => void
}

export interface Toast {
  id: string
  type: "success" | "error" | "warning" | "info"
  title: string
  message?: string
  duration?: number
}

export const useUIStore = create<UIState>()(
  persist(
    (set, get) => ({
      sidebarOpen: true,
      theme: "light",
      toasts: [],
      setSidebarOpen: (open) => set({ sidebarOpen: open }),
      toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
      setTheme: (theme) => {
        if (typeof window !== "undefined") {
          const dark =
            theme === "dark" ||
            (theme === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches)
          document.documentElement.classList.toggle("dark", dark)
        }
        set({ theme })
      },
      addToast: (toast) => {
        const id = Math.random().toString(36).slice(2)
        const newToast = { ...toast, id, duration: toast.duration ?? 5000 }
        set((state) => ({ toasts: [...state.toasts, newToast] }))
        setTimeout(() => get().removeToast(id), newToast.duration)
      },
      removeToast: (id) => set((state) => ({ toasts: state.toasts.filter((t) => t.id !== id) })),
    }),
    {
      name: "ui-storage",
      partialize: (state) => ({ theme: state.theme, sidebarOpen: state.sidebarOpen }),
    }
  )
)