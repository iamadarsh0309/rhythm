import { randomUUID } from 'node:crypto';
import { expect, test, type APIRequestContext } from '@playwright/test';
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

async function expectHidden(request: APIRequestContext, lead: { id: string; name: string; version: number }) {
  const search = await json(request.get(leads, { params: { q: lead.name } }));
  expect(search).toMatchObject({ count: 0, results: [] });
  const detail = `${leads}${lead.id}/`;
  await expectError(request.get(detail), 404);
  await expectError(write(request, 'PATCH', detail, { version: lead.version, status: 'lost' }), 404);
  await expectError(write(request, 'POST', `${detail}calls/`, {
    outcome: 'No answer', note: `Out of scope for ${lead.name}`,
  }), 404);
}

test('free plan usage and lead access follow the signed-in workspace even for a manager', async ({ request }) => {
  await login(request, 'alex');
  const input = sampleLead();
  const created = await json(write(request, 'POST', leads, input), 201);
  expect(created).toMatchObject({ ...leadShape, ...input, owner: 'Alex Morgan', version: 1 });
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

  for (const user of ['jules', 'sam'] as const) {
    expect((await write(request, 'DELETE', session)).status()).toBe(204);
    await login(request, user);
    await expectHidden(request, created);
  }
  await expectError(request.get(`${leads}${randomUUID()}/`), 404);
});

test('a Summit manager can find and edit Sam’s lead but a peer salesperson cannot', async ({ request }) => {
  await login(request, 'sam');
  const input = sampleLead();
  const created = await json(write(request, 'POST', leads, input), 201);
  const original = { ...input, id: created.id, owner: 'Sam Rivera', version: 1 };
  expect(created).toMatchObject(original);

  expect((await write(request, 'DELETE', session)).status()).toBe(204);
  await login(request, 'casey');
  await expectHidden(request, created);

  expect((await write(request, 'DELETE', session)).status()).toBe(204);
  await login(request, 'jules');
  const list = await json(request.get(leads, { params: { q: input.name } }));
  expect(list).toMatchObject({ count: 1, results: [original] });
  const detail = `${leads}${created.id}/`;
  expect(await json(request.get(detail))).toMatchObject({ ...original, calls: [] });
  const updated = await json(write(request, 'PATCH', detail, { version: 1, status: 'qualified' }));
  expect(updated).toMatchObject({ ...original, status: 'qualified', version: 2 });
  expect(await json(request.get(detail))).toMatchObject({ ...original, status: 'qualified', version: 2 });
});
