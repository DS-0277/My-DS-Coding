const express = require('express');
const logger = require('./logger');
const { register } = require('./metrics');
const requestContext = require('./middleware/request-context');
const requestTelemetry = require('./middleware/request-telemetry');

const app = express();
const port = Number(process.env.PORT || 3000);

app.use(requestContext);
app.use(requestTelemetry);

app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.get('/api/fast', (req, res) => {
  res.json({ message: 'fast response', correlationId: req.correlationId });
});

app.get('/api/slow', async (req, res) => {
  await new Promise((resolve) => setTimeout(resolve, 800));
  res.json({ message: 'slow response', correlationId: req.correlationId });
});

app.get('/api/error', (req, res, next) => {
  if (Math.random() < 0.8) {
    const error = new Error('Synthetic failure for alert testing');
    error.statusCode = 500;
    return next(error);
  }
  res.json({ message: 'intermittent success', correlationId: req.correlationId });
});

app.get('/metrics', async (req, res) => {
  res.set('Content-Type', register.contentType);
  res.end(await register.metrics());
});

app.use((error, req, res, next) => {
  logger.error({
    err: error,
    correlationId: req.correlationId,
    method: req.method,
    path: req.path,
    route: req.route?.path || 'unmatched',
    status_code: error.statusCode || 500
  }, 'unhandled application error');

  res.status(error.statusCode || 500).json({
    error: 'internal server error',
    correlationId: req.correlationId
  });
});

app.listen(port, () => {
  logger.info({ port }, 'web service started');
});
