import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import Login from './components/Login';
import Register from './components/Register';
import { useAuth } from './context/AuthProvider';

function Profile() {
  const { user, logout, isAuthenticated } = useAuth();

  if (!isAuthenticated) return <p>You are not logged in.</p>;

  return (
    <div style={{ maxWidth: 400, margin: 'auto', textAlign: 'center' }}>
      <h2>Welcome, {user.email}!</h2>
      <button onClick={logout} style={{ padding: '10px', cursor: 'pointer' }}>Logout</button>
    </div>
  );
}

function App() {
  const { isAuthenticated } = useAuth();

  return (
    <Router>
      <nav style={{ marginBottom: '20px', textAlign: 'center' }}>
        {!isAuthenticated && <>
          <Link to="/login" style={{ marginRight: 10 }}>Login</Link>
          <Link to="/register">Register</Link>
        </>}
        {isAuthenticated && <Link to="/profile">Profile</Link>}
      </nav>

      <div
        style={{
          height: 'calc(100vh - 40px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <Routes>
          {!isAuthenticated && <>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="*" element={<Login />} />
          </>}
          {isAuthenticated && <>
            <Route path="/profile" element={<Profile />} />
            <Route path="*" element={<Profile />} />
          </>}
        </Routes>
      </div>
    </Router>
  );
}

export default App;
