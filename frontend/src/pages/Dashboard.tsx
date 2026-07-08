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
