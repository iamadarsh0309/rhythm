import { randomUUID } from 'node:crypto';
import { expect, type APIRequestContext } from '@playwright/test';
import { json, session } from '../contracts/http.js';

const summit = { name: 'Summit', plan: 'starter' };
const accounts = {
  alex: { name: 'Alex Morgan', role: expect.stringMatching(/\S/), workspace: { name: 'Northstar', plan: 'free' } },
  sam: { name: 'Sam Rivera', role: 'salesperson', workspace: summit },
  jules: { name: 'Jules Park', role: 'manager', workspace: summit },
  casey: { name: 'Casey Lane', role: 'salesperson', workspace: summit },
};

export function sampleLead() {
  const tag = randomUUID().slice(0, 8);
  return {
    name: `Rowan Vale ${tag}`,
    email: `rowan-${tag}@example.test`,
    company: `Larkspur ${tag}`,
    source: 'Website',
    status: 'new',
  };
}

async function csrf(request: APIRequestContext) {
  const { cookies } = await request.storageState();
  const token = cookies.find(cookie => cookie.name === 'csrftoken')?.value;
  if (!token) throw new Error('Expected a csrftoken cookie from session/');
  return token;
}

export async function write(
  request: APIRequestContext,
  method: 'POST' | 'PATCH' | 'DELETE',
  path: string,
  data?: object,
  headers: Record<string, string> = {},
) {
  return request.fetch(path, {
    method,
    headers: { ...headers, 'X-CSRFToken': await csrf(request) },
    data,
  });
}

export async function login(request: APIRequestContext, username: keyof typeof accounts) {
  expect(await json(request.get(session))).toMatchObject({ demo: true, user: null });
  const anonymousToken = await csrf(request);
  const { name, role, workspace } = accounts[username];
  const identity = {
    demo: true,
    user: { username, name, role },
    workspace,
  };
  const response = write(request, 'POST', session, { username, password: 'demo-local' });
  expect(await json(response)).toMatchObject(identity);
  expect(await csrf(request), 'Login must rotate the CSRF cookie').not.toBe(anonymousToken);
  return { anonymousToken, identity };
}
