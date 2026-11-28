import { parentPort, workerData } from 'node:worker_threads';

const startedAt = Date.now();
let accumulator = 0;

while (Date.now() - startedAt < workerData.durationMs) {
  accumulator += Math.sqrt(Math.random() * 1000);
}

parentPort.postMessage(Math.round(accumulator));
