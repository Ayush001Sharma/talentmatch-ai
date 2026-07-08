import { useState } from 'react'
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
                  <td className="p-4">
                    {r.candidate.full_name}
                  </td>
                  <td className="p-4 font-medium text-primary">
                    {(r.composite_score * 100).toFixed(1)}%
                  </td>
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
              <h3 className="text-4xl font-bold text-primary">{(selectedResult.composite_score * 100).toFixed(1)}%</h3>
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
