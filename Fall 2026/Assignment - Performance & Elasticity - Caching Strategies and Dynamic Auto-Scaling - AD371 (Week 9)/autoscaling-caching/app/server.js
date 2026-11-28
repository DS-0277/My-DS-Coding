import express from 'express';
import { createClient } from 'redis';
import { Worker } from 'node:worker_threads';

const app = express();
const port = Number(process.env.PORT || 3000);
const cacheTtlSeconds = Number(process.env.CACHE_TTL_SECONDS || 60);
const redisUrl = process.env.REDIS_URL || 'redis://localhost:6379';

const redis = createClient({ url: redisUrl });
redis.on('error', (error) => console.error('Redis client error:', error.message));

async function expensiveOperation(id) {
  const computationMarker = await new Promise((resolve, reject) => {
    const worker = new Worker(new URL('./compute-worker.js', import.meta.url), {
      workerData: { durationMs: 500 }
    });
    worker.once('message', resolve);
    worker.once('error', reject);
  });
  return {
    id,
    value: `computed-value-for-${id}`,
    computedAt: new Date().toISOString(),
    computationMarker
  };
}

app.get('/healthz', (_request, response) => {
  response.set('Cache-Control', 'no-store');
  response.status(200).json({ status: 'ok' });
});

app.get('/api/data/:id', async (request, response) => {
  const key = `data:${request.params.id}`;

  try {
    const cached = await redis.get(key);
    if (cached) {
      response.set('X-Cache', 'HIT');
      return response.json(JSON.parse(cached));
    }

    const result = await expensiveOperation(request.params.id);
    await redis.set(key, JSON.stringify(result), { EX: cacheTtlSeconds });
    response.set('X-Cache', 'MISS');
    return response.json(result);
  } catch (error) {
    console.error('Request failed:', error.message);
    return response.status(503).json({ error: 'Service temporarily unavailable' });
  }
});

async function start() {
  await redis.connect();
  app.listen(port, () => console.log(`App listening on port ${port}`));
}

start().catch((error) => {
  console.error('Startup failed:', error);
  process.exit(1);
});
