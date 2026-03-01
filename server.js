const express = require('express');
const cors = require('cors');
const path = require('path');

// Import FastAPI app logic
const { createApp } = require('./backend/main');

const app = express();
const PORT = 3000;

// Middleware
app.use(cors());
app.use(express.json());

// Serve static files from React build
app.use(express.static(path.join(__dirname, 'frontend/build')));

// API routes - proxy to backend logic
app.use('/api', async (req, res) => {
  // This would normally connect to your FastAPI backend
  // For now, we'll serve the React app and let it make API calls to port 8000
  res.json({ message: 'API endpoint - use backend at port 8000' });
});

// Serve React app for all other routes
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'frontend/build', 'index.html'));
});

app.listen(PORT, () => {
  console.log(`🚀 SAGE Application running on http://localhost:${PORT}`);
  console.log(`📱 Frontend: http://localhost:${PORT}`);
  console.log(`🔧 Backend API: http://localhost:8000`);
});
