import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Scanner from './pages/Scanner';
import Results from './pages/Results';
import AdvancedResults from './pages/AdvancedResults';
import Monitoring from './pages/Monitoring';
import './index.css';

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/scanner" element={<Scanner />} />
          <Route path="/results/:brandName" element={<Results />} />
          <Route path="/advanced-results/:brandName" element={<AdvancedResults />} />
          <Route path="/monitoring/:brandName" element={<Monitoring />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
