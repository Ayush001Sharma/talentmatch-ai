import { useState } from 'react'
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
      name: "TalentMatch Screening",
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
