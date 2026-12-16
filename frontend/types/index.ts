export interface User {
  id: number
  email: string
  full_name: string | null
  avatar_url?: string | null
  is_active: boolean
  created_at: string
}

export interface ResumeParsedData {
  name: string | null
  email: string | null
  phone: string | null
  linkedin: string | null
  github: string | null
  portfolio: string | null
  summary: string | null
  skills: string[]
  experience: Experience[]
  education: Education[]
  projects: Project[]
  certifications: Certification[]
  languages: Language[]
  experience_years: number | null
  current_role: string | null
  locations?: string[] | null
  salary_expectation?: Record<string, unknown> | null
}

export interface Experience {
  title: string
  company: string
  location: string
  start_date: string
  end_date: string
  description: string[]
  technologies: string[]
}

export interface Education {
  degree: string
  institution: string
  graduation_year: string | null
  gpa: string | null
  field_of_study: string
}

export interface Project {
  name: string
  description: string
  technologies: string[]
  url: string
  dates: string
}

export interface Certification {
  name: string
  issuer: string
  date: string | null
  url: string
}

export interface Language {
  language: string
  proficiency: string
}

export interface Resume {
  id: number
  user_id: number
  filename: string
  file_path: string
  file_size: number
  mime_type: string
  parsed_data: ResumeParsedData | null
  raw_text: string | null
  skills: string[] | null
  experience_years: number | null
  current_role: string | null
  desired_roles: string[] | null
  locations: string[] | null
  salary_expectation: Record<string, any> | null
  is_primary: boolean
  created_at: string
  updated_at: string | null
}

export interface JobPreference {
  id: number
  user_id: number
  desired_titles: string[] | null
  excluded_titles: string[] | null
  required_skills: string[] | null
  preferred_skills: string[] | null
  excluded_skills: string[] | null
  min_experience_years: number | null
  max_experience_years: number | null
  locations: string[] | null
  remote_preference: string
  job_types: string[] | null
  min_salary: number | null
  max_salary: number | null
  currency: string
  excluded_companies: string[] | null
  preferred_companies: string[] | null
  company_sizes: string[] | null
  industries: string[] | null
  visa_sponsorship_required: boolean
  relocation_willing: boolean
  daily_application_limit: number
  auto_apply_enabled: boolean
  min_match_score: number
  created_at: string
  updated_at: string | null
}

export interface PortalCredential {
  id: number
  user_id: number
  portal: PortalType
  email: string
  is_active: boolean
  last_login: string | null
  login_error: string | null
  created_at: string
  updated_at: string | null
}

export type PortalType = "linkedin" | "indeed" | "naukri" | "internshala" | "glassdoor" | "wellfound"

export type ApplicationStatus = 
  | "pending" 
  | "searching" 
  | "found" 
  | "matching" 
  | "applying" 
  | "applied" 
  | "failed" 
  | "rejected" 
  | "interview" 
  | "offer"

export interface JobPosting {
  id: number
  portal: PortalType
  external_id: string
  url: string
  title: string
  company: string
  company_logo: string | null
  location: string | null
  is_remote: boolean
  job_type: string | null
  experience_level: string | null
  description: string | null
  requirements: string | null
  responsibilities: string | null
  benefits: string | null
  skills: string[] | null
  salary_min: number | null
  salary_max: number | null
  salary_currency: string
  posted_date: string | null
  expires_date: string | null
  scraped_at: string
}

export interface JobApplication {
  id: number
  user_id: number
  job_posting_id: number
  resume_id: number | null
  portal: PortalType
  status: ApplicationStatus
  match_score: number | null
  match_details: MatchDetails | null
  applied_at: string | null
  response_received_at: string | null
  interview_date: string | null
  offer_details: Record<string, any> | null
  error_message: string | null
  retry_count: number
  notes: string | null
  created_at: string
  updated_at: string | null
  job_posting: JobPosting | null
  resume: Resume | null
}

export interface MatchDetails {
  match_score: number
  match_reasons: string[]
  skill_gaps: string[]
  experience_match: boolean
  location_match: boolean
  salary_match: boolean
  recommendation: string
  detailed_analysis: {
    skills_alignment: string
    experience_alignment: string
    culture_fit: string
    growth_potential: string
    red_flags: string[]
  }
}

export interface MatchResult {
  job_id: number
  match_score: number
  match_reasons: string[]
  skill_gaps: string[]
  experience_match: boolean
  location_match: boolean
  salary_match: boolean
  recommendation: string
}

export interface SearchCriteria {
  keywords?: string
  location?: string
  remote?: string
  experience?: string
  job_type?: string
  salary_min?: number
  portal?: PortalType[]
}

export interface SearchSession {
  id: number
  user_id: number
  name: string | null
  criteria: SearchCriteria
  status: string
  jobs_found: number
  jobs_matched: number
  jobs_applied: number
  started_at: string
  completed_at: string | null
  error: string | null
}

export interface DashboardStats {
  total_applications: number
  applied: number
  pending: number
  interviews: number
  offers: number
  rejected: number
  match_rate: number
  applications_this_week: number
  applications_this_month: number
  top_portals: PortalStats[]
  recent_applications: JobApplication[]
}

export interface PortalStats {
  portal: string
  count: number
  avg_match: number
}