"use client"

import { useEffect, useState } from "react"
import { useDropzone } from "react-dropzone"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { cn } from "@/lib/utils"
import {
  Upload,
  FileText,
  CheckCircle,
  XCircle,
  Edit,
  Trash2,
  Download,
  Brain,
  Star,
  MapPin,
  DollarSign,
  Briefcase,
  GraduationCap,
  Award,
  Code,
  Globe,
  Languages,
} from "lucide-react"
import { useResumeStore, useAuthStore } from "@/lib/store"
import { resumeApi } from "@/lib/api"
import { Resume, ResumeParsedData } from "@/types"
import { toast } from "@/components/ui/use-toast"

export default function ResumePage() {
  const { resumes, primaryResume, setResumes, addResume, updateResume, removeResume, setPrimaryResume, isLoading, setLoading } = useResumeStore()
  const { isAuthenticated } = useAuthStore()
  const [uploading, setUploading] = useState(false)
  const [activeTab, setActiveTab] = useState("overview")

  useEffect(() => {
    if (isAuthenticated) fetchResumes()
  }, [isAuthenticated])

  const fetchResumes = async () => {
    setLoading(true)
    try {
      const res = await resumeApi.list()
      setResumes(res.data)
    } catch (error) {
      toast({ title: "Error", description: "Failed to load resumes", variant: "destructive" })
    } finally {
      setLoading(false)
    }
  }

  const onDrop = async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (!file) return
    
    setUploading(true)
    try {
      const isFirst = resumes.length === 0
      const res = await resumeApi.upload(file, isFirst)
      addResume(res.data)
      toast({ title: "Success", description: "Resume uploaded and parsed successfully" })
    } catch (error) {
      toast({ title: "Error", description: "Failed to upload resume", variant: "destructive" })
    } finally {
      setUploading(false)
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "application/pdf": [".pdf"],
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
      "application/msword": [".doc"],
    },
    maxFiles: 1,
    disabled: uploading,
  })

  const handleSetPrimary = async (id: number) => {
    try {
      await resumeApi.update(id, { is_primary: true })
      fetchResumes()
    } catch (error) {
      toast({ title: "Error", description: "Failed to set primary resume", variant: "destructive" })
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm("Are you sure you want to delete this resume?")) return
    try {
      await resumeApi.delete(id)
      removeResume(id)
      toast({ title: "Success", description: "Resume deleted" })
    } catch (error) {
      toast({ title: "Error", description: "Failed to delete resume", variant: "destructive" })
    }
  }

  const handleReparse = async (id: number) => {
    try {
      const res = await resumeApi.reparse(id)
      updateResume(id, { parsed_data: res.data.parsed_data, skills: res.data.skills, experience_years: res.data.experience_years, current_role: res.data.current_role })
      toast({ title: "Success", description: "Resume re-parsed successfully" })
    } catch (error) {
      toast({ title: "Error", description: "Failed to re-parse resume", variant: "destructive" })
    }
  }

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="h-8 w-48 animate-pulse bg-muted rounded" />
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {[...Array(3)].map((_, i) => (
            <Card key={i}><CardContent className="p-6 h-64 animate-pulse bg-muted" /></Card>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Resume Management</h1>
          <p className="text-muted-foreground mt-1">
            Upload and manage your resumes for AI-powered job matching
          </p>
        </div>
      </div>

      <Card className={cn("border-dashed", isDragActive && "border-primary bg-primary/5")}>
        <CardContent className="p-8">
          <div
            {...getRootProps()}
            className={cn(
              "relative flex flex-col items-center justify-center p-8 border-2 rounded-xl transition-colors cursor-pointer",
              isDragActive ? "border-primary bg-primary/5" : "border-muted"
            )}
          >
            <input {...getInputProps()} />
            <Upload className="h-12 w-12 text-muted-foreground/50 mb-4" />
            <p className="text-lg font-medium">
              {isDragActive ? "Drop your resume here" : "Drag & drop your resume, or click to browse"}
            </p>
            <p className="text-sm text-muted-foreground mt-1">
              Supports PDF, DOCX, DOC (Max 10MB)
            </p>
            {uploading && (
              <div className="mt-4 flex items-center gap-2">
                <div className="h-4 w-4 animate-spin rounded-full border-2 border-primary border-t-transparent" />
                <span>Parsing resume with AI...</span>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {resumes.length === 0 && !uploading && (
        <div className="text-center py-12">
          <FileText className="h-16 w-16 mx-auto text-muted-foreground/50 mb-4" />
          <h3 className="text-lg font-medium mb-2">No resumes uploaded yet</h3>
          <p className="text-muted-foreground">Upload your resume to get started with AI-powered job matching</p>
        </div>
      )}

      {resumes.length > 0 && (
        <div className="space-y-4">
          {resumes.map((resume) => (
            <Card key={resume.id} className={cn("card-hover", resume.is_primary && "border-primary/50")}>
              <CardHeader className="flex flex-row items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center">
                    <FileText className="h-6 w-6 text-primary" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="font-semibold">{resume.filename}</h3>
                      {resume.is_primary && (
                        <Badge variant="default" className="gap-1">
                          <Star className="h-3 w-3" />
                          Primary
                        </Badge>
                      )}
                    </div>
                    <p className="text-sm text-muted-foreground">
                      {resume.parsed_data?.name || "Unknown"} • {resume.experience_years ? `${resume.experience_years} years exp` : "Experience not detected"} • {resume.skills?.length || 0} skills
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {!resume.is_primary && (
                    <Button variant="outline" size="sm" onClick={() => handleSetPrimary(resume.id)}>
                      <Star className="h-4 w-4 mr-1" /> Set Primary
                    </Button>
                  )}
                  <Button variant="outline" size="sm" onClick={() => handleReparse(resume.id)}>
                    <Brain className="h-4 w-4 mr-1" /> Re-parse
                  </Button>
                  <Button variant="ghost" size="sm" onClick={() => handleDelete(resume.id)}>
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <Tabs defaultValue="overview" onValueChange={setActiveTab}>
                  <TabsList className="mb-4">
                    <TabsTrigger value="overview">Overview</TabsTrigger>
                    <TabsTrigger value="skills">Skills</TabsTrigger>
                    <TabsTrigger value="experience">Experience</TabsTrigger>
                    <TabsTrigger value="education">Education</TabsTrigger>
                    <TabsTrigger value="projects">Projects</TabsTrigger>
                  </TabsList>

                  <TabsContent value="overview" className="space-y-6">
                    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                      <InfoCard icon={Briefcase} label="Current Role" value={resume.parsed_data?.current_role || "Not detected"} />
                      <InfoCard icon={MapPin} label="Locations" value={resume.parsed_data?.locations?.join(", ") || "Not specified"} />
                      <InfoCard icon={DollarSign} label="Salary Expectation" value={resume.parsed_data?.salary_expectation ? JSON.stringify(resume.parsed_data.salary_expectation) : "Not specified"} />
                    </div>

                    {resume.parsed_data?.summary && (
                      <div>
                        <h4 className="font-medium mb-2">Professional Summary</h4>
                        <p className="text-muted-foreground">{resume.parsed_data.summary}</p>
                      </div>
                    )}

                    <div className="grid gap-4 md:grid-cols-2">
                      <ContactInfo icon={Mail} label="Email" value={resume.parsed_data?.email || "Not found"} />
                      <ContactInfo icon={Phone} label="Phone" value={resume.parsed_data?.phone || "Not found"} />
                      <ContactInfo icon={Linkedin} label="LinkedIn" value={resume.parsed_data?.linkedin || "Not found"} />
                      <ContactInfo icon={Github} label="GitHub" value={resume.parsed_data?.github || "Not found"} />
                      <ContactInfo icon={Globe} label="Portfolio" value={resume.parsed_data?.portfolio || "Not found"} />
                    </div>
                  </TabsContent>

                  <TabsContent value="skills">
                    <div className="flex flex-wrap gap-2">
                      {resume.parsed_data?.skills?.map((skill) => (
                        <Badge key={skill} variant="secondary">{skill}</Badge>
                      ))}
                    </div>
                    {(!resume.parsed_data?.skills?.length || resume.parsed_data.skills.length === 0) && (
                      <p className="text-muted-foreground text-center py-8">No skills detected</p>
                    )}
                  </TabsContent>

                  <TabsContent value="experience">
                    <div className="space-y-4">
                      {resume.parsed_data?.experience?.map((exp, i) => (
                        <ExperienceCard key={i} experience={exp} />
                      ))}
                    </div>
                    {(!resume.parsed_data?.experience?.length || resume.parsed_data.experience.length === 0) && (
                      <p className="text-muted-foreground text-center py-8">No experience detected</p>
                    )}
                  </TabsContent>

                  <TabsContent value="education">
                    <div className="space-y-4">
                      {resume.parsed_data?.education?.map((edu, i) => (
                        <EducationCard key={i} education={edu} />
                      ))}
                    </div>
                    {(!resume.parsed_data?.education?.length || resume.parsed_data.education.length === 0) && (
                      <p className="text-muted-foreground text-center py-8">No education detected</p>
                    )}
                  </TabsContent>

                  <TabsContent value="projects">
                    <div className="space-y-4">
                      {resume.parsed_data?.projects?.map((proj, i) => (
                        <ProjectCard key={i} project={proj} />
                      ))}
                    </div>
                    {(!resume.parsed_data?.projects?.length || resume.parsed_data.projects.length === 0) && (
                      <p className="text-muted-foreground text-center py-8">No projects detected</p>
                    )}
                  </TabsContent>
                </Tabs>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}

function InfoCard({ icon: Icon, label, value }: { icon: React.ComponentType<{ className?: string }>; label: string; value: string }) {
  return (
    <div className="p-4 rounded-lg bg-muted/50">
      <div className="flex items-center gap-2 mb-1">
        <Icon className="h-4 w-4 text-muted-foreground" />
        <span className="text-sm text-muted-foreground">{label}</span>
      </div>
      <p className="font-medium">{value || "—"}</p>
    </div>
  )
}

function ContactInfo({ icon: Icon, label, value }: { icon: React.ComponentType<{ className?: string }>; label: string; value: string }) {
  return (
    <div className="flex items-center gap-3 p-3 rounded-lg bg-muted/50">
      <Icon className="h-5 w-5 text-muted-foreground" />
      <div>
        <p className="text-xs text-muted-foreground">{label}</p>
        <p className="font-medium text-sm">{value}</p>
      </div>
    </div>
  )
}

function ExperienceCard({ experience }: { experience: ResumeParsedData["experience"][0] }) {
  return (
    <div className="p-4 rounded-lg border">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h4 className="font-medium">{experience.title || "Position"}</h4>
          <p className="text-sm text-muted-foreground">{experience.company || "Company"}</p>
          <p className="text-xs text-muted-foreground">
            {experience.start_date} – {experience.end_date} • {experience.location || "Location not specified"}
          </p>
        </div>
      </div>
      {experience.description?.length && (
        <ul className="mt-3 space-y-1 pl-4">
          {experience.description.map((desc, i) => (
            <li key={i} className="text-sm text-muted-foreground">• {desc}</li>
          ))}
        </ul>
      )}
      {experience.technologies?.length && (
        <div className="mt-3 flex flex-wrap gap-1">
          {experience.technologies.map((tech) => (
            <Badge key={tech} variant="outline" className="text-xs">{tech}</Badge>
          ))}
        </div>
      )}
    </div>
  )
}

function EducationCard({ education }: { education: ResumeParsedData["education"][0] }) {
  return (
    <div className="p-4 rounded-lg border">
      <h4 className="font-medium">{education.degree || "Degree"}</h4>
      <p className="text-sm text-muted-foreground">{education.institution || "Institution"}</p>
      {education.graduation_year && (
        <p className="text-xs text-muted-foreground">Graduated: {education.graduation_year}</p>
      )}
      {education.field_of_study && (
        <p className="text-xs text-muted-foreground">Field: {education.field_of_study}</p>
      )}
    </div>
  )
}

function ProjectCard({ project }: { project: ResumeParsedData["projects"][0] }) {
  return (
    <div className="p-4 rounded-lg border">
      <h4 className="font-medium">{project.name || "Project"}</h4>
      {project.description && <p className="text-sm text-muted-foreground mt-1">{project.description}</p>}
      {project.technologies?.length && (
        <div className="mt-2 flex flex-wrap gap-1">
          {project.technologies.map((tech) => (
            <Badge key={tech} variant="outline" className="text-xs">{tech}</Badge>
          ))}
        </div>
      )}
      {project.url && (
        <a href={project.url} target="_blank" rel="noopener" className="text-sm text-primary mt-2 inline-flex items-center gap-1">
          View Project
        </a>
      )}
    </div>
  )
}

// Missing icon imports
const Mail = ({ className }: { className?: string }) => (
  <svg className={className} fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" /></svg>
)

const Phone = ({ className }: { className?: string }) => (
  <svg className={className} fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" /></svg>
)

const Linkedin = ({ className }: { className?: string }) => (
  <svg className={className} fill="currentColor" viewBox="0 0 24 24"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>
)

const Github = ({ className }: { className?: string }) => (
  <svg className={className} fill="currentColor" viewBox="0 0 24 24"><path d="M12 0C5.374 0 0 5.373 0 12c0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23A11.509 11.509 0 0112 5.803c1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576C20.566 21.797 24 17.3 24 12c0-6.627-5.373-12-12-12z"/></svg>
)