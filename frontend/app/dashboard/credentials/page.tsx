"use client"

import { useEffect, useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Switch } from "@/components/ui/switch"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from "@/components/ui/dialog"
import { cn } from "@/lib/utils"
import {
  Key,
  CheckCircle,
  XCircle,
  Loader2,
  Eye,
  EyeOff,
  TestTube,
  Trash2,
  Edit,
  Plus,
  Shield,
  AlertCircle,
} from "lucide-react"
import { useCredentialStore, useAuthStore } from "@/lib/store"
import { credentialsApi } from "@/lib/api"
import { PortalCredential, PortalType } from "@/types"
import { toast } from "@/components/ui/use-toast"

const portalOptions: { value: PortalType; label: string; icon: string }[] = [
  { value: "linkedin", label: "LinkedIn", icon: "in" },
  { value: "indeed", label: "Indeed", icon: "in" },
  { value: "naukri", label: "Naukri", icon: "N" },
  { value: "internshala", label: "Internshala", icon: "I" },
  { value: "glassdoor", label: "Glassdoor", icon: "G" },
  { value: "wellfound", label: "Wellfound", icon: "WF" },
]

const portalColors: Record<PortalType, string> = {
  linkedin: "bg-blue-600",
  indeed: "bg-indigo-600",
  naukri: "bg-orange-600",
  internshala: "bg-purple-600",
  glassdoor: "bg-green-600",
  wellfound: "bg-pink-600",
}

export default function CredentialsPage() {
  const { credentials, setCredentials, addCredential, updateCredential, removeCredential } = useCredentialStore()
  const { isAuthenticated } = useAuthStore()
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingCredential, setEditingCredential] = useState<PortalCredential | null>(null)
  const [formData, setFormData] = useState({ portal: "", email: "", password: "" })
  const [testing, setTesting] = useState<string | null>(null)
  const [showPassword, setShowPassword] = useState<string | null>(null)

  useEffect(() => {
    if (isAuthenticated) fetchCredentials()
  }, [isAuthenticated])

  const fetchCredentials = async () => {
    try {
      const res = await credentialsApi.list()
      setCredentials(res.data)
    } catch (error) {
      toast({ title: "Error", description: "Failed to load credentials", variant: "destructive" })
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      if (editingCredential) {
        await credentialsApi.update(editingCredential.id, { password: formData.password, is_active: true })
        updateCredential(editingCredential.id, { password_encrypted: "updated", is_active: true })
      } else {
        const res = await credentialsApi.create({
          portal: formData.portal as PortalType,
          email: formData.email,
          password: formData.password,
        })
        addCredential(res.data)
      }
      toast({ title: "Success", description: editingCredential ? "Credential updated" : "Credential added" })
      setDialogOpen(false)
      resetForm()
    } catch (error) {
      toast({ title: "Error", description: "Failed to save credential", variant: "destructive" })
    }
  }

  const handleTest = async (credential: PortalCredential) => {
    setTesting(credential.portal)
    try {
      const res = await credentialsApi.test(credential.id)
      if (res.data.success) {
        toast({ title: "Success", description: "Login test passed!" })
        updateCredential(credential.id, { last_login: new Date().toISOString(), login_error: null })
      } else {
        toast({ title: "Failed", description: "Login test failed", variant: "destructive" })
        updateCredential(credential.id, { login_error: "Login test failed" })
      }
    } catch (error) {
      toast({ title: "Error", description: "Test failed", variant: "destructive" })
    } finally {
      setTesting(null)
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm("Are you sure you want to delete this credential?")) return
    try {
      await credentialsApi.delete(id)
      removeCredential(id)
      toast({ title: "Success", description: "Credential deleted" })
    } catch (error) {
      toast({ title: "Error", description: "Failed to delete credential", variant: "destructive" })
    }
  }

  const handleEdit = (credential: PortalCredential) => {
    setEditingCredential(credential)
    setFormData({ portal: credential.portal, email: credential.email, password: "" })
    setDialogOpen(true)
  }

  const handleAddNew = () => {
    setEditingCredential(null)
    resetForm()
    setDialogOpen(true)
  }

  const resetForm = () => {
    setFormData({ portal: "", email: "", password: "" })
    setEditingCredential(null)
  }

  const configuredPortals = credentials.map((c) => c.portal)
  const availablePortals = portalOptions.filter((p) => !configuredPortals.includes(p.value))

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Portal Credentials</h1>
          <p className="text-muted-foreground mt-1">
            Manage your job portal login credentials for automated applications
          </p>
        </div>
        <Button onClick={handleAddNew}>
          <Plus className="h-4 w-4 mr-2" />
          Add Credential
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Security Notice</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-start gap-3 p-4 rounded-lg bg-muted/50">
            <Shield className="h-5 w-5 text-primary mt-0.5 shrink-0" />
            <div>
              <p className="font-medium">Your credentials are encrypted and stored securely</p>
              <p className="text-sm text-muted-foreground mt-1">
                Passwords are encrypted using AES-256 encryption before storage. We never store plain-text passwords.
                Credentials are only used for automated job applications through our secure browser automation.
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {portalOptions.map((portal) => {
          const credential = credentials.find((c) => c.portal === portal.value)
          return (
            <Card key={portal.value} className={cn("card-hover", credential && "border-l-4", credential && portalColors[portal.value])}>
              <CardContent className="p-6">
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-4">
                    <div className={cn("h-12 w-12 rounded-xl flex items-center justify-center text-white font-bold", portalColors[portal.value])}>
                      {portal.icon}
                    </div>
                    <div>
                      <h3 className="font-semibold">{portal.label}</h3>
                      <p className="text-sm text-muted-foreground">{credential ? credential.email : "Not configured"}</p>
                    </div>
                  </div>
                  {credential && (
                    <Badge variant={credential.is_active ? "success" : "destructive"} className="gap-1">
                      {credential.is_active ? (
                        <>
                          <CheckCircle className="h-3 w-3" />
                          Active
                        </>
                      ) : (
                        <>
                          <XCircle className="h-3 w-3" />
                          Inactive
                        </>
                      )}
                    </Badge>
                  )}
                </div>

                {credential && (
                  <div className="mt-4 space-y-3">
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-muted-foreground">Last tested</span>
                      <span>{credential.last_login ? new Date(credential.last_login).toLocaleDateString() : "Never"}</span>
                    </div>
                    {credential.login_error && (
                      <div className="flex items-center gap-2 text-sm text-red-600 dark:text-red-400">
                        <AlertCircle className="h-4 w-4" />
                        <span>{credential.login_error}</span>
                      </div>
                    )}
                    <div className="flex items-center gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        className="flex-1"
                        onClick={() => handleTest(credential)}
                        disabled={testing === credential.portal}
                      >
                        {testing === credential.portal ? (
                          <>
                            <Loader2 className="h-4 w-4 animate-spin mr-2" />
                            Testing...
                          </>
                        ) : (
                          <>
                            <TestTube className="h-4 w-4 mr-2" />
                            Test Login
                          </>
                        )}
                      </Button>
                      <Button variant="ghost" size="sm" onClick={() => handleEdit(credential)}>
                        <Edit className="h-4 w-4" />
                      </Button>
                      <Button variant="ghost" size="sm" onClick={() => handleDelete(credential.id)} className="text-red-600 hover:text-red-700">
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                )}

                {!credential && (
                  <div className="mt-4">
                    <Button variant="outline" className="w-full" onClick={handleAddNew}>
                      <Plus className="h-4 w-4 mr-2" />
                      Configure {portal.label}
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>
          )
        })}
      </div>

      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>{editingCredential ? "Edit Credential" : "Add New Credential"}</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit}>
            <div className="space-y-4 py-4">
              <div>
                <Label htmlFor="portal">Portal</Label>
                <Select
                  value={formData.portal}
                  onValueChange={(v) => setFormData((prev) => ({ ...prev, portal: v }))}
                  disabled={!!editingCredential}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select portal" />
                  </SelectTrigger>
                  <SelectContent>
                    {availablePortals.map((portal) => (
                      <SelectItem key={portal.value} value={portal.value}>{portal.label}</SelectItem>
                    ))}
                    {editingCredential && (
                      <SelectItem key={editingCredential.portal} value={editingCredential.portal}>
                        {editingCredential.portal} (current)
                      </SelectItem>
                    )}
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label htmlFor="email">Email</Label>
                <Input
                  id="email"
                  type="email"
                  placeholder="your@email.com"
                  value={formData.email}
                  onChange={(e) => setFormData((prev) => ({ ...prev, email: e.target.value }))}
                  disabled={!!editingCredential}
                />
              </div>
              <div>
                <Label htmlFor="password">Password</Label>
                <div className="relative">
                  <Input
                    id="password"
                    type={showPassword === "form" ? "text" : "password"}
                    placeholder={editingCredential ? "Leave blank to keep current" : "Enter password"}
                    value={formData.password}
                    onChange={(e) => setFormData((prev) => ({ ...prev, password: e.target.value }))}
                  />
                  <Button
                    type="button"
                    variant="ghost"
                    size="icon"
                    className="absolute right-2 top-2.5 h-8 w-8"
                    onClick={() => setShowPassword(showPassword === "form" ? null : "form")}
                  >
                    {showPassword === "form" ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </Button>
                </div>
                {editingCredential && (
                  <p className="text-xs text-muted-foreground mt-1">Leave blank to keep current password</p>
                )}
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => { setDialogOpen(false); resetForm() }}>
                Cancel
              </Button>
              <Button type="submit" disabled={!formData.portal || !formData.email || (!editingCredential && !formData.password)}>
                {editingCredential ? "Update" : "Add Credential"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}