const express = require('express');
const axios = require('axios');
const Analytics = require('../models/Analytics');
const Request = require('../models/Request');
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

    // Save request record to MongoDB after successful collection
    if (response.data.status === 'success' || response.status === 200) {      
      try {
        const requestRecord = new Request({
          query: req.body.query,
          date_from: req.body.date_from,
          date_to: req.body.date_to,
          batch_id: response.data.batch_id,
          items_found: response.data.items_found || 0,
          items_relevant: response.data.items_relevant || 0,
          comments_extracted: response.data.comments_extracted || 0,
          chunks_published: response.data.chunks_published || 0,
        });
        await requestRecord.save();
      } catch (dbError) {
        // Log error but don't fail the request
        console.error('Failed to save request record:', dbError);
      }
    }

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

// GET /request-info - Return last record from Requests collection
router.get('/request-info', async (req, res, next) => {
  try {
    const lastRequest = await Request.findOne().sort({ createdAt: -1 });

    if (!lastRequest) {
      return res.status(404).json({
        status: 'error',
        message: 'No requests found',
      });
    }

    res.json(lastRequest);
  } catch (error) {
    next(error);
  }
});

module.exports = router;
