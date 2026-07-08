import { useState } from 'react'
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
    min_experience_years: parseInt(data.experience, 10),
    status: 'active'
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
                <td className="p-4"><Badge variant={job.status === 'active' ? 'success' : 'default'}>{job.status}</Badge></td>
                <td className="p-4">{job.min_experience_years} years</td>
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
