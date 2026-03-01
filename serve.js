const express = require('express');
const path = require('path');
const cors = require('cors');

const app = express();
const PORT = 3000;

// Middleware
app.use(cors());
app.use(express.json());

// Serve static files from React build
app.use(express.static(path.join(__dirname, 'frontend', 'build')));

// API health check
app.get('/api/health', (req, res) => {
  res.json({ status: 'Server running', frontend: 'React', backend: 'FastAPI at 8000' });
});

// Handle React Router - this must be after static middleware
app.get('/dashboard', (req, res) => {
  res.sendFile(path.join(__dirname, 'frontend', 'build', 'index.html'));
});

app.get('/test', (req, res) => {
  res.sendFile(path.join(__dirname, 'frontend', 'build', 'index.html'));
});

app.get('/improvement', (req, res) => {
  res.sendFile(path.join(__dirname, 'frontend', 'build', 'index.html'));
});

app.get('/login', (req, res) => {
  res.sendFile(path.join(__dirname, 'frontend', 'build', 'index.html'));
});

app.listen(PORT, () => {
  console.log(`🚀 SAGE Frontend running on http://localhost:${PORT}`);
  console.log(`🔧 Backend API should run on http://localhost:8000`);
  console.log(`📱 Open http://localhost:${PORT} to use SAGE`);
});
