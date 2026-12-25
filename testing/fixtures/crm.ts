import { randomUUID } from 'node:crypto';
import { expect, type APIRequestContext } from '@playwright/test';
import { json, session } from '../contracts/http.js';

const accounts = {
  alex: { name: 'Alex Morgan', workspace: { name: 'Northstar', plan: 'free' } },
  sam: { name: 'Sam Rivera', workspace: { name: 'Summit', plan: 'starter' } },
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
) {
  return request.fetch(path, {
    method,
    headers: { 'X-CSRFToken': await csrf(request) },
    data,
  });
}

export async function login(request: APIRequestContext, username: keyof typeof accounts) {
  expect(await json(request.get(session))).toMatchObject({ demo: true, user: null });
  const anonymousToken = await csrf(request);
  const identity = {
    demo: true,
    user: { username, name: accounts[username].name },
    workspace: accounts[username].workspace,
  };
  const response = write(request, 'POST', session, { username, password: 'demo-local' });
  expect(await json(response)).toMatchObject(identity);
  expect(await csrf(request), 'Login must rotate the CSRF cookie').not.toBe(anonymousToken);
  return { anonymousToken, identity };
}
