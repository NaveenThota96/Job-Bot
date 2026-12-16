"use client"

import { useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { formatRelativeTime, getStatusColor, getMatchScoreColor, getMatchScoreBg, cn } from "@/lib/utils"
import {
  Briefcase,
  CheckCircle,
  Clock,
  XCircle,
  TrendingUp,
  Target,
  ArrowUpRight,
  Download,
  RefreshCw,
} from "lucide-react"
import { useJobStore, useResumeStore, useAuthStore } from "@/lib/store"
import { jobsApi } from "@/lib/api"
import { DashboardStats, JobApplication } from "@/types"

export default function DashboardPage() {
  const { setDashboardStats, setApplications, setLoading: setJobLoading } = useJobStore()
  const { primaryResume, setLoading: setResumeLoading } = useResumeStore()
  const { isAuthenticated } = useAuthStore()

  useEffect(() => {
    if (!isAuthenticated) return
    fetchDashboardData()
  }, [isAuthenticated])

  const fetchDashboardData = async () => {
    setJobLoading(true)
    setResumeLoading(true)
    try {
      const [statsRes, appsRes] = await Promise.all([
        jobsApi.getDashboard(),
        jobsApi.listApplications({ limit: 10 }),
      ])
      setDashboardStats(statsRes.data)
      setApplications(appsRes.data)
    } catch (error) {
      console.error("Failed to fetch dashboard data:", error)
    } finally {
      setJobLoading(false)
      setResumeLoading(false)
    }
  }

  const stats = useJobStore((state) => state.dashboardStats)
  const applications = useJobStore((state) => state.applications)
  const isLoading = useJobStore((state) => state.isLoading)

  const statCards = [
    {
      name: "Total Applications",
      value: stats?.total_applications || 0,
      icon: Briefcase,
      color: "text-blue-600 bg-blue-100 dark:bg-blue-900/30",
      trend: "+12%",
      trendUp: true,
    },
    {
      name: "Applied",
      value: stats?.applied || 0,
      icon: CheckCircle,
      color: "text-green-600 bg-green-100 dark:bg-green-900/30",
      trend: "+8%",
      trendUp: true,
    },
    {
      name: "Interviews",
      value: stats?.interviews || 0,
      icon: Target,
      color: "text-purple-600 bg-purple-100 dark:bg-purple-900/30",
      trend: "+2",
      trendUp: true,
    },
    {
      name: "Offers",
      value: stats?.offers || 0,
      icon: TrendingUp,
      color: "text-amber-600 bg-amber-100 dark:bg-amber-900/30",
      trend: "+1",
      trendUp: true,
    },
  ]

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
          <p className="text-muted-foreground mt-1">
            Overview of your job application automation
          </p>
        </div>
        <Button onClick={fetchDashboardData} variant="outline" size="sm">
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh
        </Button>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {statCards.map((stat) => (
          <Card key={stat.name} className="card-hover">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">{stat.name}</p>
                  <p className="text-3xl font-bold mt-1">{stat.value}</p>
                  <p className={cn("text-xs font-medium mt-1 flex items-center gap-1", stat.trendUp ? "text-green-600" : "text-red-600")}>
                    <ArrowUpRight className="h-3 w-3" />
                    {stat.trend} vs last month
                  </p>
                </div>
                <div className={cn("h-12 w-12 rounded-xl flex items-center justify-center", stat.color)}>
                  <stat.icon className="h-6 w-6" />
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-7">
        <Card className="lg:col-span-4 card-hover">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              Recent Applications
              <Button variant="ghost" size="sm" asChild>
                <a href="/dashboard/jobs">View all</a>
              </Button>
            </CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <div className="space-y-4">
                {[...Array(5)].map((_, i) => (
                  <div key={i} className="h-12 animate-pulse bg-muted rounded" />
                ))}
              </div>
            ) : applications.length === 0 ? (
              <div className="text-center py-8">
                <Briefcase className="h-12 w-12 mx-auto text-muted-foreground/50 mb-4" />
                <h3 className="font-medium text-lg mb-1">No applications yet</h3>
                <p className="text-muted-foreground mb-4">Start your job search to see applications here</p>
                <Button asChild>
                  <a href="/dashboard/search">Start Job Search</a>
                </Button>
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="w-[40%]">Position</TableHead>
                    <TableHead>Company</TableHead>
                    <TableHead className="hidden md:table-cell">Match</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead className="text-right">Applied</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {applications.slice(0, 10).map((app) => (
                    <TableRow key={app.id} className="hover:bg-accent/50 cursor-pointer">
                      <TableCell className="font-medium">{app.job_posting?.title || "Unknown"}</TableCell>
                      <TableCell>{app.job_posting?.company || "Unknown"}</TableCell>
                      <TableCell className="hidden md:table-cell">
                        {app.match_score !== null && (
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
                        )}
                      </TableCell>
                      <TableCell>
                        <Badge variant="outline" className={getStatusColor(app.status)}>
                          {app.status.charAt(0).toUpperCase() + app.status.slice(1)}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-right text-sm text-muted-foreground">
                        {app.applied_at ? formatRelativeTime(app.applied_at) : "—"}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>

        <Card className="lg:col-span-3 card-hover">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              Quick Stats
              <Badge variant="secondary" className={cn("text-xs", getMatchScoreBg(stats?.match_rate || 0))}>
                Avg Match: {Math.round((stats?.match_rate || 0) * 100)}%
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 rounded-lg bg-muted/50">
                <p className="text-sm text-muted-foreground">This Week</p>
                <p className="text-2xl font-bold">{stats?.applications_this_week || 0}</p>
              </div>
              <div className="p-4 rounded-lg bg-muted/50">
                <p className="text-sm text-muted-foreground">This Month</p>
                <p className="text-2xl font-bold">{stats?.applications_this_month || 0}</p>
              </div>
            </div>

            {stats?.top_portals && stats.top_portals.length > 0 && (
              <div>
                <h4 className="text-sm font-medium mb-3">Top Portals</h4>
                <div className="space-y-2">
                  {stats.top_portals.slice(0, 5).map((portal) => (
                    <div key={portal.portal} className="flex items-center justify-between">
                      <span className="text-sm capitalize">{portal.portal}</span>
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-medium">{portal.count} apps</span>
                        <Progress
                          value={Math.round(portal.avg_match * 100)}
                          className="h-1.5 w-20"
                          max={100}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="pt-4 border-t">
              <h4 className="text-sm font-medium mb-3">Application Funnel</h4>
              <div className="space-y-2">
                {[
                  { label: "Applied", value: stats?.applied || 0, color: "bg-blue-500" },
                  { label: "Interviews", value: stats?.interviews || 0, color: "bg-purple-500" },
                  { label: "Offers", value: stats?.offers || 0, color: "bg-amber-500" },
                ].map((stage) => (
                  <div key={stage.label} className="flex items-center gap-3">
                    <span className="text-sm text-muted-foreground w-24">{stage.label}</span>
                    <div className="flex-1 h-2 bg-muted rounded-full overflow-hidden">
                      <div
                        className={cn("h-full rounded-full transition-all", stage.color)}
                        style={{ width: `${stats?.applied ? (stage.value / stats.applied) * 100 : 0}%` }}
                      />
                    </div>
                    <span className="text-sm font-medium w-12 text-right">{stage.value}</span>
                  </div>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {!primaryResume && (
        <Card className="border-primary/50 bg-primary/5">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="h-12 w-12 rounded-xl bg-primary/10 flex items-center justify-center">
                  <Download className="h-6 w-6 text-primary" />
                </div>
                <div>
                  <h3 className="font-semibold">No resume uploaded</h3>
                  <p className="text-sm text-muted-foreground">
                    Upload your resume to enable AI-powered job matching and automated applications
                  </p>
                </div>
              </div>
              <Button asChild>
                <a href="/dashboard/resume">Upload Resume</a>
              </Button>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}