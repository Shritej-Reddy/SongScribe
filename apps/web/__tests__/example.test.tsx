import { render, screen } from '@testing-library/react'
import Home from '../app/page'

describe('Home Page', () => {
  it('renders SongScribe title', () => {
    render(<Home />)
    const heading = screen.getByText('SongScribe')
    expect(heading).toBeInTheDocument()
  })

  it('renders project links', () => {
    render(<Home />)
    const viewProjectsLink = screen.getByText('View Projects')
    const newProjectLink = screen.getByText('New Project')
    
    expect(viewProjectsLink).toBeInTheDocument()
    expect(newProjectLink).toBeInTheDocument()
  })
})
