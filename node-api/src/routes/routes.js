const express = require('express');
const mongoose = require('mongoose');
const router = express.Router();

router.get('/health', (req, res) => {
  const health = {
    status: 'ok',
    timestamp: new Date().toISOString(),
    uptime: process.uptime(),
    environment: process.env.NODE_ENV || 'development',
    mongodb: mongoose.connection.readyState === 1 ? 'connected' : 'disconnected',
  };

  const statusCode = health.mongodb === 'connected' ? 200 : 503;
  res.status(statusCode).json(health);
});

router.post('/analyze', async (req, res) => {
  try {
    const { startDate, endDate, query } = req.body;

    // Validate required fields
    if (!startDate || !endDate || !query) {
      return res.status(400).json({
        status: 'error',
        message: 'Missing required fields: startDate, endDate, or query'
      });
    }

    // Sleep for a second
    await new Promise(resolve => setTimeout(resolve, 1000));

    // Return success response
    res.status(200).json({
      status: 'success',
      message: 'Analysis started successfully',
      data: {
        startDate,
        endDate,
        query,
        timestamp: new Date().toISOString()
      }
    });
  } catch (error) {
    res.status(500).json({
      status: 'error',
      message: error.message
    });
  }
});

module.exports = router;
