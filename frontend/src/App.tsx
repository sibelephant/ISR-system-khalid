import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import HomePage from './pages/HomePage'
import SearchPage from './pages/SearchPage'
import PaperDetailPage from './pages/PaperDetailPage'
import EvaluatePage from './pages/EvaluatePage'

export default function App() {
  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/"         element={<HomePage />} />
        <Route path="/search"   element={<SearchPage />} />
        <Route path="/paper/:id" element={<PaperDetailPage />} />
        <Route path="/evaluate" element={<EvaluatePage />} />
        <Route path="*"         element={<NotFound />} />
      </Routes>
    </>
  )
}

function NotFound() {
  return (
    <div className="page">
      <div className="container empty-state">
        <div className="empty-icon">404</div>
        <div className="empty-title">Page not found</div>
        <a href="/" className="btn btn-primary" style={{ marginTop: 20 }}>Go home</a>
      </div>
    </div>
  )
}
