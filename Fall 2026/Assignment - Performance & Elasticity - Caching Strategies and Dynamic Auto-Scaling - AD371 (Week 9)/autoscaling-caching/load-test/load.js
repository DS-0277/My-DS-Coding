const baseUrl = process.env.BASE_URL || 'http://localhost:3000';
const concurrency = Number(process.env.CONCURRENCY || 50);
const durationMs = Number(process.env.DURATION_MS || 120000);
let completed = 0;
let failures = 0;

async function worker() {
  const end = Date.now() + durationMs;
  while (Date.now() < end) {
    try {
      const id = `load-test-${Date.now()}-${Math.random().toString(36).slice(2)}`;
      const response = await fetch(`${baseUrl}/api/data/${id}`);
      if (!response.ok) failures += 1;
      else completed += 1;
    } catch {
      failures += 1;
    }
  }
}

await Promise.all(Array.from({ length: concurrency }, worker));
console.log(JSON.stringify({ completed, failures, durationMs, concurrency }, null, 2));
