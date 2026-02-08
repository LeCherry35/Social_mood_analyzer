const express = require('express');
const axios = require('axios');
const Analytics = require('../models/Analytics');
const router = express.Router();

router.get('/analytics', async (req, res, next) => {
  try {
    const analytics = await Analytics.find({});
    res.json(analytics);
  } catch (error) {
    next(error);
  }
});

// POST /collect - Proxy to collector service
router.post('/collect', async (req, res, next) => {
  try {
    const collectorUrl = process.env.COLLECTOR_URL || 'http://collector:8000';

    // Forward request to collector service
    const response = await axios.post(`${collectorUrl}/collect`, req.body, {
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 120000, // 2 minutes (collector processing can take time)
    });

    // Return collector's response
    res.json(response.data);
  } catch (error) {
    // Handle axios-specific errors
    if (error.response) {
      // Collector returned error response
      res.status(error.response.status).json(error.response.data);
    } else if (error.request) {
      // Request made but no response
      res.status(503).json({
        status: 'error',
        message: 'Collector service unavailable',
      });
    } else {
      // Other errors
      next(error);
    }
  }
});

module.exports = router;
