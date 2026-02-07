const mongoose = require('mongoose');

const analyticsSchema = new mongoose.Schema({}, { strict: false, collection: 'analytics' });

module.exports = mongoose.model('Analytics', analyticsSchema);
