"use client"

import { useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { cn } from "@/lib/utils"
import {
  BarChart3,
  TrendingUp,
  Target,
  Clock,
  Briefcase,
  CheckCircle,
  XCircle,
  AlertCircle,
  Download,
} from "lucide-react"
import { useJobStore } from "@/lib/store"
import { jobsApi } from "@/lib/api"
import { DashboardStats } from "@/types"
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  AreaChart,
  Area,
} from "recharts"
import { toast } from "@/components/ui/use-toast"

const COLORS = ["#3b82f6", "#22c55e", "#a855f7", "#f59e0b", "#ef4444", "#06b6d4"]

export default function AnalyticsPage() {
  const { dashboardStats, setDashboardStats, setLoading } = useJobStore()
  const [timeRange, setTimeRange] = useState("30d")
  const [analyticsData, setAnalyticsData] = useState<any>(null)

  useEffect(() => {
    fetchAnalytics()
  }, [timeRange])

  const fetchAnalytics = async () => {
    setLoading(true)
    try {
      const res = await jobsApi.getDashboard()
      setDashboardStats(res.data)
      // Generate mock analytics data for charts
      setAnalyticsData(generateMockAnalytics(timeRange))
    } catch (error) {
      toast({ title: "Error", description: "Failed to load analytics", variant: "destructive" })
    } finally {
      setLoading(false)
    }
  }

  const stats = dashboardStats

  const summaryCards = [
    {
      name: "Applications Submitted",
      value: stats?.applied || 0,
      change: "+12.5%",
      icon: Briefcase,
      color: "bg-blue-500",
    },
    {
      name: "Interview Rate",
      value: stats?.applied ? `${((stats.interviews || 0) / stats.applied * 100).toFixed(1)}%` : "0%",
      change: "+2.1%",
      icon: Target,
      color: "bg-purple-500",
    },
    {
      name: "Offer Rate",
      value: stats?.applied ? `${((stats.offers || 0) / stats.applied * 100).toFixed(1)}%` : "0%",
      change: "+0.5%",
      icon: CheckCircle,
      color: "bg-green-500",
    },
    {
      name: "Avg Match Score",
      value: `${Math.round((stats?.match_rate || 0) * 100)}%`,
      change: "+5%",
      icon: TrendingUp,
      color: "bg-amber-500",
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Analytics</h1>
          <p className="text-muted-foreground mt-1">
            Track your job search performance and optimize your strategy
          </p>
        </div>
        <Select value={timeRange} onValueChange={setTimeRange}>
          <SelectTrigger className="w-[180px]">
            <SelectValue placeholder="Time Range" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="7d">Last 7 Days</SelectItem>
            <SelectItem value="30d">Last 30 Days</SelectItem>
            <SelectItem value="90d">Last 90 Days</SelectItem>
            <SelectItem value="1y">Last Year</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {summaryCards.map((stat) => (
          <Card key={stat.name} className="card-hover">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">{stat.name}</p>
                  <p className="text-3xl font-bold mt-1">{stat.value}</p>
                  <p className="text-xs font-medium text-green-600 mt-1">{stat.change} vs prev period</p>
                </div>
                <div className={cn("h-12 w-12 rounded-xl flex items-center justify-center", stat.color)}>
                  <stat.icon className="h-6 w-6 text-white" />
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Applications Over Time</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={analyticsData?.timeline || []}>
                  <defs>
                    <linearGradient id="colorApplications" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                  <XAxis dataKey="date" className="text-xs" />
                  <YAxis className="text-xs" />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "hsl(var(--background))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: "8px",
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="applications"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    fillOpacity={1}
                    fill="url(#colorApplications)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Match Score Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analyticsData?.matchDistribution || []} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                  <XAxis type="number" className="text-xs" />
                  <YAxis dataKey="range" type="category" className="text-xs" width={80} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "hsl(var(--background))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: "8px",
                    }}
                  />
                  <Bar dataKey="count" fill="#22c55e" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle>Applications by Portal</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={analyticsData?.portalDistribution || []}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={100}
                    paddingAngle={2}
                    dataKey="value"
                    nameKey="name"
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    labelLine={false}
                  >
                    {analyticsData?.portalDistribution?.map((_: any, index: number) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "hsl(var(--background))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: "8px",
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-4 space-y-2">
              {analyticsData?.portalDistribution?.map((item: any, index: number) => (
                <div key={item.name} className="flex items-center gap-2">
                  <div
                    className="h-3 w-3 rounded"
                    style={{ backgroundColor: COLORS[index % COLORS.length] }}
                  />
                  <span className="text-sm capitalize">{item.name}</span>
                  <span className="text-sm font-medium ml-auto">{item.value}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Application Status Funnel</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {[
                { label: "Applied", value: stats?.applied || 0, color: "#3b82f6" },
                { label: "Under Review", value: Math.floor((stats?.applied || 0) * 0.3), color: "#f59e0b" },
                { label: "Interviews", value: stats?.interviews || 0, color: "#a855f7" },
                { label: "Offers", value: stats?.offers || 0, color: "#22c55e" },
              ].map((stage, index) => (
                <div key={stage.label}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium">{stage.label}</span>
                    <span className="text-sm text-muted-foreground">{stage.value}</span>
                  </div>
                  <div className="h-2 bg-muted rounded-full overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all"
                      style={{
                        width: `${stats?.applied ? (stage.value / stats.applied) * 100 : 0}%`,
                        backgroundColor: stage.color,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Top Performing Keywords</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {analyticsData?.topKeywords?.map((kw: any, index: number) => (
                <div key={kw.keyword} className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <span className={cn("h-6 w-6 rounded-full flex items-center justify-center text-xs font-medium", index < 3 ? "bg-primary/10 text-primary" : "bg-muted text-muted-foreground")}>
                      {index + 1}
                    </span>
                    <span className="font-medium">{kw.keyword}</span>
                  </div>
                  <div className="flex items-center gap-4 text-sm">
                    <span className="text-muted-foreground">{kw.applications} apps</span>
                    <Badge variant="outline" className={cn(getMatchScoreBg(kw.matchRate))}>
                      {Math.round(kw.matchRate * 100)}% match
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Recent Activity</CardTitle>
          <Button variant="outline" size="sm">
            <Download className="h-4 w-4 mr-2" />
            Export Report
          </Button>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {analyticsData?.recentActivity?.map((activity: any, index: number) => (
              <div key={index} className="flex items-center gap-4 p-4 rounded-lg border hover:bg-accent/50 transition-colors">
                <div className={cn("h-10 w-10 rounded-lg flex items-center justify-center", activity.color)}>
                  <activity.icon className="h-5 w-5 text-white" />
                </div>
                <div className="flex-1">
                  <p className="font-medium">{activity.title}</p>
                  <p className="text-sm text-muted-foreground">{activity.description}</p>
                </div>
                <span className="text-sm text-muted-foreground">{activity.time}</span>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

function generateMockAnalytics(timeRange: string) {
  const days = timeRange === "7d" ? 7 : timeRange === "30d" ? 30 : timeRange === "90d" ? 90 : 365
  const timeline = Array.from({ length: days }, (_, i) => ({
    date: new Date(Date.now() - (days - i) * 86400000).toLocaleDateString("en-US", { month: "short", day: "numeric" }),
    applications: Math.floor(Math.random() * 5) + (i % 7 === 0 ? 3 : 0),
  }))

  const matchDistribution = [
    { range: "90-100%", count: Math.floor(Math.random() * 5) + 2 },
    { range: "80-89%", count: Math.floor(Math.random() * 8) + 3 },
    { range: "70-79%", count: Math.floor(Math.random() * 12) + 5 },
    { range: "60-69%", count: Math.floor(Math.random() * 10) + 4 },
    { range: "50-59%", count: Math.floor(Math.random() * 8) + 2 },
    { range: "Below 50%", count: Math.floor(Math.random() * 5) + 1 },
  ].reverse()

  const portalDistribution = [
    { name: "LinkedIn", value: Math.floor(Math.random() * 20) + 10 },
    { name: "Indeed", value: Math.floor(Math.random() * 15) + 5 },
    { name: "Naukri", value: Math.floor(Math.random() * 10) + 3 },
    { name: "Internshala", value: Math.floor(Math.random() * 8) + 2 },
  ]

  const topKeywords = [
    { keyword: "Python", applications: 24, matchRate: 0.82 },
    { keyword: "React", applications: 18, matchRate: 0.78 },
    { keyword: "AWS", applications: 15, matchRate: 0.85 },
    { keyword: "TypeScript", applications: 12, matchRate: 0.75 },
    { keyword: "Kubernetes", applications: 10, matchRate: 0.88 },
    { keyword: "PostgreSQL", applications: 8, matchRate: 0.72 },
    { keyword: "Docker", applications: 7, matchRate: 0.79 },
    { keyword: "GraphQL", applications: 5, matchRate: 0.70 },
  ]

  const recentActivity = [
    { title: "New job match found", description: "Senior Python Developer at TechCorp - 92% match", time: "2 hours ago", icon: Target, color: "bg-green-500" },
    { title: "Application submitted", description: "Applied to Full Stack Engineer at StartupXYZ via LinkedIn", time: "4 hours ago", icon: Briefcase, color: "bg-blue-500" },
    { title: "Interview scheduled", description: "Technical interview with DataFlow Inc on Friday 10 AM", time: "1 day ago", icon: CheckCircle, color: "bg-purple-500" },
    { title: "Search completed", description: "Found 47 new jobs, 12 matched your criteria", time: "2 days ago", icon: BarChart3, color: "bg-amber-500" },
    { title: "Application rejected", description: "Frontend Developer role at CompanyABC - not a fit", time: "3 days ago", icon: XCircle, color: "bg-red-500" },
  ]

  return { timeline, matchDistribution, portalDistribution, topKeywords, recentActivity }
}

import { useState } from "react"
import { getMatchScoreBg } from "@/lib/utils"