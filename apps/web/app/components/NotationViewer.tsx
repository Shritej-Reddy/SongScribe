'use client'

import { useEffect, useRef } from 'react'

interface NotationViewerProps {
  musicxmlUrl: string
}

export default function NotationViewer({ musicxmlUrl }: NotationViewerProps) {
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    // Load OpenSheetMusicDisplay
    // For MVP, we'll use a simple iframe or fetch and display
    // In production, integrate OpenSheetMusicDisplay library
    
    if (containerRef.current && musicxmlUrl) {
      // Placeholder: Fetch and display MusicXML
      // In production, use OpenSheetMusicDisplay
      fetch(musicxmlUrl)
        .then(res => res.text())
        .then(xml => {
          if (containerRef.current) {
            containerRef.current.innerHTML = `
              <div class="p-4 border rounded">
                <p class="text-sm text-gray-600 mb-2">MusicXML loaded</p>
                <pre class="text-xs overflow-auto max-h-96">${xml.substring(0, 1000)}...</pre>
                <p class="text-sm mt-2">
                  <a href="${musicxmlUrl}" download class="text-blue-500 hover:underline">
                    Download MusicXML
                  </a>
                </p>
              </div>
            `
          }
        })
        .catch(err => {
          if (containerRef.current) {
            containerRef.current.innerHTML = `
              <div class="p-4 border rounded text-red-500">
                Error loading notation: ${err.message}
              </div>
            `
          }
        })
    }
  }, [musicxmlUrl])

  return <div ref={containerRef} className="notation-viewer" />
}
