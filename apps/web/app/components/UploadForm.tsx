'use client'

import { useState } from 'react'

interface UploadFormProps {
  projectId: string
  onUploadComplete?: () => void
}

export default function UploadForm({ projectId, onUploadComplete }: UploadFormProps) {
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState<string | null>(null)

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    setUploading(true)
    setError(null)
    setProgress(0)

    try {
      // Get presigned URL
      const uploadResponse = await fetch(
        `http://localhost:8000/api/v1/projects/${projectId}/upload`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            filename: file.name,
            content_type: file.type,
          }),
        }
      )

      if (!uploadResponse.ok) {
        throw new Error('Failed to get upload URL')
      }

      const { upload_url, asset_id } = await uploadResponse.json()

      // Upload file directly to S3
      const xhr = new XMLHttpRequest()
      
      xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable) {
          setProgress((e.loaded / e.total) * 100)
        }
      })

      await new Promise((resolve, reject) => {
        xhr.addEventListener('load', () => {
          if (xhr.status === 200) {
            resolve(undefined)
          } else {
            reject(new Error('Upload failed'))
          }
        })
        xhr.addEventListener('error', reject)
        xhr.open('PUT', upload_url)
        xhr.setRequestHeader('Content-Type', file.type)
        xhr.send(file)
      })

      setProgress(100)
      if (onUploadComplete) {
        onUploadComplete()
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="p-4 border rounded">
      <h3 className="font-medium mb-4">Upload Audio File</h3>
      
      <input
        type="file"
        accept="audio/*"
        onChange={handleFileUpload}
        disabled={uploading}
        className="mb-4"
      />

      {uploading && (
        <div className="mb-2">
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-500 h-2 rounded-full transition-all"
              style={{ width: `${progress}%` }}
            />
          </div>
          <p className="text-sm text-gray-600 mt-1">{Math.round(progress)}%</p>
        </div>
      )}

      {error && (
        <div className="p-2 bg-red-50 border border-red-200 rounded text-sm text-red-700">
          {error}
        </div>
      )}
    </div>
  )
}
