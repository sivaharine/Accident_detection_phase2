import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Sidebar from "./components/Sidebar";

// OLD PAGES (DO NOT TOUCH)
import Dashboard from "./pages/Dashboard";
import AccidentFrames from "./pages/AccidentFrames";
import AccidentVideos from "./pages/AccidentVideos";
import DataAnalysis from "./pages/DataAnalysis";
import FileUpload from "./pages/TestPage";

// PHASE-2 PAGES ✅
import RiskDashboard from "./pages/RiskDashboard";
import RiskUpload from "./pages/RiskUpload";   // ✅ THIS WAS MISSING

function App() {
  return (
    <Router>
      <div className="flex h-screen bg-gray-100">
        <Sidebar />
        <div className="flex-1 overflow-auto">
          <Routes>
            <Route path="/" element={<FileUpload />} />
            <Route path="/home" element={<Dashboard />} />
            <Route path="/accident-frames" element={<AccidentFrames />} />
            <Route path="/accident-videos" element={<AccidentVideos />} />
            <Route path="/data-analysis" element={<DataAnalysis />} />

            {/* PHASE-2 */}
            <Route path="/risk-upload" element={<RiskUpload />} />
            <Route path="/risk-dashboard" element={<RiskDashboard />} />
          </Routes>
        </div>
      </div>
    </Router>
  );
}

export default App;
