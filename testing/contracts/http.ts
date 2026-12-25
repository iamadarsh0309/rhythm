import { expect, type APIResponse } from '@playwright/test';

export const api = '/api/v1/';
export const session = `${api}session/`;
export const leads = `${api}leads/`;

export async function json(response: Promise<APIResponse>, status = 200) {
  const result = await response;
  expect(result.status(), result.url()).toBe(status);
  return result.json();
}

export async function expectError(response: Promise<APIResponse>, status: 400 | 403 | 404 | 409, code?: string) {
  expect(await json(response, status)).toMatchObject({
    code: code ?? expect.stringMatching(/\S/),
    message: expect.stringMatching(/\S/),
  });
}

export const utc = expect.stringMatching(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$/);
export const uuid = expect.stringMatching(/^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i);

export const leadShape = {
  id: uuid,
  version: expect.any(Number),
  created_at: utc,
  updated_at: utc,
  name: expect.stringMatching(/\S/),
  email: expect.any(String),
  company: expect.any(String),
  phone: expect.any(String),
  source: expect.stringMatching(/^(Website|Referral|LinkedIn|Event|Other)$/),
  status: expect.stringMatching(/^(new|contacted|qualified|lost)$/),
  owner: expect.stringMatching(/\S/),
};
