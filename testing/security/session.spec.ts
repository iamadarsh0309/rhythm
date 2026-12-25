import { randomUUID } from 'node:crypto';
import { expect, test } from '@playwright/test';
import { api, expectError, json, leads, leadShape, session } from '../contracts/http.js';
import { login, sampleLead, write } from '../fixtures/crm.js';

test('session enforces CSRF on login and writes, rotates tokens and revokes access on logout', async ({ request }) => {
  await expectError(request.get(leads), 403);
  const { identity, anonymousToken } = await login(request, 'sam');
  expect(await json(request.get(session))).toMatchObject(identity);
  const data = sampleLead();
  await expectError(request.post(leads, { data }), 403);
  await expectError(request.post(leads, { data, headers: { 'X-CSRFToken': anonymousToken } }), 403);

  expect((await write(request, 'DELETE', session)).status()).toBe(204);
  expect(await json(request.get(session))).toMatchObject({ demo: true, user: null });
  await expectError(request.get(leads), 403);
  await expectError(request.post(session, { data: { username: 'sam', password: 'demo-local' } }), 403);
});

test('free plan usage and lead access follow the signed-in workspace', async ({ request }) => {
  await login(request, 'alex');
  const input = sampleLead();
  const created = await json(write(request, 'POST', leads, input), 201);
  expect(created).toMatchObject({ ...leadShape, ...input, owner: 'Alex Morgan' });
  const usage = await json(request.get(`${api}usage/`));
  expect(usage).toMatchObject({
    plan: 'free',
    limits: { users: 2, leads: 500, requests_per_minute: 30 },
  });
  for (const key of ['users', 'leads']) {
    expect(Number.isInteger(usage.used[key])).toBe(true);
    expect(usage.used[key]).toBeGreaterThanOrEqual(1);
    expect(usage.used[key]).toBeLessThanOrEqual(usage.limits[key]);
  }

  expect((await write(request, 'DELETE', session)).status()).toBe(204);
  await login(request, 'sam');
  const search = await json(request.get(leads, { params: { q: input.name } }));
  expect(search).toMatchObject({ count: 0, results: [] });

  const foreign = `${leads}${created.id}/`;
  await expectError(request.get(`${leads}${randomUUID()}/`), 404);
  await expectError(request.get(foreign), 404);
  await expectError(write(request, 'PATCH', foreign, { status: 'lost' }), 404);
  await expectError(write(request, 'POST', `${foreign}calls/`, {
    outcome: 'No answer', note: `Wrong workspace for ${input.name}`,
  }), 404);
});
