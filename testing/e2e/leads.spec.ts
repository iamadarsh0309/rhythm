import { expect, test, type Page } from '@playwright/test';
import { api, leads, session } from '../contracts/http.js';
import { login, sampleLead } from '../fixtures/crm.js';

async function capTraffic(page: Page, user: 'alex' | 'sam') {
  const limit = user === 'alex' ? 20 : 5;
  let protectedCalls = 0;
  await page.route('**/api/v1/**', async route => {
    const request = route.request();
    const path = new URL(request.url()).pathname;
    if (path === session && request.method() === 'POST' && request.postDataJSON().username !== user) {
      await route.abort('blockedbyclient');
      throw new Error(`Unexpected account switch during ${user}'s browser test`);
    }
    if (path !== session && path !== `${api}health/` && ++protectedCalls > limit) {
      await route.abort('blockedbyclient');
      throw new Error(`Browser budget exceeded: ${limit} protected requests`);
    }
    await route.continue();
  });
}

async function fillLeadForm(page: Page) {
  const lead = sampleLead();
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'Leads', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Add lead', exact: true }).click();
  await page.getByLabel('Name', { exact: true }).fill(lead.name);
  await page.getByLabel('Email', { exact: true }).fill(lead.email);
  await page.getByLabel('Company', { exact: true }).fill(lead.company);
  return lead;
}

async function submit(page: Page, button: string, path: string) {
  const [response] = await Promise.all([
    page.waitForResponse(r => r.request().method() === 'POST' && new URL(r.url()).pathname === path),
    page.getByRole('button', { name: button, exact: true }).click(),
  ]);
  expect(response.status(), path).toBe(201);
  return response.json();
}

test('Alex creates and finds a lead, then reopens a saved call at the detail URL', async ({ page }) => {
  await capTraffic(page, 'alex');
  const lead = await fillLeadForm(page);
  const created = await submit(page, 'Create lead', leads);
  expect(created).toMatchObject({ name: lead.name, email: lead.email, company: lead.company, owner: 'Alex Morgan' });

  await page.goto('/');
  // Wait for the search, not a matching row left over from the initial list.
  const [search] = await Promise.all([
    page.waitForResponse(response => {
      const url = new URL(response.url());
      return url.pathname === leads && url.searchParams.get('q')?.toLowerCase() === lead.name.toLowerCase();
    }),
    page.getByLabel('Search leads', { exact: true }).fill(lead.name),
  ]);
  expect(search.status()).toBe(200);
  const listURL = page.url();
  await page.getByText(lead.name, { exact: true }).click();
  await page.getByRole('button', { name: 'Log call', exact: true }).click();
  const note = `Send a sample catalogue to ${lead.company}.`;
  await page.getByLabel('Notes', { exact: true }).fill(note);
  await submit(page, 'Save call', `${leads}${created.id}/calls/`);
  await expect(page.getByText(note, { exact: true })).toBeVisible();

  const detailURL = page.url();
  expect(detailURL).not.toBe(listURL);
  await page.reload();
  await expect(page).toHaveURL(detailURL);
  await expect(page.getByText(note, { exact: true })).toBeVisible();
});

// Only the rejected write is simulated. Never drain the shared minute or lead allowance.
for (const { status, code, message } of [
  { status: 409, code: 'plan_limit', message: 'The workspace lead limit has been reached.' },
  { status: 429, code: 'rate_limited', message: 'Request limit reached. Try again in a minute.' },
]) {
  test(`create form explains a simulated ${code} rejection`, async ({ page }) => {
    await login(page.request, 'sam');
    await capTraffic(page, 'sam');
    await page.route(leads, route => route.request().method() === 'POST'
      ? route.fulfill({ status, json: { code, message } })
      : route.fallback());
    await fillLeadForm(page);
    await page.getByRole('button', { name: 'Create lead', exact: true }).click();
    await expect(page.getByText(message)).toBeVisible();
  });
}
