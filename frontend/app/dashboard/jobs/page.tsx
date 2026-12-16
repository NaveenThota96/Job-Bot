"use client"

import { useEffect, useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Progress } from "@/components/ui/progress"
import { cn, formatRelativeTime, getStatusColor, getMatchScoreColor, getMatchScoreBg } from "@/lib/utils"
import {
  Briefcase,
  Search,
  Filter,
  Download,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  Eye,
  ExternalLink,
  Target,
} from "lucide-react"
import { useJobStore, useResumeStore } from "@/lib/store"
import { jobsApi } from "@/lib/api"
import { JobApplication, ApplicationStatus, PortalType } from "@/types"
import { toast } from "@/components/ui/use-toast"

const statusOptions: { value: ApplicationStatus; label: string }[] = [
  { value: "applied", label: "Applied" },
  { value: "pending", label: "Pending" },
  { value: "searching", label: "Searching" },
  { value: "found", label: "Found" },
  { value: "matching", label: "Matching" },
  { value: "applying", label: "Applying" },
  { value: "failed", label: "Failed" },
  { value: "rejected", label: "Rejected" },
  { value: "interview", label: "Interview" },
  { value: "offer", label: "Offer" },
]

const portalOptions: { value: PortalType; label: string }[] = [
  { value: "linkedin", label: "LinkedIn" },
  { value: "indeed", label: "Indeed" },
  { value: "naukri", label: "Naukri" },
  { value: "internshala", label: "Internshala" },
  { value: "glassdoor", label: "Glassdoor" },
  { value: "wellfound", label: "Wellfound" },
]

export default function JobsPage() {
  const { applications, setApplications, updateApplication, dashboardStats, setLoading, isLoading } = useJobStore()
  const { resumes } = useResumeStore()
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(20)
  const [filters, setFilters] = useState({ status: "", portal: "", search: "" })
  const [selectedApps, setSelectedApps] = useState<number[]>([])
  const [expandedRow, setExpandedRow] = useState<number | null>(null)

  useEffect(() => {
    fetchApplications()
  }, [])

  const fetchApplications = async () => {
    setLoading(true)
    try {
      const params = {
        limit: pageSize,
        offset: (page - 1) * pageSize,
        status: filters.status || undefined,
        portal: filters.portal || undefined,
      }
      const res = await jobsApi.listApplications(params)
      setApplications(res.data)
    } catch (error) {
      toast({ title: "Error", description: "Failed to load applications", variant: "destructive" })
    } finally {
      setLoading(false)
    }
  }

  const handleFilterChange = (key: string, value: string) => {
    setFilters((prev) => ({ ...prev, [key]: value }))
    setPage(1)
  }

  const handleStatusChange = async (id: number, status: ApplicationStatus) => {
    try {
      await jobsApi.updateApplication(id, { status })
      updateApplication(id, { status })
      toast({ title: "Success", description: `Status updated to ${status}` })
    } catch (error) {
      toast({ title: "Error", description: "Failed to update status", variant: "destructive" })
    }
  }

  const handleBulkAction = async (action: string) => {
    if (selectedApps.length === 0) return
    try {
      await jobsApi.bulkAction({ application_ids: selectedApps, action })
      toast({ title: "Success", description: `${action} applied to ${selectedApps.length} applications` })
      fetchApplications()
      setSelectedApps([])
    } catch (error) {
      toast({ title: "Error", description: "Failed to perform bulk action", variant: "destructive" })
    }
  }

  const filteredApps = applications.filter((app) => {
    if (filters.search) {
      const search = filters.search.toLowerCase()
      const title = app.job_posting?.title?.toLowerCase() || ""
      const company = app.job_posting?.company?.toLowerCase() || ""
      if (!title.includes(search) && !company.includes(search)) return false
    }
    return true
  })

  const totalPages = Math.ceil((dashboardStats?.total_applications || filteredApps.length) / pageSize)

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Applications</h1>
          <p className="text-muted-foreground mt-1">
            Manage and track your job applications across all portals
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" onClick={fetchApplications}>
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
          <Button variant="outline" size="sm">
            <Download className="h-4 w-4 mr-2" />
            Export
          </Button>
        </div>
      </div>

      <Card>
        <CardContent className="p-4">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <Label htmlFor="search" className="sr-only">Search</Label>
              <Input
                id="search"
                placeholder="Search by title or company..."
                value={filters.search}
                onChange={(e) => handleFilterChange("search", e.target.value)}
                className="max-w-xs"
              />
            </div>
            <Select value={filters.status} onValueChange={(v) => handleFilterChange("status", v)}>
              <SelectTrigger className="w-[180px]">
                <SelectValue placeholder="All Statuses" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="">All Statuses</SelectItem>
                {statusOptions.map((opt) => (
                  <SelectItem key={opt.value} value={opt.value}>{opt.label}</SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Select value={filters.portal} onValueChange={(v) => handleFilterChange("portal", v)}>
              <SelectTrigger className="w-[180px]">
                <SelectValue placeholder="All Portals" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="">All Portals</SelectItem>
                {portalOptions.map((opt) => (
                  <SelectItem key={opt.value} value={opt.value}>{opt.label}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      {selectedApps.length > 0 && (
        <Card className="border-yellow-500/50 bg-yellow-50/50 dark:bg-yellow-900/10">
          <CardContent className="p-3 flex items-center justify-between">
            <span className="text-sm font-medium">{selectedApps.length} applications selected</span>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm" onClick={() => handleBulkAction("mark_applied")}>
                Mark Applied
              </Button>
              <Button variant="outline" size="sm" onClick={() => handleBulkAction("mark_interview")}>
                Mark Interview
              </Button>
              <Button variant="destructive" size="sm" onClick={() => handleBulkAction("withdraw")}>
                Withdraw
              </Button>
              <Button variant="ghost" size="sm" onClick={() => setSelectedApps([])}>
                Clear
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardContent className="p-0">
          {isLoading ? (
            <div className="p-8">
              {[...Array(5)].map((_, i) => (
                <div key={i} className="h-16 animate-pulse bg-muted border-b last:border-0" />
              ))}
            </div>
          ) : filteredApps.length === 0 ? (
            <div className="p-12 text-center">
              <Briefcase className="h-16 w-16 mx-auto text-muted-foreground/50 mb-4" />
              <h3 className="text-lg font-medium mb-2">No applications found</h3>
              <p className="text-muted-foreground mb-4">
                {filters.search || filters.status || filters.portal
                  ? "Try adjusting your filters"
                  : "Start a job search to see applications here"}
              </p>
              <Button asChild>
                <a href="/dashboard/search">Start Job Search</a>
              </Button>
            </div>
          ) : (
            <>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="w-12">
                      <input
                        type="checkbox"
                        checked={selectedApps.length === filteredApps.length && filteredApps.length > 0}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setSelectedApps(filteredApps.map((a) => a.id))
                          } else {
                            setSelectedApps([])
                          }
                        }}
                        className="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary"
                      />
                    </TableHead>
                    <TableHead>Position</TableHead>
                    <TableHead>Company</TableHead>
                    <TableHead>Portal</TableHead>
                    <TableHead className="hidden md:table-cell">Match Score</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead className="hidden lg:table-cell">Applied</TableHead>
                    <TableHead className="w-24">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredApps.map((app) => (
                    <TableRow
                      key={app.id}
                      className={cn(
                        selectedApps.includes(app.id) && "bg-primary/5",
                        expandedRow === app.id && "bg-accent/50"
                      )}
                    >
                      <TableCell>
                        <input
                          type="checkbox"
                          checked={selectedApps.includes(app.id)}
                          onChange={(e) => {
                            setSelectedApps((prev) =>
                              e.target.checked
                                ? [...prev, app.id]
                                : prev.filter((id) => id !== app.id)
                            )
                          }}
                          className="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary"
                        />
                      </TableCell>
                      <TableCell className="font-medium cursor-pointer" onClick={() => setExpandedRow(expandedRow === app.id ? null : app.id)}>
                        {app.job_posting?.title || "Unknown"}
                      </TableCell>
                      <TableCell>{app.job_posting?.company || "Unknown"}</TableCell>
                      <TableCell>
                        <Badge variant="secondary" className="capitalize">{app.portal}</Badge>
                      </TableCell>
                      <TableCell className="hidden md:table-cell">
                        {app.match_score !== null ? (
                          <div className="flex items-center gap-2">
                            <Progress
                              value={Math.round((app.match_score || 0) * 100)}
                              className="h-2 w-24"
                              max={100}
                            />
                            <span className={cn("text-xs font-medium", getMatchScoreColor(app.match_score))}>
                              {Math.round((app.match_score || 0) * 100)}%
                            </span>
                          </div>
                        ) : (
                          <span className="text-muted-foreground">—</span>
                        )}
                      </TableCell>
                      <TableCell>
                        <select
                          value={app.status}
                          onChange={(e) => handleStatusChange(app.id, e.target.value as ApplicationStatus)}
                          className={cn(
                            "px-2 py-1 rounded text-xs font-medium border-0 bg-transparent",
                            getStatusColor(app.status)
                          )}
                        >
                          {statusOptions.map((opt) => (
                            <option key={opt.value} value={opt.value}>{opt.label}</option>
                          ))}
                        </select>
                      </TableCell>
                      <TableCell className="hidden lg:table-cell text-sm text-muted-foreground">
                        {app.applied_at ? formatRelativeTime(app.applied_at) : "—"}
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center gap-1">
                          <Button variant="ghost" size="icon" onClick={() => setExpandedRow(expandedRow === app.id ? null : app.id)}>
                            {expandedRow === app.id ? <ChevronLeft className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
                          </Button>
                          {app.job_posting?.url && (
                            <Button variant="ghost" size="icon" asChild>
                              <a href={app.job_posting.url} target="_blank" rel="noopener">
                                <ExternalLink className="h-4 w-4" />
                              </a>
                            </Button>
                          )}
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>

              {expandedRow && (
                <TableRow>
                  <TableCell colSpan={9} className="p-0">
                    <div className="p-6 bg-muted/30 border-t animate-slide-up">
                      <ApplicationDetail app={filteredApps.find((a) => a.id === expandedRow)!} resumes={resumes} />
                    </div>
                  </TableCell>
                </TableRow>
              )}
            </>
          )}

          {!isLoading && filteredApps.length > 0 && totalPages > 1 && (
            <div className="flex items-center justify-between p-4 border-t">
              <span className="text-sm text-muted-foreground">
                Page {page} of {totalPages}
              </span>
              <div className="flex items-center gap-2">
                <Button variant="outline" size="sm" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}>
                  <ChevronLeft className="h-4 w-4" />
                </Button>
                <Button variant="outline" size="sm" onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={page === totalPages}>
                  <ChevronRight className="h-4 w-4" />
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}

function ApplicationDetail({ app, resumes }: { app: JobApplication; resumes: any[] }) {
  const job = app.job_posting
  const matchDetails = app.match_details

  if (!job) return <div>Loading...</div>

  return (
    <div className="grid gap-6 md:grid-cols-3">
      <div className="md:col-span-2 space-y-6">
        <div className="p-4 rounded-lg border">
          <h4 className="font-semibold mb-4">Job Details</h4>
          <dl className="grid gap-3 sm:grid-cols-2 text-sm">
            <div><dt className="text-muted-foreground">Title</dt><dd className="font-medium">{job.title}</dd></div>
            <div><dt className="text-muted-foreground">Company</dt><dd className="font-medium">{job.company}</dd></div>
            <div><dt className="text-muted-foreground">Location</dt><dd>{job.location || "Not specified"}</dd></div>
            <div><dt className="text-muted-foreground">Type</dt><dd>{job.job_type || "Not specified"}</dd></div>
            <div><dt className="text-muted-foreground">Experience</dt><dd>{job.experience_level || "Not specified"}</dd></div>
            <div><dt className="text-muted-foreground">Remote</dt><dd>{job.is_remote ? "Yes" : "No"}</dd></div>
            {job.salary_min && job.salary_max && (
              <div><dt className="text-muted-foreground">Salary</dt><dd>${job.salary_min.toLocaleString()} - ${job.salary_max.toLocaleString()}</dd></div>
            )}
          </dl>
        </div>

        {matchDetails && (
          <div className="p-4 rounded-lg border">
            <h4 className="font-semibold mb-4 flex items-center gap-2">
              <Target className="h-4 w-4" />
              AI Match Analysis
            </h4>
            <div className="space-y-3">
              <div>
                <div className="flex items-center justify-between mb-1">
                  <span>Overall Match</span>
                  <span className={cn("font-medium", getMatchScoreColor(matchDetails.match_score))}>
                    {Math.round((matchDetails.match_score || 0) * 100)}%
                  </span>
                </div>
                <Progress value={Math.round((matchDetails.match_score || 0) * 100)} className="h-2" max={100} />
              </div>
              <div className="grid gap-3 sm:grid-cols-3">
                <MatchIndicator label="Skills" value={matchDetails.experience_match} />
                <MatchIndicator label="Experience" value={matchDetails.experience_match} />
                <MatchIndicator label="Location" value={matchDetails.location_match} />
              </div>
              {matchDetails.match_reasons?.length && (
                <div>
                  <p className="font-medium mb-2">Why this matches:</p>
                  <ul className="space-y-1 pl-4">
                    {matchDetails.match_reasons.map((reason, i) => (
                      <li key={i} className="text-sm text-muted-foreground">• {reason}</li>
                    ))}
                  </ul>
                </div>
              )}
              {matchDetails.skill_gaps?.length && (
                <div>
                  <p className="font-medium mb-2 text-orange-600">Skill Gaps:</p>
                  <div className="flex flex-wrap gap-1">
                    {matchDetails.skill_gaps.map((skill) => (
                      <Badge key={skill} variant="outline" className="text-xs">{skill}</Badge>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {job.description && (
          <div className="p-4 rounded-lg border">
            <h4 className="font-semibold mb-4">Description</h4>
            <p className="text-sm text-muted-foreground whitespace-pre-wrap">{job.description}</p>
          </div>
        )}
      </div>

      <div className="space-y-4">
        <div className="p-4 rounded-lg border">
          <h4 className="font-semibold mb-4">Application Info</h4>
          <dl className="space-y-3 text-sm">
            <div><dt className="text-muted-foreground">Status</dt><dd><Badge variant="outline" className={getStatusColor(app.status)}>{app.status}</Badge></dd></div>
            <div><dt className="text-muted-foreground">Applied</dt><dd>{app.applied_at ? formatRelativeTime(app.applied_at) : "Not applied"}</dd></div>
            <div><dt className="text-muted-foreground">Portal</dt><dd className="capitalize">{app.portal}</dd></div>
            {app.interview_date && <div><dt className="text-muted-foreground">Interview</dt><dd>{formatRelativeTime(app.interview_date)}</dd></div>}
            {app.notes && <div><dt className="text-muted-foreground">Notes</dt><dd>{app.notes}</dd></div>}
          </dl>
        </div>

        <div className="p-4 rounded-lg border">
          <h4 className="font-semibold mb-4">Actions</h4>
          <div className="space-y-2">
            <Button variant="outline" className="w-full justify-start" asChild>
              <a href={job.url} target="_blank" rel="noopener">
                <ExternalLink className="h-4 w-4 mr-2" /> View Job Posting
              </a>
            </Button>
            {resumes.length > 0 && (
              <Button variant="outline" className="w-full justify-start">
                Re-apply with Different Resume
              </Button>
            )}
            {app.status === "failed" && (
              <Button variant="default" className="w-full justify-start">
                Retry Application
              </Button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

function MatchIndicator({ label, value }: { label: string; value: boolean }) {
  return (
    <div className="flex items-center gap-2 p-2 rounded bg-muted/50">
      <span className={cn("h-2 w-2 rounded-full", value ? "bg-green-500" : "bg-red-500")} />
      <span className="text-sm">{label}: {value ? "✓" : "✗"}</span>
    </div>
  )
}