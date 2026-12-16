"use client"

import { useEffect, useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Switch } from "@/components/ui/switch"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Progress } from "@/components/ui/progress"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { cn, getMatchScoreColor, getMatchScoreBg } from "@/lib/utils"
import {
  Search,
  Upload,
  Key,
  Filter,
  RefreshCw,
  Play,
  Pause,
  Square as Stop,
  Target,
  Briefcase,
  MapPin,
  DollarSign,
  Clock,
  ChevronDown,
  ChevronUp,
  ExternalLink,
  Brain,
} from "lucide-react"
import { useJobStore, useResumeStore, usePreferenceStore } from "@/lib/store"
import { jobsApi } from "@/lib/api"
import { SearchCriteria, SearchSession, JobPosting, PortalType, Resume } from "@/types"
import { toast } from "@/components/ui/use-toast"

const portalOptions: { value: PortalType; label: string }[] = [
  { value: "linkedin", label: "LinkedIn" },
  { value: "indeed", label: "Indeed" },
  { value: "naukri", label: "Naukri" },
  { value: "internshala", label: "Internshala" },
  { value: "glassdoor", label: "Glassdoor" },
  { value: "wellfound", label: "Wellfound" },
]

const experienceOptions = [
  { value: "entry", label: "Entry Level (0-1 years)" },
  { value: "junior", label: "Junior (1-3 years)" },
  { value: "mid", label: "Mid Level (3-5 years)" },
  { value: "senior", label: "Senior (5-8 years)" },
  { value: "lead", label: "Lead/Principal (8+ years)" },
]

const jobTypeOptions = [
  { value: "full-time", label: "Full-time" },
  { value: "part-time", label: "Part-time" },
  { value: "contract", label: "Contract" },
  { value: "internship", label: "Internship" },
]

const remoteOptions = [
  { value: "any", label: "Any" },
  { value: "remote", label: "Remote Only" },
  { value: "hybrid", label: "Hybrid" },
  { value: "onsite", label: "On-site" },
]

export default function SearchPage() {
  const { currentSearch, setCurrentSearch, setLoading, isLoading, matchResults, setMatchResult } = useJobStore()
  const { resumes, primaryResume } = useResumeStore()
  const { preferences } = usePreferenceStore()
  const [criteria, setCriteria] = useState<SearchCriteria>({
    keywords: "",
    location: "",
    remote: "any",
    experience: "mid",
    job_type: "full-time",
    salary_min: undefined,
    portal: [],
  })
  const [searchName, setSearchName] = useState("")
  const [isSearching, setIsSearching] = useState(false)
  const [searchProgress, setSearchProgress] = useState(0)
  const [foundJobs, setFoundJobs] = useState<JobPosting[]>([])
  const [showAdvanced, setShowAdvanced] = useState(false)
  const [activeTab, setActiveTab] = useState("new")

  useEffect(() => {
    if (primaryResume?.parsed_data?.skills) {
      setCriteria((prev) => ({
        ...prev,
        keywords: primaryResume.parsed_data!.skills!.slice(0, 8).join(", "),
      }))
    }
    if (preferences?.locations?.[0]) {
      setCriteria((prev) => ({ ...prev, location: preferences.locations![0] }))
    }
    if (preferences?.remote_preference) {
      setCriteria((prev) => ({ ...prev, remote: preferences.remote_preference }))
    }
  }, [primaryResume, preferences])

  useEffect(() => {
    fetchSearchHistory()
  }, [])

  const fetchSearchHistory = async () => {
    try {
      const res = await jobsApi.getSearchHistory()
      // Store in job store if needed
    } catch (error) {
      console.error("Failed to fetch search history:", error)
    }
  }

  const handleStartSearch = async () => {
    if (!primaryResume) {
      toast({ title: "Error", description: "Please set a primary resume first", variant: "destructive" })
      return
    }
    if (!criteria.keywords?.trim()) {
      toast({ title: "Error", description: "Please enter search keywords", variant: "destructive" })
      return
    }

    setIsSearching(true)
    setSearchProgress(0)
    setFoundJobs([])

    try {
      const res = await jobsApi.startSearch({
        name: searchName || `Search ${new Date().toLocaleString()}`,
        criteria,
      })
      setCurrentSearch(res.data)
      
      // Simulate progress updates
      const progressInterval = setInterval(() => {
        setSearchProgress((p) => Math.min(90, p + 10))
      }, 2000)

      // Poll for completion
      const pollInterval = setInterval(async () => {
        try {
          const historyRes = await jobsApi.getSearchHistory()
          const latest = historyRes.data[0]
          if (latest && latest.status === "completed") {
            clearInterval(progressInterval)
            clearInterval(pollInterval)
            setSearchProgress(100)
            setIsSearching(false)
            setCurrentSearch(latest)
            toast({ 
              title: "Search Complete", 
              description: `Found ${latest.jobs_found} jobs, matched ${latest.jobs_matched}, applied to ${latest.jobs_applied}` 
            })
            fetchSearchHistory()
          }
        } catch (error) {
          console.error("Poll error:", error)
        }
      }, 5000)

    } catch (error) {
      setIsSearching(false)
      setSearchProgress(0)
      toast({ title: "Error", description: "Failed to start search", variant: "destructive" })
    }
  }

  const handleMatchJob = async (jobId: number) => {
    if (!primaryResume) return
    try {
      const res = await jobsApi.matchJob(jobId, primaryResume.id)
      setMatchResult(jobId, res.data)
    } catch (error) {
      toast({ title: "Error", description: "Failed to calculate match", variant: "destructive" })
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Job Search</h1>
          <p className="text-muted-foreground mt-1">
            Configure and launch AI-powered job searches across multiple portals
          </p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>Search Configuration</CardTitle>
              <Button variant="outline" size="sm" onClick={() => setShowAdvanced(!showAdvanced)}>
                {showAdvanced ? <ChevronUp className="h-4 w-4 mr-1" /> : <ChevronDown className="h-4 w-4 mr-1" />}
                Advanced
              </Button>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-4">
                <div>
                  <Label htmlFor="search-name">Search Name (optional)</Label>
                  <Input
                    id="search-name"
                    placeholder="e.g., Senior Python Developer Search"
                    value={searchName}
                    onChange={(e) => setSearchName(e.target.value)}
                  />
                </div>

                <div>
                  <Label htmlFor="keywords">Keywords *</Label>
                  <Input
                    id="keywords"
                    placeholder="e.g., Python, React, AWS, Kubernetes"
                    value={criteria.keywords}
                    onChange={(e) => setCriteria((prev) => ({ ...prev, keywords: e.target.value }))}
                  />
                  <p className="text-xs text-muted-foreground mt-1">
                    Comma-separated skills, technologies, or job titles
                  </p>
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  <div>
                    <Label htmlFor="location">Location</Label>
                    <Input
                      id="location"
                      placeholder="e.g., San Francisco, CA"
                      value={criteria.location}
                      onChange={(e) => setCriteria((prev) => ({ ...prev, location: e.target.value }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="remote">Remote Preference</Label>
                    <Select value={criteria.remote} onValueChange={(v) => setCriteria((prev) => ({ ...prev, remote: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Any" />
                      </SelectTrigger>
                      <SelectContent>
                        {remoteOptions.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>{opt.label}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="grid gap-4 sm:grid-cols-3">
                  <div>
                    <Label htmlFor="experience">Experience Level</Label>
                    <Select value={criteria.experience} onValueChange={(v) => setCriteria((prev) => ({ ...prev, experience: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Mid Level" />
                      </SelectTrigger>
                      <SelectContent>
                        {experienceOptions.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>{opt.label}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  <div>
                    <Label htmlFor="job_type">Job Type</Label>
                    <Select value={criteria.job_type} onValueChange={(v) => setCriteria((prev) => ({ ...prev, job_type: v }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Full-time" />
                      </SelectTrigger>
                      <SelectContent>
                        {jobTypeOptions.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>{opt.label}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  <div>
                    <Label htmlFor="salary_min">Min Salary (annual)</Label>
                    <Input
                      id="salary_min"
                      type="number"
                      placeholder="100000"
                      value={criteria.salary_min || ""}
                      onChange={(e) => setCriteria((prev) => ({ ...prev, salary_min: e.target.value ? parseInt(e.target.value) : undefined }))}
                    />
                  </div>
                </div>

                {showAdvanced && (
                  <div className="border-t pt-6 space-y-4">
                    <div>
                      <Label>Portals to Search</Label>
                      <div className="flex flex-wrap gap-2 mt-2">
                        {portalOptions.map((portal) => (
                          <label key={portal.value} className="inline-flex items-center gap-2 cursor-pointer">
                            <input
                              type="checkbox"
                              checked={criteria.portal?.includes(portal.value) || false}
                              onChange={(e) => setCriteria((prev) => ({
                                ...prev,
                                portal: e.target.checked
                                  ? [...(prev.portal || []), portal.value]
                                  : (prev.portal || []).filter((p) => p !== portal.value)
                              }))}
                              className="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary"
                            />
                            <span className="capitalize">{portal.label}</span>
                          </label>
                        ))}
                      </div>
                    </div>

                    <div>
                      <Label>Auto-apply to matches above threshold</Label>
                      <Switch
                        checked={preferences?.auto_apply_enabled || false}
                        onCheckedChange={(checked) => {
                          // Update preferences
                        }}
                      />
                    </div>

                    <div>
                      <Label>Minimum Match Score: {Math.round((preferences?.min_match_score || 0.65) * 100)}%</Label>
                      <input
                        type="range"
                        min="0"
                        max="100"
                        value={Math.round((preferences?.min_match_score || 0.65) * 100)}
                        onChange={(e) => {
                          // Update preferences
                        }}
                        className="w-full"
                      />
                    </div>
                  </div>
                )}
              </div>

              <div className="flex items-center justify-between pt-4 border-t">
                <div className="flex items-center gap-4">
                  <Button
                    size="lg"
                    onClick={handleStartSearch}
                    disabled={isSearching || !primaryResume || !criteria.keywords?.trim()}
                    className="min-w-[200px]"
                  >
                    {isSearching ? (
                      <>
                        <div className="h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent mr-2" />
                        Searching...
                      </>
                    ) : (
                      <>
                        <Play className="h-4 w-4 mr-2" />
                        Start Search
                      </>
                    )}
                  </Button>
                  {isSearching && (
                    <Button variant="outline" size="lg" onClick={() => { /* stop search */ }}>
                      <Stop className="h-4 w-4 mr-2" />
                      Stop
                    </Button>
                  )}
                </div>
                {isSearching && (
                  <div className="w-48">
                    <Progress value={searchProgress} className="h-2" max={100} />
                    <p className="text-xs text-muted-foreground text-right mt-1">{searchProgress}%</p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {currentSearch && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  Current Search: {currentSearch.name}
                  <Badge variant="secondary" className="capitalize">{currentSearch.status}</Badge>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid gap-4 md:grid-cols-4 mb-6">
                  <StatBox label="Jobs Found" value={currentSearch.jobs_found} icon={Briefcase} color="blue" />
                  <StatBox label="Matched" value={currentSearch.jobs_matched} icon={Target} color="green" />
                  <StatBox label="Applied" value={currentSearch.jobs_applied} icon={Play} color="purple" />
                  <StatBox label="Duration" value={`${Math.round((new Date(currentSearch.completed_at || new Date()).getTime() - new Date(currentSearch.started_at).getTime()) / 60000)}m`} icon={Clock} color="orange" />
                </div>

                {foundJobs.length > 0 && (
                  <div>
                    <h4 className="font-medium mb-4">Top Matches</h4>
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Position</TableHead>
                          <TableHead>Company</TableHead>
                          <TableHead>Location</TableHead>
                          <TableHead>Match</TableHead>
                          <TableHead>Actions</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {foundJobs.slice(0, 10).map((job) => {
                          const match = matchResults[job.id]
                          return (
                            <TableRow key={job.id}>
                              <TableCell className="font-medium">{job.title}</TableCell>
                              <TableCell>{job.company}</TableCell>
                              <TableCell>{job.location}</TableCell>
                              <TableCell>
                                {match ? (
                                  <div className="flex items-center gap-2">
                                    <Progress value={Math.round(match.match_score * 100)} className="h-2 w-24" max={100} />
                                    <span className={cn("text-xs font-medium", getMatchScoreColor(match.match_score))}>
                                      {Math.round(match.match_score * 100)}%
                                    </span>
                                  </div>
                                ) : (
                                  <Button variant="ghost" size="sm" onClick={() => handleMatchJob(job.id)}>
                                    <Brain className="h-3 w-3 mr-1" /> Match
                                  </Button>
                                )}
                              </TableCell>
                              <TableCell>
                                <Button variant="ghost" size="icon" asChild>
                                  <a href={job.url} target="_blank" rel="noopener">
                                    <ExternalLink className="h-4 w-4" />
                                  </a>
                                </Button>
                              </TableCell>
                            </TableRow>
                          )
                        })}
                      </TableBody>
                    </Table>
                  </div>
                )}
              </CardContent>
            </Card>
          )}
        </div>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Brain className="h-5 w-5" />
                Smart Suggestions
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {primaryResume?.parsed_data?.skills && (
                <div>
                  <p className="text-sm text-muted-foreground mb-2">Based on your resume skills:</p>
                  <div className="flex flex-wrap gap-1">
                    {primaryResume.parsed_data.skills.slice(0, 10).map((skill) => (
                      <Badge key={skill} variant="outline" className="text-xs cursor-pointer hover:bg-accent">
                        {skill}
                      </Badge>
                    ))}
                  </div>
                </div>
              )}

              {preferences?.desired_titles?.length && (
                <div>
                  <p className="text-sm text-muted-foreground mb-2">Your target roles:</p>
                  <div className="space-y-1">
                    {preferences.desired_titles.slice(0, 5).map((title) => (
                      <Badge key={title} variant="secondary" className="w-full justify-start text-xs">
                        {title}
                      </Badge>
                    ))}
                  </div>
                </div>
              )}

              <div className="p-4 rounded-lg bg-muted/50">
                <p className="text-sm font-medium mb-2">Quick Actions</p>
                <div className="space-y-2">
                  <Button variant="outline" className="w-full justify-start" asChild>
                    <a href="/dashboard/resume">
                      <Upload className="h-4 w-4 mr-2" /> Upload Resume
                    </a>
                  </Button>
                  <Button variant="outline" className="w-full justify-start" asChild>
                    <a href="/dashboard/jobs">
                      <Briefcase className="h-4 w-4 mr-2" /> View Applications
                    </a>
                  </Button>
                  <Button variant="outline" className="w-full justify-start" asChild>
                    <a href="/dashboard/credentials">
                      <Key className="h-4 w-4 mr-2" /> Add Portal Credentials
                    </a>
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Search History</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                <p className="text-sm text-muted-foreground text-center py-4">
                  Search history will appear here after you run searches
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}

function StatBox({ label, value, icon: Icon, color }: { label: string; value: number | string; icon: React.ComponentType<{ className?: string }>; color: string }) {
  const colors = {
    blue: "text-blue-600 bg-blue-100 dark:bg-blue-900/30",
    green: "text-green-600 bg-green-100 dark:bg-green-900/30",
    purple: "text-purple-600 bg-purple-100 dark:bg-purple-900/30",
    orange: "text-orange-600 bg-orange-100 dark:bg-orange-900/30",
  }
  return (
    <div className="p-4 rounded-lg border">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-muted-foreground">{label}</p>
          <p className="text-2xl font-bold">{value}</p>
        </div>
        <div className={cn("h-10 w-10 rounded-lg flex items-center justify-center", colors[color as keyof typeof colors] || colors.blue)}>
          <Icon className="h-5 w-5" />
        </div>
      </div>
    </div>
  )
}