const pino = require('pino');

const logger = pino({
  level: process.env.LOG_LEVEL || 'info',
  base: { service: 'monitoring-logging-alerting' },
  timestamp: pino.stdTimeFunctions.isoTime
});

module.exports = logger;
