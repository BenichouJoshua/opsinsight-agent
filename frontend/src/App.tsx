import { Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { RisksPage } from "./pages/RisksPage";
import { DeliveryDetailPage } from "./pages/DeliveryDetailPage";
import { EscalationsPage } from "./pages/EscalationsPage";
import { AlertsPage } from "./pages/AlertsPage";
import { SuppliersPage } from "./pages/SuppliersPage";
import { AssistantPage } from "./pages/AssistantPage";
import { AgentLogsPage } from "./pages/AgentLogsPage";

function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<RisksPage />} />
        <Route path="deliveries/:deliveryCode" element={<DeliveryDetailPage />} />
        <Route path="escalations" element={<EscalationsPage />} />
        <Route path="alerts" element={<AlertsPage />} />
        <Route path="suppliers" element={<SuppliersPage />} />
        <Route path="assistant" element={<AssistantPage />} />
        <Route path="agent-logs" element={<AgentLogsPage />} />
      </Route>
    </Routes>
  );
}

export default App;
