import { performance } from 'node:perf_hooks';
import { expect, test } from '@playwright/test';
import { leads } from '../contracts/http.js';
import { login } from '../fixtures/crm.js';

test('baseline: seven sequential authenticated first-page reads', async ({ request }, testInfo) => {
  await login(request, 'sam');
  const params = { q: '', status: '', page: 1, page_size: 25, sort: '-created_at' };
  const samples: { status: number; ms: number }[] = [];
  for (let i = 0; i < 7; i++) {
    const start = performance.now();
    const response = await request.get(leads, { params });
    samples.push({ status: response.status(), ms: Number((performance.now() - start).toFixed(2)) });
    expect(response.status(), `sample ${i + 1}`).toBe(200);
    const body = await response.json();
    expect(body).toMatchObject({ page: 1, page_size: 25, results: expect.any(Array) });
    expect(body.results.length).toBeLessThanOrEqual(25);
  }
  const times = samples.map(sample => sample.ms).sort((a, b) => a - b);
  const summary = { n: times.length, medianMs: times[Math.floor(times.length / 2)], maxMs: Math.max(...times) };
  console.log('GET leads/ via proxy', summary);
  await testInfo.attach('leads-baseline', {
    contentType: 'application/json',
    body: JSON.stringify({ params, samples, summary }),
  });
});
