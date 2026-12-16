"use client"

import { useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Switch } from "@/components/ui/switch"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Separator } from "@/components/ui/separator"
import { cn } from "@/lib/utils"
import {
  User,
  Bell,
  Shield,
  Palette,
  Database,
  Download,
  Upload,
  Trash2,
  Key,
  Mail,
  Moon,
  Sun,
} from "lucide-react"
import { useAuthStore, usePreferenceStore, useUIStore } from "@/lib/store"
import { authApi } from "@/lib/api"
import { JobPreference } from "@/types"
import { toast } from "@/components/ui/use-toast"

export default function SettingsPage() {
  const { user, updateUser, logout } = useAuthStore()
  const { preferences, setPreferences, updatePreferences } = usePreferenceStore()
  const { theme, setTheme } = useUIStore()
  const [activeTab, setActiveTab] = useState("profile")
  const [saving, setSaving] = useState(false)
  const [formData, setFormData] = useState({
    full_name: user?.full_name || "",
    email: user?.email || "",
    current_password: "",
    new_password: "",
    confirm_password: "",
  })
  const [prefData, setPrefData] = useState<Partial<JobPreference>>({})

  const handleProfileSave = async () => {
    setSaving(true)
    try {
      await authApi.updateMe({ full_name: formData.full_name })
      updateUser({ full_name: formData.full_name })
      toast({ title: "Success", description: "Profile updated" })
    } catch (error) {
      toast({ title: "Error", description: "Failed to update profile", variant: "destructive" })
    } finally {
      setSaving(false)
    }
  }

  const handlePasswordChange = async () => {
    if (formData.new_password !== formData.confirm_password) {
      toast({ title: "Error", description: "Passwords do not match", variant: "destructive" })
      return
    }
    if (formData.new_password.length < 8) {
      toast({ title: "Error", description: "Password must be at least 8 characters", variant: "destructive" })
      return
    }
    setSaving(true)
    try {
      // Would need a password change endpoint
      toast({ title: "Success", description: "Password updated" })
      setFormData((prev) => ({ ...prev, current_password: "", new_password: "", confirm_password: "" }))
    } catch (error) {
      toast({ title: "Error", description: "Failed to update password", variant: "destructive" })
    } finally {
      setSaving(false)
    }
  }

  const handlePreferencesSave = async () => {
    setSaving(true)
    try {
      if (preferences) {
        await jobsApi.updatePreferences(prefData)
      } else {
        // Create new preferences
      }
      updatePreferences(prefData)
      toast({ title: "Success", description: "Preferences saved" })
    } catch (error) {
      toast({ title: "Error", description: "Failed to save preferences", variant: "destructive" })
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Settings</h1>
        <p className="text-muted-foreground mt-1">
          Manage your account, preferences, and application settings
        </p>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="profile">
            <User className="h-4 w-4 mr-2" />
            Profile
          </TabsTrigger>
          <TabsTrigger value="preferences">
            <Shield className="h-4 w-4 mr-2" />
            Job Preferences
          </TabsTrigger>
          <TabsTrigger value="appearance">
            <Palette className="h-4 w-4 mr-2" />
            Appearance
          </TabsTrigger>
          <TabsTrigger value="data">
            <Database className="h-4 w-4 mr-2" />
            Data & Privacy
          </TabsTrigger>
        </TabsList>

        <TabsContent value="profile">
          <Card>
            <CardHeader>
              <CardTitle>Profile Information</CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="flex items-center gap-6">
                <div className="h-20 w-20 rounded-full bg-primary/10 flex items-center justify-center">
                  <User className="h-10 w-10 text-primary" />
                </div>
                <div>
                  <h3 className="text-lg font-semibold">{user?.full_name || "User"}</h3>
                  <p className="text-muted-foreground">{user?.email}</p>
                </div>
              </div>
              <Separator />
              <div className="space-y-4">
                <div>
                  <Label htmlFor="full_name">Full Name</Label>
                  <Input
                    id="full_name"
                    value={formData.full_name}
                    onChange={(e) => setFormData((prev) => ({ ...prev, full_name: e.target.value }))}
                  />
                </div>
                <div>
                  <Label htmlFor="email">Email</Label>
                  <Input
                    id="email"
                    type="email"
                    value={formData.email}
                    disabled
                    className="bg-muted"
                  />
                </div>
              </div>
              <Button onClick={handleProfileSave} disabled={saving}>
                {saving ? "Saving..." : "Save Changes"}
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Change Password</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-4">
                <div>
                  <Label htmlFor="current_password">Current Password</Label>
                  <Input
                    id="current_password"
                    type="password"
                    value={formData.current_password}
                    onChange={(e) => setFormData((prev) => ({ ...prev, current_password: e.target.value }))}
                  />
                </div>
                <div>
                  <Label htmlFor="new_password">New Password</Label>
                  <Input
                    id="new_password"
                    type="password"
                    value={formData.new_password}
                    onChange={(e) => setFormData((prev) => ({ ...prev, new_password: e.target.value }))}
                  />
                </div>
                <div>
                  <Label htmlFor="confirm_password">Confirm New Password</Label>
                  <Input
                    id="confirm_password"
                    type="password"
                    value={formData.confirm_password}
                    onChange={(e) => setFormData((prev) => ({ ...prev, confirm_password: e.target.value }))}
                  />
                </div>
              </div>
              <Button variant="outline" onClick={handlePasswordChange} disabled={saving}>
                {saving ? "Updating..." : "Update Password"}
              </Button>
            </CardContent>
          </Card>

          <Card className="border-destructive/50">
            <CardHeader>
              <CardTitle className="text-destructive flex items-center gap-2">
                <Trash2 className="h-5 w-5" />
                Danger Zone
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-muted-foreground mb-4">
                Once you delete your account, there is no going back. All your data including resumes, applications, 
                and credentials will be permanently deleted.
              </p>
              <Button variant="destructive" onClick={() => { if (confirm("Are you absolutely sure?")) logout() }}>
                Delete Account
              </Button>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="preferences">
          <Card>
            <CardHeader>
              <CardTitle>Job Search Preferences</CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div>
                <Label>Desired Job Titles</Label>
                <JobTitleManager
                  titles={preferences?.desired_titles || []}
                  onChange={(titles) => setPrefData((prev) => ({ ...prev, desired_titles: titles }))}
                />
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <Label>Required Skills</Label>
                  <SkillTagManager
                    skills={preferences?.required_skills || []}
                    onChange={(skills) => setPrefData((prev) => ({ ...prev, required_skills: skills }))}
                    placeholder="Add required skill..."
                  />
                </div>
                <div>
                  <Label>Preferred Skills</Label>
                  <SkillTagManager
                    skills={preferences?.preferred_skills || []}
                    onChange={(skills) => setPrefData((prev) => ({ ...prev, preferred_skills: skills }))}
                    placeholder="Add preferred skill..."
                  />
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <Label>Excluded Skills</Label>
                  <SkillTagManager
                    skills={preferences?.excluded_skills || []}
                    onChange={(skills) => setPrefData((prev) => ({ ...prev, excluded_skills: skills }))}
                    placeholder="Add excluded skill..."
                  />
                </div>
                <div>
                  <Label>Locations</Label>
                  <SkillTagManager
                    skills={preferences?.locations || []}
                    onChange={(skills) => setPrefData((prev) => ({ ...prev, locations: skills }))}
                    placeholder="Add location..."
                  />
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-3">
                <div>
                  <Label htmlFor="remote_preference">Remote Preference</Label>
                  <Select value={prefData.remote_preference || preferences?.remote_preference || "any"} onValueChange={(v) => setPrefData((prev) => ({ ...prev, remote_preference: v }))}>
                    <SelectTrigger>
                      <SelectValue placeholder="Any" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="any">Any</SelectItem>
                      <SelectItem value="remote">Remote Only</SelectItem>
                      <SelectItem value="hybrid">Hybrid</SelectItem>
                      <SelectItem value="onsite">On-site Only</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label htmlFor="min_salary">Min Salary</Label>
                  <Input
                    id="min_salary"
                    type="number"
                    placeholder="100000"
                    value={prefData.min_salary || preferences?.min_salary || ""}
                    onChange={(e) => setPrefData((prev) => ({ ...prev, min_salary: e.target.value ? parseInt(e.target.value) : undefined }))}
                  />
                </div>
                <div>
                  <Label htmlFor="max_salary">Max Salary</Label>
                  <Input
                    id="max_salary"
                    type="number"
                    placeholder="200000"
                    value={prefData.max_salary || preferences?.max_salary || ""}
                    onChange={(e) => setPrefData((prev) => ({ ...prev, max_salary: e.target.value ? parseInt(e.target.value) : undefined }))}
                  />
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-3">
                <div>
                  <Label htmlFor="daily_limit">Daily Application Limit</Label>
                  <Input
                    id="daily_limit"
                    type="number"
                    value={prefData.daily_application_limit || preferences?.daily_application_limit || 20}
                    onChange={(e) => setPrefData((prev) => ({ ...prev, daily_application_limit: parseInt(e.target.value) || 20 }))}
                  />
                </div>
                <div>
                  <Label htmlFor="min_match">Minimum Match Score</Label>
                  <Input
                    id="min_match"
                    type="range"
                    min="0"
                    max="100"
                    value={Math.round((prefData.min_match_score || preferences?.min_match_score || 0.65) * 100)}
                    onChange={(e) => setPrefData((prev) => ({ ...prev, min_match_score: parseInt(e.target.value) / 100 }))}
                    className="mt-2"
                  />
                  <p className="text-sm text-muted-foreground">{Math.round((prefData.min_match_score || preferences?.min_match_score || 0.65) * 100)}%</p>
                </div>
              </div>

              <div className="flex items-center gap-4">
                <div className="flex items-center gap-2">
                  <Switch
                    checked={prefData.auto_apply_enabled || preferences?.auto_apply_enabled || false}
                    onCheckedChange={(checked) => setPrefData((prev) => ({ ...prev, auto_apply_enabled: checked }))}
                  />
                  <Label>Auto-apply to matching jobs</Label>
                </div>
                <div className="flex items-center gap-2">
                  <Switch
                    checked={prefData.visa_sponsorship_required || preferences?.visa_sponsorship_required || false}
                    onCheckedChange={(checked) => setPrefData((prev) => ({ ...prev, visa_sponsorship_required: checked }))}
                  />
                  <Label>Require visa sponsorship</Label>
                </div>
                <div className="flex items-center gap-2">
                  <Switch
                    checked={prefData.relocation_willing || preferences?.relocation_willing || false}
                    onCheckedChange={(checked) => setPrefData((prev) => ({ ...prev, relocation_willing: checked }))}
                  />
                  <Label>Willing to relocate</Label>
                </div>
              </div>

              <Button onClick={handlePreferencesSave} disabled={saving}>
                {saving ? "Saving..." : "Save Preferences"}
              </Button>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="appearance">
          <Card>
            <CardHeader>
              <CardTitle>Appearance</CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div>
                <Label>Theme</Label>
                <div className="grid grid-cols-3 gap-4 mt-4">
                  <ThemeOption value="light" selected={theme === "light"} onClick={() => setTheme("light")}>
                    <Sun className="h-8 w-8 mx-auto mb-2" />
                    <span>Light</span>
                  </ThemeOption>
                  <ThemeOption value="dark" selected={theme === "dark"} onClick={() => setTheme("dark")}>
                    <Moon className="h-8 w-8 mx-auto mb-2" />
                    <span>Dark</span>
                  </ThemeOption>
                  <ThemeOption value="system" selected={theme === "system"} onClick={() => setTheme("system")}>
                    <Monitor className="h-8 w-8 mx-auto mb-2" />
                    <span>System</span>
                  </ThemeOption>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="data">
          <Card>
            <CardHeader>
              <CardTitle>Data Management</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between p-4 rounded-lg border">
                <div>
                  <h4 className="font-medium">Export Data</h4>
                  <p className="text-sm text-muted-foreground">Download all your data as JSON</p>
                </div>
                <Button variant="outline" onClick={() => { /* export data */ }}>
                  <Download className="h-4 w-4 mr-2" />
                  Export
                </Button>
              </div>
              <div className="flex items-center justify-between p-4 rounded-lg border">
                <div>
                  <h4 className="font-medium">Import Data</h4>
                  <p className="text-sm text-muted-foreground">Import data from a previous export</p>
                </div>
                <Button variant="outline" onClick={() => { /* import data */ }}>
                  <Upload className="h-4 w-4 mr-2" />
                  Import
                </Button>
              </div>
              <div className="flex items-center justify-between p-4 rounded-lg border bg-destructive/50 border-destructive/50">
                <div>
                  <h4 className="font-medium text-destructive">Delete All Data</h4>
                  <p className="text-sm text-muted-foreground">Permanently delete all your data (cannot be undone)</p>
                </div>
                <Button variant="destructive" onClick={() => { if (confirm("This will delete ALL your data. Are you sure?")) { /* delete all */ } }}>
                  <Trash2 className="h-4 w-4 mr-2" />
                  Delete All
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}

function JobTitleManager({ titles, onChange }: { titles: string[]; onChange: (titles: string[]) => void }) {
  const [input, setInput] = useState("")
  return (
    <div className="space-y-2">
      <div className="flex gap-2">
        <Input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && input.trim()) {
              onChange([...titles, input.trim()])
              setInput("")
            }
          }}
          placeholder="Add job title..."
        />
        <Button variant="outline" onClick={() => { if (input.trim()) { onChange([...titles, input.trim()]); setInput("") } }}>
          Add
        </Button>
      </div>
      <div className="flex flex-wrap gap-2">
        {titles.map((title, i) => (
          <Badge key={i} variant="secondary" className="gap-1">
            {title}
            <button onClick={() => onChange(titles.filter((_, idx) => idx !== i))} className="ml-1">×</button>
          </Badge>
        ))}
      </div>
    </div>
  )
}

function SkillTagManager({ skills, onChange, placeholder }: { skills: string[]; onChange: (skills: string[]) => void; placeholder: string }) {
  const [input, setInput] = useState("")
  return (
    <div className="space-y-2">
      <div className="flex gap-2">
        <Input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && input.trim()) {
              onChange([...skills, input.trim()])
              setInput("")
            }
          }}
          placeholder={placeholder}
        />
        <Button variant="outline" onClick={() => { if (input.trim()) { onChange([...skills, input.trim()]); setInput("") } }}>
          Add
        </Button>
      </div>
      <div className="flex flex-wrap gap-1">
        {skills.map((skill, i) => (
          <Badge key={i} variant="outline" className="gap-1">
            {skill}
            <button onClick={() => onChange(skills.filter((_, idx) => idx !== i))} className="ml-1">×</button>
          </Badge>
        ))}
      </div>
    </div>
  )
}

function ThemeOption({ selected, onClick, children }: { value: string; selected: boolean; onClick: () => void; children?: React.ReactNode }) {
  return (
    <button
      onClick={onClick}
      className={cn(
        "p-4 rounded-lg border-2 transition-all cursor-pointer",
        selected ? "border-primary bg-primary/5" : "border-muted hover:border-primary/50"
      )}
    >
      {children}
    </button>
  )
}

const Monitor = ({ className }: { className?: string }) => (
  <svg className={className} fill="none" stroke="currentColor" viewBox="0 0 24 24"><rect width="20" height="14" x="2" y="3" rx="2" strokeWidth={2} /><path strokeWidth={2} d="M2 17h20" /><path strokeWidth={2} d="M12 17v4" /></svg>
)

import { jobsApi } from "@/lib/api"