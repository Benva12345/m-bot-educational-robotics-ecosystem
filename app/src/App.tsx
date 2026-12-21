import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { Layout } from './components/Layout';
import { useApp } from './state/app';
import { AdultDashboard } from './screens/Adult';
import { AdultLogin, AdultRegister, ChildLogin, Forgot, ResetPassword, Welcome } from './screens/Auth';
import { CodeScreen } from './screens/Code';
import { DriveScreen } from './screens/Drive';
import { Achievements, Home, LevelMap } from './screens/Home';
import { LessonPlayer } from './screens/Lesson';
import { RobotScreen } from './screens/Robot';
import { Settings } from './screens/Settings';

function Guard({ role }: { role?: 'child' | 'adult' }) {
  const { session, ready, recovery } = useApp();
  if (!ready) return <div className="center big">Loading…</div>;
  if (recovery) return <Navigate to="/reset-password" replace />;
  if (!session) return <Navigate to="/" replace />;
  if (role && session.role !== role) return <Navigate to={session.role === 'child' ? '/home' : '/adult'} replace />;
  return <Layout />;
}
function Landing() {
  const { session, ready } = useApp();
  if (ready && session) return <Navigate to={session.role === 'child' ? '/home' : '/adult'} replace />;
  return <Welcome />;
}
export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/child/login" element={<ChildLogin />} />
        <Route path="/adult/login" element={<AdultLogin />} />
        <Route path="/adult/register" element={<AdultRegister />} />
        <Route path="/adult/forgot" element={<Forgot />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        <Route element={<Guard role="child" />}>
          <Route path="/home" element={<Home />} /><Route path="/map" element={<LevelMap />} />
          <Route path="/lesson/:id" element={<LessonPlayer mode="lesson" />} /><Route path="/challenge/:id" element={<LessonPlayer mode="challenge" />} />
          <Route path="/code" element={<CodeScreen />} /><Route path="/achievements" element={<Achievements />} />
        </Route>
        <Route element={<Guard role="adult" />}><Route path="/adult" element={<AdultDashboard />} /></Route>
        <Route element={<Guard />}><Route path="/robot" element={<RobotScreen />} /><Route path="/drive" element={<DriveScreen />} /><Route path="/settings" element={<Settings />} /></Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
