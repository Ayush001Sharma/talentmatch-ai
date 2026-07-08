import os
import textwrap

files = {
    "frontend/src/components/ui/Button.tsx": """
import React from 'react'

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'danger'
}

export const Button: React.FC<ButtonProps> = ({ variant = 'primary', className, ...props }) => {
  const base = "px-4 py-2 rounded-md font-medium transition-colors focus:outline-none"
  const variants = {
    primary: "bg-primary text-primary-foreground hover:bg-primary/90",
    secondary: "bg-secondary text-secondary-foreground hover:bg-secondary/80",
    danger: "bg-destructive text-destructive-foreground hover:bg-destructive/90"
  }
  return (
    <button className={`${base} ${variants[variant]} ${className || ''}`} {...props} />
  )
}
""",
    "frontend/src/components/ui/Badge.tsx": """
import React from 'react'

export const Badge: React.FC<{ children: React.ReactNode, variant?: 'success'|'warning'|'danger'|'default' }> = ({ children, variant = 'default' }) => {
  const variants = {
    success: 'bg-success/10 text-success border border-success/20',
    warning: 'bg-warning/10 text-warning border border-warning/20',
    danger: 'bg-destructive/10 text-destructive border border-destructive/20',
    default: 'bg-secondary text-secondary-foreground border border-border'
  }
  return <span className={`px-2 py-1 rounded-full text-xs font-semibold ${variants[variant]}`}>{children}</span>
}
""",
    "frontend/src/pages/Dashboard.tsx": """
import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { apiClient } from '../api/client'
import { BriefcaseIcon, UsersIcon, DocumentCheckIcon } from '@heroicons/react/24/outline'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export default function Dashboard() {
  const { data: jobs } = useQuery({ queryKey: ['jobs'], queryFn: () => apiClient.get('/jobs').then(r => r.data) })
  const { data: candidates } = useQuery({ queryKey: ['candidates'], queryFn: () => apiClient.get('/candidates').then(r => r.data) })
  const { data: screenings } = useQuery({ queryKey: ['screenings'], queryFn: () => apiClient.get('/screenings').then(r => r.data) })

  const chartData = [
    { name: 'Jobs', count: jobs?.items?.length || 0 },
    { name: 'Candidates', count: candidates?.items?.length || 0 },
    { name: 'Screenings', count: screenings?.items?.length || 0 },
  ]

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Dashboard</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-card p-6 rounded-lg border border-border shadow-sm flex items-center space-x-4">
          <div className="p-3 bg-primary/10 rounded-full text-primary"><BriefcaseIcon className="w-8 h-8" /></div>
          <div><p className="text-sm text-muted-foreground">Total Jobs</p><h2 className="text-2xl font-bold">{jobs?.items?.length || 0}</h2></div>
        </div>
        <div className="bg-card p-6 rounded-lg border border-border shadow-sm flex items-center space-x-4">
          <div className="p-3 bg-success/10 rounded-full text-success"><UsersIcon className="w-8 h-8" /></div>
          <div><p className="text-sm text-muted-foreground">Total Candidates</p><h2 className="text-2xl font-bold">{candidates?.items?.length || 0}</h2></div>
        </div>
        <div className="bg-card p-6 rounded-lg border border-border shadow-sm flex items-center space-x-4">
          <div className="p-3 bg-warning/10 rounded-full text-warning"><DocumentCheckIcon className="w-8 h-8" /></div>
          <div><p className="text-sm text-muted-foreground">Screenings</p><h2 className="text-2xl font-bold">{screenings?.items?.length || 0}</h2></div>
        </div>
      </div>

      <div className="bg-card p-6 rounded-lg border border-border shadow-sm h-80">
        <h3 className="text-lg font-semibold mb-4">Overview</h3>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="count" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
""",
    "frontend/src/pages/Jobs.tsx": """
import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../api/client'
import { Button } from '../components/ui/Button'
import { Badge } from '../components/ui/Badge'
import { PlusIcon } from '@heroicons/react/24/outline'
import { useForm } from 'react-hook-form'

export default function Jobs() {
  const queryClient = useQueryClient()
  const { data } = useQuery({ queryKey: ['jobs'], queryFn: () => apiClient.get('/jobs').then(r => r.data) })
  const [isCreating, setIsCreating] = useState(false)
  const { register, handleSubmit, reset } = useForm()

  const createMutation = useMutation({
    mutationFn: (newJob: any) => apiClient.post('/jobs', newJob),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['jobs'] })
      setIsCreating(false)
      reset()
    }
  })

  const onSubmit = (data: any) => {
    createMutation.mutate({
      title: data.title,
      description: data.description,
      required_skills: data.skills.split(',').map((s: string) => s.trim()),
      min_years_experience: parseInt(data.experience, 10),
      status: 'open'
    })
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold">Jobs</h1>
        <Button onClick={() => setIsCreating(true)} className="flex items-center"><PlusIcon className="w-5 h-5 mr-2" /> Create Job</Button>
      </div>

      {isCreating && (
        <form onSubmit={handleSubmit(onSubmit)} className="bg-card p-6 rounded-lg border border-border shadow-sm space-y-4">
          <h2 className="text-xl font-bold">New Job</h2>
          <input {...register('title')} placeholder="Job Title" className="w-full p-2 border border-border rounded bg-background focus:ring-primary focus:border-primary" required />
          <textarea {...register('description')} placeholder="Description" className="w-full p-2 border border-border rounded bg-background" required />
          <input {...register('skills')} placeholder="Required Skills (comma separated)" className="w-full p-2 border border-border rounded bg-background" required />
          <input {...register('experience')} type="number" placeholder="Min Experience (years)" className="w-full p-2 border border-border rounded bg-background" required />
          <div className="flex space-x-2">
            <Button type="submit">Save</Button>
            <Button type="button" variant="secondary" onClick={() => setIsCreating(false)}>Cancel</Button>
          </div>
        </form>
      )}

      <div className="bg-card rounded-lg border border-border overflow-hidden">
        <table className="w-full text-left">
          <thead className="bg-secondary/50">
            <tr>
              <th className="p-4 font-semibold">Title</th>
              <th className="p-4 font-semibold">Status</th>
              <th className="p-4 font-semibold">Experience</th>
              <th className="p-4 font-semibold">Skills</th>
            </tr>
          </thead>
          <tbody>
            {data?.items?.map((job: any) => (
              <tr key={job.id} className="border-t border-border">
                <td className="p-4 font-medium">{job.title}</td>
                <td className="p-4"><Badge variant={job.status === 'open' ? 'success' : 'default'}>{job.status}</Badge></td>
                <td className="p-4">{job.min_years_experience} years</td>
                <td className="p-4">
                  <div className="flex flex-wrap gap-1">
                    {job.required_skills.map((s: string) => <Badge key={s}>{s}</Badge>)}
                  </div>
                </td>
              </tr>
            ))}
            {!data?.items?.length && (
              <tr><td colSpan={4} className="p-4 text-center text-muted-foreground">No jobs found.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
""",
    "frontend/src/pages/Candidates.tsx": """
import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../api/client'
import { Badge } from '../components/ui/Badge'
import { DocumentTextIcon } from '@heroicons/react/24/outline'

export default function Candidates() {
  const queryClient = useQueryClient()
  const { data } = useQuery({ queryKey: ['candidates'], queryFn: () => apiClient.get('/candidates').then(r => r.data) })
  const [uploading, setUploading] = useState(false)

  const uploadMutation = useMutation({
    mutationFn: (file: File) => {
      const formData = new FormData()
      formData.append('file', file)
      return apiClient.post('/candidates', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidates'] })
    },
    onSettled: () => setUploading(false)
  })

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setUploading(true)
    const file = e.dataTransfer.files[0]
    if (file) uploadMutation.mutate(file)
    else setUploading(false)
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Candidates</h1>
      
      <div 
        onDragOver={e => e.preventDefault()} 
        onDrop={handleDrop}
        className="border-2 border-dashed border-primary/50 bg-primary/5 rounded-lg p-12 text-center transition-colors hover:bg-primary/10 cursor-pointer"
      >
        <DocumentTextIcon className="w-12 h-12 mx-auto text-primary mb-4" />
        <h3 className="text-lg font-semibold">Drag & Drop Resume</h3>
        <p className="text-muted-foreground mt-2">Supports PDF and DOCX</p>
        <div className="mt-4">
          <input type="file" id="resume" className="hidden" onChange={e => {
            if (e.target.files?.[0]) {
              setUploading(true)
              uploadMutation.mutate(e.target.files[0])
            }
          }} />
          <label htmlFor="resume" className="bg-primary text-primary-foreground px-4 py-2 rounded cursor-pointer hover:bg-primary/90 transition-colors">
            {uploading ? 'Uploading...' : 'Browse File'}
          </label>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {data?.items?.map((candidate: any) => (
          <div key={candidate.id} className="bg-card p-6 rounded-lg border border-border shadow-sm hover:shadow-md transition-shadow">
            <h3 className="font-bold text-lg">{candidate.name || 'Unknown'}</h3>
            <p className="text-sm text-muted-foreground mb-4">{candidate.email || 'No email'}</p>
            <p className="text-sm"><span className="font-semibold">Exp:</span> {candidate.total_years_experience || 0} years</p>
            <div className="mt-4 flex flex-wrap gap-1">
              {candidate.skills?.slice(0, 5).map((s: string) => <Badge key={s}>{s}</Badge>)}
              {(candidate.skills?.length || 0) > 5 && <Badge>+{(candidate.skills.length - 5)}</Badge>}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
""",
    "frontend/src/pages/Screenings.tsx": """
import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../api/client'
import { Button } from '../components/ui/Button'
import { Badge } from '../components/ui/Badge'
import { useNavigate } from 'react-router-dom'

export default function Screenings() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { data: jobs } = useQuery({ queryKey: ['jobs'], queryFn: () => apiClient.get('/jobs').then(r => r.data) })
  const { data: candidates } = useQuery({ queryKey: ['candidates'], queryFn: () => apiClient.get('/candidates').then(r => r.data) })
  
  // Polling for screenings
  const { data: screenings } = useQuery({ 
    queryKey: ['screenings'], 
    queryFn: () => apiClient.get('/screenings').then(r => r.data),
    refetchInterval: (query) => {
        const hasPending = query.state.data?.items?.some((s: any) => s.status === 'pending' || s.status === 'in_progress')
        return hasPending ? 3000 : false
    }
  })

  const [selectedJob, setSelectedJob] = useState('')
  const [selectedCandidates, setSelectedCandidates] = useState<string[]>([])

  const createMutation = useMutation({
    mutationFn: () => apiClient.post('/screenings', {
      job_id: selectedJob,
      candidate_ids: selectedCandidates
    }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['screenings'] })
      setSelectedJob('')
      setSelectedCandidates([])
    }
  })

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Screenings</h1>

      <div className="bg-card p-6 rounded-lg border border-border shadow-sm space-y-4">
        <h2 className="text-xl font-bold">New Screening</h2>
        <select className="w-full p-2 border border-border rounded bg-background" value={selectedJob} onChange={e => setSelectedJob(e.target.value)}>
          <option value="">Select a Job</option>
          {jobs?.items?.map((j: any) => <option key={j.id} value={j.id}>{j.title}</option>)}
        </select>
        
        <div className="border border-border rounded p-4 h-48 overflow-y-auto bg-background/50">
          <p className="text-sm font-semibold mb-2">Select Candidates</p>
          {candidates?.items?.map((c: any) => (
            <label key={c.id} className="flex items-center space-x-2 p-2 hover:bg-secondary rounded cursor-pointer">
              <input type="checkbox" checked={selectedCandidates.includes(c.id)} onChange={(e) => {
                if (e.target.checked) setSelectedCandidates([...selectedCandidates, c.id])
                else setSelectedCandidates(selectedCandidates.filter(id => id !== c.id))
              }} className="rounded border-border text-primary focus:ring-primary" />
              <span>{c.name || c.email} ({c.total_years_experience} yoe)</span>
            </label>
          ))}
        </div>

        <Button 
          disabled={!selectedJob || selectedCandidates.length === 0 || createMutation.isPending} 
          onClick={() => createMutation.mutate()}
        >
          {createMutation.isPending ? 'Starting...' : 'Start Screening'}
        </Button>
      </div>

      <div className="bg-card rounded-lg border border-border overflow-hidden">
        <table className="w-full text-left">
          <thead className="bg-secondary/50">
            <tr>
              <th className="p-4 font-semibold">Job ID</th>
              <th className="p-4 font-semibold">Candidates</th>
              <th className="p-4 font-semibold">Status</th>
              <th className="p-4 font-semibold">Actions</th>
            </tr>
          </thead>
          <tbody>
            {screenings?.items?.map((s: any) => (
              <tr key={s.id} className="border-t border-border">
                <td className="p-4">{s.job_id}</td>
                <td className="p-4">{s.candidate_ids?.length || s.total_candidates || 0}</td>
                <td className="p-4">
                  <Badge variant={s.status === 'completed' ? 'success' : s.status === 'failed' ? 'danger' : 'warning'}>
                    {s.status}
                  </Badge>
                </td>
                <td className="p-4">
                  {s.status === 'completed' && (
                     <Button variant="secondary" onClick={() => navigate('/results?screening_id=' + s.id)}>View Results</Button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
""",
    "frontend/src/pages/Results.tsx": """
import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { apiClient } from '../api/client'
import { useSearchParams } from 'react-router-dom'
import { Badge } from '../components/ui/Badge'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { XMarkIcon } from '@heroicons/react/24/outline'

export default function Results() {
  const [searchParams] = useSearchParams()
  const screeningId = searchParams.get('screening_id')
  
  const { data: screenings } = useQuery({ 
      queryKey: ['screenings'], 
      queryFn: () => apiClient.get('/screenings').then(r => r.data) 
  })
  
  const targetId = screeningId || (screenings?.items?.length ? screenings.items[0].id : null)

  const { data, isLoading } = useQuery({ 
    queryKey: ['results', targetId], 
    queryFn: () => apiClient.get(`/screenings/${targetId}/results`).then(r => r.data),
    enabled: !!targetId
  })

  const [selectedResult, setSelectedResult] = useState<any>(null)

  if (!targetId) return <div className="p-6 text-muted-foreground">Please run a screening first.</div>
  if (isLoading) return <div className="p-6">Loading results...</div>
  if (!data?.items?.length) return <div className="p-6 text-muted-foreground">No results found.</div>

  return (
    <div className="flex h-[calc(100vh-8rem)] relative">
      <div className="flex-1 overflow-auto pr-6">
        <h1 className="text-3xl font-bold mb-6">Screening Results</h1>
        <div className="bg-card rounded-lg border border-border overflow-hidden">
          <table className="w-full text-left">
            <thead className="bg-secondary/50">
              <tr>
                <th className="p-4 font-semibold">Rank</th>
                <th className="p-4 font-semibold">Candidate ID</th>
                <th className="p-4 font-semibold">Score</th>
                <th className="p-4 font-semibold">Recommendation</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((r: any) => (
                <tr key={r.candidate_id} className="border-t border-border hover:bg-secondary/50 cursor-pointer transition-colors" onClick={() => setSelectedResult(r)}>
                  <td className="p-4 font-bold">{r.rank}</td>
                  <td className="p-4 font-mono text-sm">{r.candidate_id}</td>
                  <td className="p-4 font-medium text-primary">{(r.score * 100).toFixed(1)}%</td>
                  <td className="p-4">
                    <Badge variant={r.recommendation === 'strong_yes' ? 'success' : r.recommendation === 'yes' ? 'success' : r.recommendation === 'maybe' ? 'warning' : 'danger'}>
                      {r.recommendation.replace('_', ' ').toUpperCase()}
                    </Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      
      {/* Side drawer for details */}
      {selectedResult && (
        <div className="w-96 bg-card border border-border shadow-lg rounded-lg flex flex-col overflow-hidden absolute right-0 top-0 bottom-0 z-10 animate-in slide-in-from-right-8 duration-300">
          <div className="p-4 border-b border-border flex justify-between items-center bg-secondary/30">
            <h2 className="font-bold text-lg">Detailed Breakdown</h2>
            <button onClick={() => setSelectedResult(null)} className="p-1 rounded hover:bg-secondary/50 text-muted-foreground"><XMarkIcon className="w-5 h-5"/></button>
          </div>
          <div className="p-4 overflow-auto flex-1 space-y-6">
            <div>
              <p className="text-sm text-muted-foreground">Overall Score</p>
              <h3 className="text-4xl font-bold text-primary">{(selectedResult.score * 100).toFixed(1)}%</h3>
            </div>

            <div className="h-48 mt-4 -ml-4">
               <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={[
                      { name: 'Semantic', score: selectedResult.score_breakdown.semantic_score * 100 },
                      { name: 'Keyword', score: selectedResult.score_breakdown.keyword_score * 100 },
                      { name: 'Experience', score: selectedResult.score_breakdown.experience_score * 100 }
                  ]}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--border))" />
                      <XAxis dataKey="name" tick={{fill: 'hsl(var(--muted-foreground))', fontSize: 12}} />
                      <YAxis domain={[0, 100]} tick={{fill: 'hsl(var(--muted-foreground))', fontSize: 12}} />
                      <Tooltip cursor={{fill: 'hsl(var(--secondary))'}} contentStyle={{backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', borderRadius: '8px'}} />
                      <Bar dataKey="score" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} />
                  </BarChart>
               </ResponsiveContainer>
            </div>

            <div>
              <h4 className="font-semibold mb-2">Matched Skills</h4>
              <div className="flex flex-wrap gap-1">
                {selectedResult.matched_skills.map((s: string) => <Badge variant="success" key={s}>{s}</Badge>)}
              </div>
            </div>
            
            <div>
              <h4 className="font-semibold mb-2">Missing Skills</h4>
              <div className="flex flex-wrap gap-1">
                {selectedResult.missing_skills.map((s: string) => <Badge variant="danger" key={s}>{s}</Badge>)}
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-1">Explanation</h4>
              <p className="text-sm text-muted-foreground bg-secondary/20 p-3 rounded-md border border-border leading-relaxed">{selectedResult.explanation}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
"""
}

for path, content in files.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content.strip() + "\\n")
