import { expect, test } from '@playwright/test';
import { api, expectError, json, leads, leadShape, utc } from '../contracts/http.js';
import { login, sampleLead, write } from '../fixtures/crm.js';

test('health reports a ready service and database through the proxy', async ({ request }) => {
  expect(await json(request.get(`${api}health/`))).toMatchObject({ status: 'ok', database: 'ok' });
});

test('a partial lead update and newest-first call history survive a fresh read', async ({ request }) => {
  await login(request, 'sam');
  const input = { ...sampleLead(), phone: '+1 202-555-0148', source: 'LinkedIn' };
  const created = await json(write(request, 'POST', leads, input), 201);
  expect(created).toMatchObject({ ...leadShape, ...input, owner: 'Sam Rivera' });

  const detail = `${leads}${created.id}/`;
  const change = { status: 'qualified' };
  const expected = {
    ...leadShape,
    ...input,
    ...change,
    owner: 'Sam Rivera',
    id: created.id,
    created_at: created.created_at,
  };
  expect(await json(write(request, 'PATCH', detail, change))).toMatchObject(expected);

  async function log(outcome: string, note: string) {
    const call = await json(write(request, 'POST', `${detail}calls/`, { outcome, note }), 201);
    expect(call).toMatchObject({ id: expect.anything(), created_at: utc, outcome, note, actor: 'Sam Rivera' });
    return call;
  }
  const first = await log('Voicemail', `Left a message for ${input.name}`);
  const last = await log('Connected', `Scheduled a visit with ${input.company}`);
  expect(last.id).not.toBe(first.id);
  expect(await json(request.get(detail))).toMatchObject({ ...expected, calls: [last, first] });
});

test('search and status apply before sorting and pagination, including no matches', async ({ request }) => {
  await login(request, 'sam');
  const q = sampleLead().name;
  const first = `${q} Alder`;
  const second = `${q} Birch`;
  for (const row of [
    { name: second, status: 'new' },
    { name: `${q} Aspen`, status: 'lost' },
    { name: first, status: 'new' },
  ]) {
    const created = await json(write(request, 'POST', leads, { ...row, source: 'Referral' }), 201);
    expect(created).toMatchObject({ ...leadShape, ...row });
  }

  const filters = { q, status: 'new', page_size: 1 };
  for (const { page, sort, name } of [
    { page: 1, sort: 'name', name: first },
    { page: 2, sort: 'name', name: second },
    { page: 1, sort: '-name', name: second },
  ]) {
    const result = await json(request.get(leads, { params: { ...filters, page, sort } }));
    expect(result).toMatchObject({
      count: 2, page, page_size: 1, results: [{ ...leadShape, name, status: 'new' }],
    });
  }
  const empty = await json(request.get(leads, { params: { ...filters, q: `${q} Absent`, page: 1 } }));
  expect(empty).toMatchObject({ count: 0, results: [], page: 1, page_size: 1 });
});

test('lead validation rejects an array, a missing name and a non-lowercase status', async ({ request }) => {
  await login(request, 'sam');
  const valid = sampleLead();
  await expectError(write(request, 'POST', leads, [valid]), 400);
  await expectError(write(request, 'POST', leads, { company: valid.company }), 400);
  await expectError(write(request, 'POST', leads, { ...valid, status: 'New' }), 400);
});
