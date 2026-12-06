const logger = require('../logger');
const {
  httpRequestsTotal,
  httpRequestDurationSeconds,
  httpActiveRequests
} = require('../metrics');

function requestTelemetry(req, res, next) {
  const startedAt = process.hrtime.bigint();
  httpActiveRequests.inc();

  res.on('finish', () => {
    const durationSeconds = Number(process.hrtime.bigint() - startedAt) / 1e9;
    const statusCode = String(res.statusCode);

    // Use Express's route template instead of a raw URL with IDs or query strings.
    const route = req.route?.path || 'unmatched';
    const labels = { method: req.method, route, status_code: statusCode };

    httpRequestsTotal.inc(labels);
    httpRequestDurationSeconds.observe(labels, durationSeconds);
    httpActiveRequests.dec();

    const logData = {
      correlationId: req.correlationId,
      method: req.method,
      path: req.path,
      route,
      status_code: res.statusCode,
      duration_ms: Math.round(durationSeconds * 1000)
    };

    if (res.statusCode >= 500) {
      logger.error(logData, 'request completed with server error');
    } else if (res.statusCode >= 400) {
      logger.warn(logData, 'request completed with client error');
    } else {
      logger.info(logData, 'request completed');
    }
  });

  next();
}

module.exports = requestTelemetry;
