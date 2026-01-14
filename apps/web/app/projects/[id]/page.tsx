'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import AudioPlayer from '@/app/components/AudioPlayer'
import NotationViewer from '@/app/components/NotationViewer'

interface Transcription {
  id: string
  midi_asset_id: string
  musicxml_asset_id: string
  meta: any
}

interface Track {
  id: string
  name: string
  confidence?: number
  stem_asset_id?: string
  transcription?: Transcription
}

interface ProjectDetail {
  id: string
  title: string
  created_at: string
  tracks: Track[]
  assets: any[]
  jobs: any[]
}

export default function ProjectDetailPage() {
  const params = useParams()
  const projectId = params.id as string
  const [project, setProject] = useState<ProjectDetail | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (projectId) {
      fetchProject()
    }
  }, [projectId])

  const fetchProject = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/projects/${projectId}`)
      if (response.ok) {
        const data = await response.json()
        setProject(data)
      }
    } catch (error) {
      console.error('Failed to fetch project:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="p-8">Loading project...</div>
  }

  if (!project) {
    return <div className="p-8">Project not found</div>
  }

  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">{project.title}</h1>

      <div className="space-y-6">
        <section>
          <h2 className="text-2xl font-semibold mb-4">Jobs</h2>
          {project.jobs.length === 0 ? (
            <p className="text-gray-500">No jobs yet</p>
          ) : (
            <div className="space-y-2">
              {project.jobs.map((job) => (
                <div key={job.id} className="p-4 border rounded">
                  <div className="flex justify-between items-center">
                    <span className="font-medium">Status: {job.status}</span>
                    <span>Progress: {job.progress}%</span>
                  </div>
                  {job.error && (
                    <p className="text-red-500 text-sm mt-2">Error: {job.error}</p>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>

        <section>
          <h2 className="text-2xl font-semibold mb-4">Tracks</h2>
          {project.tracks.length === 0 ? (
            <p className="text-gray-500">No tracks yet</p>
          ) : (
            <div className="space-y-4">
              {project.tracks.map((track) => {
                const stemAsset = project.assets.find(a => a.id === track.stem_asset_id)
                return (
                  <div key={track.id}>
                    <div className="p-4 border rounded mb-2">
                      <h3 className="font-medium mb-1">{track.name}</h3>
                      {track.confidence && (
                        <p className="text-sm text-gray-500">
                          Confidence: {(track.confidence * 100).toFixed(1)}%
                        </p>
                      )}
                    </div>
                    {stemAsset && (
                      <AudioPlayer
                        url={`http://localhost:8000/api/v1/assets/${stemAsset.id}/download`}
                        title={track.name}
                      />
                    )}
                    {track.transcription && (
                      <div className="mt-4">
                        <h4 className="font-medium mb-2">Transcription</h4>
                        {project.assets.find(a => a.id === track.transcription.midi_asset_id) && (
                          <a
                            href={`http://localhost:8000/api/v1/assets/${track.transcription.midi_asset_id}/download`}
                            download
                            className="text-blue-500 hover:underline mr-4"
                          >
                            Download MIDI
                          </a>
                        )}
                        {project.assets.find(a => a.id === track.transcription.musicxml_asset_id) && (
                          <NotationViewer
                            musicxmlUrl={`http://localhost:8000/api/v1/assets/${track.transcription.musicxml_asset_id}/download`}
                          />
                        )}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}
