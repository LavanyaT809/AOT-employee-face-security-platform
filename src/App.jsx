
import { BrowserRouter as Router, Navigate, Routes, Route, useLocation } from 'react-router-dom';
import { MantineProvider, createTheme } from '@mantine/core';
import Home from './pages/Home/Home';
import Dashboard from './components/Dashboard/Dashboard';
import Contact from './pages/Contact/Contact';
import NavBar from './components/NavBar/NavBar';
import Login from './pages/Login/Login';
import AuthProvider from './AuthProvider';
import ErrorBoundary from './ErrorBoundary';
import { useAuth } from './auth-context';

const theme = createTheme({
  fontFamily: 'Verdana, sans-serif',
  primaryColor: 'teal',
  colors: {
    'teal': [
      '#E6FCF5',
      '#C3FAE8',
      '#96F2D7',
      '#69E6C7',
      '#45D9B5',
      '#20C997',
      '#12B886',
      '#099268',
      '#087F5B',
      '#066649',
    ],
  },
});

function AppContent() {
  const location = useLocation();
  const showNavBar = !['/dashboard', '/login'].includes(location.pathname);
  const { user } = useAuth();

  return (
    <>
      {showNavBar && <NavBar />}
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login />} />
        <Route path="/dashboard" element={user ? <Dashboard /> : <Navigate to="/login" replace />} />
        <Route path="/contact" element={<Contact />} />
      </Routes>
    </>
  );
}

function App() {
  return (
    <MantineProvider theme={theme}>
      <AuthProvider><ErrorBoundary><Router><AppContent /></Router></ErrorBoundary></AuthProvider>
    </MantineProvider>
  );
}

export default App;
