const express = require('express');
const app = express();
const PORT = 5000;

// Allow JSON requests
app.use(express.json());

// Route to test backend is live
app.get('/', (req, res) => {
  res.send('PlayMasterAI Backend is live!');
});

// Route to handle analysis
app.post('/analyze', (req, res) => {
  const { data } = req.body;

  console.log('Received data for analysis:', data);

  // Simulated "analysis" (eventually GPT will do real work here)
  const dummyResults = {
    tendencies: `Analyzed tendencies for: ${data}`,
    suggestions: `Suggested improvements based on: ${data}`,
    playerNotes: `Player-specific notes generated from: ${data}`
  };

  res.json({ results: dummyResults });
});

// Start the server
app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});
