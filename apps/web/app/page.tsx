import Link from 'next/link'

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24">
      <div className="z-10 max-w-5xl w-full items-center justify-between font-mono text-sm">
        <h1 className="text-4xl font-bold mb-8">SongScribe</h1>
        <p className="mb-8">Music Transcription Platform</p>
        
        <div className="flex gap-4">
          <Link
            href="/projects"
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            View Projects
          </Link>
          <Link
            href="/projects/new"
            className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600"
          >
            New Project
          </Link>
        </div>
      </div>
    </main>
  )
}
