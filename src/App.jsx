
import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import { MantineProvider, createTheme } from '@mantine/core';
import Home from './pages/Home/Home';
import Dashboard from './components/Dashboard/Dashboard';
import Contact from './pages/Contact/Contact';
import NavBar from './components/NavBar/NavBar';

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
  const showNavBar = location.pathname !== '/dashboard';

  return (
    <>
      {showNavBar && <NavBar />}
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/contact" element={<Contact />} />
      </Routes>
    </>
  );
}

function App() {
  return (
    <MantineProvider theme={theme}>
      <Router>
        <AppContent />
      </Router>
    </MantineProvider>
  );
}

export default App;
