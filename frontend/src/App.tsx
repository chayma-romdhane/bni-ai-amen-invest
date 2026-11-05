import { Navigate, Route, Routes } from 'react-router-dom'
import { GuestRoute, ProtectedRoute } from '@/components/auth/ProtectedRoute'
import { AppLayout } from '@/layouts/AppLayout'
import { LoginPage } from '@/pages/auth/LoginPage'
import { RegisterPage } from '@/pages/auth/RegisterPage'
import { AssistantPage } from '@/pages/collaborateur/AssistantPage'
import { DashboardPage } from '@/pages/collaborateur/DashboardPage'
import { ExpertiseListPage } from '@/pages/collaborateur/ExpertiseListPage'
import { CeaSimulatorPage } from '@/pages/collaborateur/CeaSimulatorPage'
import { DeclarationPage } from '@/pages/collaborateur/DeclarationPage'
import { FiscalFileWizardPage } from '@/pages/collaborateur/FiscalFileWizardPage'
import { FiscalHubPage } from '@/pages/collaborateur/FiscalHubPage'
import { FiscalReportPage } from '@/pages/collaborateur/FiscalReportPage'
import { HistoryPage } from '@/pages/collaborateur/HistoryPage'
import { LetterPreviewPage } from '@/pages/collaborateur/LetterPreviewPage'
import { LetterWizardPage } from '@/pages/collaborateur/LetterWizardPage'
import { LettersPage } from '@/pages/collaborateur/LettersPage'
import { NewsDetailPage } from '@/pages/collaborateur/NewsDetailPage'
import { NewsPage } from '@/pages/collaborateur/NewsPage'
import { WealthTaxPage } from '@/pages/collaborateur/WealthTaxPage'
import { AddDocumentPage } from '@/pages/comite/AddDocumentPage'
import { AuditLogPage } from '@/pages/comite/AuditLogPage'
import { ComiteDashboard } from '@/pages/comite/ComiteDashboard'
import { ExpertAccountsPage } from '@/pages/comite/ExpertAccountsPage'
import { ExpertiseComitePage } from '@/pages/comite/ExpertiseComitePage'
import { ExpertsDirectoryPage } from '@/pages/comite/ExpertsDirectoryPage'
import { NouveautesValidationPage } from '@/pages/comite/NouveautesValidationPage'
import { VeillePage } from '@/pages/comite/VeillePage'
import { ExpertDashboard } from '@/pages/expert/ExpertDashboard'
import { ExpertHistoryPage } from '@/pages/expert/ExpertHistoryPage'
import { ExpertQuestionDetailPage } from '@/pages/expert/ExpertQuestionDetailPage'
import { ExpertQuestionsPage } from '@/pages/expert/ExpertQuestionsPage'
import { ProfilePage } from '@/pages/shared/ProfilePage'
import { useAppStore } from '@/hooks/useAppStore'
import { homeByRole } from '@/utils/labels'

function RootRedirect() {
  const { currentUser } = useAppStore()
  if (!currentUser) return <Navigate to="/login" replace />
  return <Navigate to={homeByRole[currentUser.role]} replace />
}

export function App() {
  return (
    <Routes>
      <Route element={<GuestRoute />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
      </Route>

      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route element={<ProtectedRoute roles={['collaborateur']} />}>
            <Route path="/collaborateur" element={<DashboardPage />} />
            <Route path="/collaborateur/assistant" element={<AssistantPage />} />
            <Route path="/collaborateur/historique" element={<HistoryPage />} />
            <Route path="/collaborateur/expertise" element={<ExpertiseListPage />} />
            <Route path="/collaborateur/profil" element={<ProfilePage />} />
          </Route>

          <Route element={<ProtectedRoute roles={['collaborateur', 'comite_risques']} />}>
            <Route path="/collaborateur/actualites" element={<NewsPage />} />
            <Route path="/collaborateur/actualites/:id" element={<NewsDetailPage />} />
            <Route path="/collaborateur/lettres" element={<LettersPage />} />
            <Route path="/collaborateur/lettres/nouvelle" element={<LetterWizardPage />} />
            <Route path="/collaborateur/lettres/:id" element={<LetterWizardPage />} />
            <Route path="/collaborateur/lettres/:id/apercu" element={<LetterPreviewPage />} />
          </Route>

          <Route element={<ProtectedRoute roles={['collaborateur', 'expert_fiscal', 'comite_risques']} />}>
            <Route path="/collaborateur/fiscal" element={<FiscalHubPage />} />
            <Route path="/collaborateur/fiscal/dossier/nouveau" element={<FiscalFileWizardPage />} />
            <Route path="/collaborateur/fiscal/dossier/:id" element={<FiscalFileWizardPage />} />
            <Route path="/collaborateur/fiscal/declaration" element={<DeclarationPage />} />
            <Route path="/collaborateur/fiscal/fortune" element={<WealthTaxPage />} />
            <Route path="/collaborateur/fiscal/cea" element={<CeaSimulatorPage />} />
            <Route path="/collaborateur/fiscal/rapport/:id" element={<FiscalReportPage />} />
          </Route>

          <Route element={<ProtectedRoute roles={['comite_risques']} />}>
            <Route path="/comite" element={<ComiteDashboard />} />
            <Route path="/comite/veille" element={<VeillePage />} />
            <Route path="/comite/nouveautes" element={<NouveautesValidationPage />} />
            <Route path="/comite/documents" element={<AddDocumentPage />} />
            <Route path="/comite/expertise" element={<ExpertiseComitePage />} />
            <Route path="/comite/comptes-experts" element={<ExpertAccountsPage />} />
            <Route path="/comite/experts" element={<ExpertsDirectoryPage />} />
            <Route path="/comite/audit" element={<AuditLogPage />} />
            <Route path="/comite/profil" element={<ProfilePage />} />
          </Route>

          <Route element={<ProtectedRoute roles={['expert_juridique', 'expert_fiscal']} />}>
            <Route path="/expert" element={<ExpertDashboard />} />
            <Route path="/expert/questions" element={<ExpertQuestionsPage />} />
            <Route path="/expert/questions/:id" element={<ExpertQuestionDetailPage />} />
            <Route path="/expert/historique" element={<ExpertHistoryPage />} />
            <Route path="/expert/profil" element={<ProfilePage />} />
          </Route>
        </Route>
      </Route>

      <Route path="/" element={<RootRedirect />} />
      <Route path="*" element={<RootRedirect />} />
    </Routes>
  )
}
