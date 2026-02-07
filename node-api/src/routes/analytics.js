const express = require('express');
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

module.exports = router;
