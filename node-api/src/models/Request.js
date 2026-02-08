const mongoose = require('mongoose');

const requestSchema = new mongoose.Schema({
  query: {
    type: String,
    required: true,
  },
  date_from: {
    type: Date,
    required: true,
  },
  date_to: {
    type: Date,
    required: true,
  },
  batch_id: {
    type: String,
    required: true,
  },
  items_found: {
    type: Number,
    default: 0,
  },
  items_relevant: {
    type: Number,
    default: 0,
  },
  comments_extracted: {
    type: Number,
    default: 0,
  },
  chunks_published: {
    type: Number,
    default: 0,
  },
}, {
  timestamps: true, // Adds createdAt and updatedAt fields
  collection: 'requests',
});

module.exports = mongoose.model('Request', requestSchema);
