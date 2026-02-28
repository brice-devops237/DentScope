import { Navigate, Route, BrowserRouter as Router, Routes } from "react-router-dom";
import { AppLayout, ProtectedRoute } from "./components/layout";
import {
  ActesList,
  AdminPage,
  CabinetsList,
  Dashboard,
  DevisList,
  DocumentsList,
  IndicateursPage,
  Login,
  MenuPage,
  PaiementsList,
  PatientDetail,
  PatientForm,
  PatientsList,
  PlansTraitementList,
  PraticiensList,
  ProtocolesList,
  RappelsList,
  RendezVousList,
} from "./pages";

export default function App() {
  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <AppLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Dashboard />} />
          <Route path="menu" element={<MenuPage />} />
          <Route path="patients" element={<PatientsList />} />
          <Route path="patients/nouveau" element={<PatientForm />} />
          <Route path="patients/:id" element={<PatientDetail />} />
          <Route path="patients/:id/modifier" element={<PatientForm />} />
          <Route path="rendez-vous" element={<RendezVousList />} />
          <Route path="actes" element={<ActesList />} />
          <Route path="devis" element={<DevisList />} />
          <Route path="paiements" element={<PaiementsList />} />
          <Route path="cabinets" element={<CabinetsList />} />
          <Route path="praticiens" element={<PraticiensList />} />
          <Route path="plans-traitement" element={<PlansTraitementList />} />
          <Route path="documents" element={<DocumentsList />} />
          <Route path="rappels" element={<RappelsList />} />
          <Route path="protocoles" element={<ProtocolesList />} />
          <Route path="indicateurs" element={<IndicateursPage />} />
          <Route path="admin" element={<AdminPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  );
}
