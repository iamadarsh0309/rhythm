import { randomUUID } from 'node:crypto';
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
  expect(created).toMatchObject({ ...leadShape, ...input, owner: 'Sam Rivera', version: 1 });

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
  const updated = await json(write(request, 'PATCH', detail, { ...change, version: created.version }));
  expect(updated).toMatchObject({ ...expected, version: 2 });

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

test('PATCH requires a positive integer version and a stale edit cannot overwrite a saved change', async ({ request }) => {
  await login(request, 'jules');
  const input = sampleLead();
  const created = await json(write(request, 'POST', leads, input), 201);
  expect(created.version).toBe(1);
  const detail = `${leads}${created.id}/`;
  const patch = (fields: object) => write(request, 'PATCH', detail, fields);
  const draft = { company: 'Finch Mill' };
  await expectError(patch(draft), 400);
  for (const version of [null, true, '1', 0, -1, 1.5]) {
    await expectError(patch({ ...draft, version }), 400);
  }
  const saved = { ...input, company: 'Aster Mill', version: 2 };
  expect(await json(patch({ company: saved.company, version: 1 }))).toMatchObject(saved);
  await expectError(patch({ ...draft, version: 1 }), 409, 'version_conflict');
  expect(await json(request.get(detail))).toMatchObject(saved);
});

test('lead and call retries replay once, reject conflicting data and leave unkeyed posts independent', async ({ request }) => {
  await login(request, 'jules');
  async function exercise(path: string, data: object, change: object) {
    const headers = { 'Idempotency-Key': randomUUID() };
    const first = await json(write(request, 'POST', path, data, headers), 201);
    expect(first).toMatchObject({ ...data, id: expect.anything() });
    const replay = await json(write(request, 'POST', path, data, headers), 201);
    expect(replay).toMatchObject({ ...data, id: first.id });
    await expectError(write(request, 'POST', path, { ...data, ...change }, headers), 409, 'idempotency_conflict');

    const ids = [first.id];
    for (let i = 0; i < 2; i++) {
      const copy = await json(write(request, 'POST', path, data), 201);
      expect(copy).toMatchObject({ ...data, id: expect.anything() });
      ids.push(copy.id);
    }
    expect(new Set(ids).size).toBe(3);
    return { first, records: expect.arrayContaining(ids.map(id => expect.objectContaining({ ...data, id }))) };
  }

  const input = sampleLead();
  const created = await exercise(leads, input, { company: 'Iris Grove' });
  const list = await json(request.get(leads, { params: { q: input.name } }));
  expect(list).toMatchObject({ count: 3, results: created.records });
  const detail = `${leads}${created.first.id}/`;
  const call = { outcome: 'Connected', note: `Spoke with ${input.name}` };
  const logged = await exercise(`${detail}calls/`, call, { note: 'Different conversation' });
  const { calls } = await json(request.get(detail));
  expect(calls).toHaveLength(3);
  expect(calls).toEqual(logged.records);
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
  await login(request, 'jules');
  const valid = sampleLead();
  await expectError(write(request, 'POST', leads, [valid]), 400);
  await expectError(write(request, 'POST', leads, { company: valid.company }), 400);
  await expectError(write(request, 'POST', leads, { ...valid, status: 'New' }), 400);
});
