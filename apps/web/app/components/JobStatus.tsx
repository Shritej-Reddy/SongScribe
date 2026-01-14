'use client'

import { useEffect, useState } from 'react'

interface Job {
  id: string
  status: string
  progress: number
  error?: string
}

interface JobStatusProps {
  jobId: string
  onComplete?: () => void
}

export default function JobStatus({ jobId, onComplete }: JobStatusProps) {
  const [job, setJob] = useState<Job | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchJob = async () => {
      try {
        const response = await fetch(`http://localhost:8000/api/v1/jobs/${jobId}`)
        if (response.ok) {
          const data = await response.json()
          setJob(data)
          
          if (data.status === 'done' && onComplete) {
            onComplete()
          } else if (data.status === 'failed') {
            // Stop polling on failure
            return
          }
        }
      } catch (error) {
        console.error('Failed to fetch job status:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchJob()
    
    // Poll every 2 seconds if job is still running
    const interval = setInterval(() => {
      if (job?.status === 'running' || job?.status === 'queued') {
        fetchJob()
      }
    }, 2000)

    return () => clearInterval(interval)
  }, [jobId, job?.status, onComplete])

  if (loading) {
    return <div className="text-sm text-gray-500">Loading job status...</div>
  }

  if (!job) {
    return <div className="text-sm text-red-500">Job not found</div>
  }

  const statusColors = {
    queued: 'bg-gray-500',
    running: 'bg-blue-500',
    done: 'bg-green-500',
    failed: 'bg-red-500',
  }

  return (
    <div className="p-4 border rounded">
      <div className="flex items-center justify-between mb-2">
        <span className={`px-2 py-1 rounded text-white text-sm ${statusColors[job.status as keyof typeof statusColors]}`}>
          {job.status}
        </span>
        <span className="text-sm text-gray-600">{job.progress}%</span>
      </div>
      
      {job.status === 'running' && (
        <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
          <div
            className="bg-blue-500 h-2 rounded-full transition-all"
            style={{ width: `${job.progress}%` }}
          />
        </div>
      )}
      
      {job.error && (
        <div className="mt-2 p-2 bg-red-50 border border-red-200 rounded text-sm text-red-700">
          Error: {job.error}
        </div>
      )}
    </div>
  )
}
