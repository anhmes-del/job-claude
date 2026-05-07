import { Navigate, Route, Routes } from "react-router-dom";
import { Shell } from "@/components/layout/Shell";
import CompanyPage from "@/pages/CompanyPage";
import DashboardPage from "@/pages/DashboardPage";
import EvidencePage from "@/pages/EvidencePage";
import FitPage from "@/pages/FitPage";
import InterviewPage from "@/pages/InterviewPage";
import JobsPage from "@/pages/JobsPage";
import LoginPage from "@/pages/LoginPage";
import ResumePage from "@/pages/ResumePage";
import SalaryPage from "@/pages/SalaryPage";
import { useAuth } from "@/store/auth";

export default function App() {
  const token = useAuth((s) => s.token);

  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      {!token ? (
        <Route path="*" element={<Navigate to="/login" replace />} />
      ) : (
        <Route element={<Shell />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/evidence" element={<EvidencePage />} />
          <Route path="/jobs" element={<JobsPage />} />
          <Route path="/fit" element={<FitPage />} />
          <Route path="/resume" element={<ResumePage />} />
          <Route path="/interview" element={<InterviewPage />} />
          <Route path="/salary" element={<SalaryPage />} />
          <Route path="/companies" element={<CompanyPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      )}
    </Routes>
  );
}
