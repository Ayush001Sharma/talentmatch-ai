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
      return apiClient.post('/candidates/upload', formData, {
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
            <h3 className="font-bold text-lg">
  {candidate.full_name || 'Unknown'}
</h3>

<p className="text-sm text-muted-foreground mb-4">
  {candidate.email || 'No email'}
</p>

<p className="text-sm">
  <span className="font-semibold">Exp:</span>
  {candidate.total_experience_years || 0} years
</p>

<div className="mt-4 flex flex-wrap gap-1">
  {candidate.extracted_skills?.slice(0,5).map((s:string)=>
    <Badge key={s}>{s}</Badge>
  )}

  {(candidate.extracted_skills?.length || 0) > 5 &&
    <Badge>
      +{candidate.extracted_skills.length - 5}
    </Badge>
  }
</div>
          </div>
        ))}
      </div>
    </div>
  )
}
