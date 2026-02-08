const express = require('express');
const mongoose = require('mongoose');
const axios = require('axios');
const Analytics = require('../models/Analytics');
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

router.get('/analytics', async (req, res, next) => {
  try {
    const analytics = await Analytics.find({});
    res.json(analytics);
  } catch (error) {
    next(error);
  }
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
