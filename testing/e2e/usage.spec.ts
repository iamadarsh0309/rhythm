import { expect, test } from '@playwright/test';
import { api } from '../contracts/http.js';
import { login } from '../fixtures/crm.js';

test('lead capacity warns at 80% and 95% and blocks creation at the limit', async ({ page }) => {
  await login(page.request, 'sam');
  let used = 4000;
  await page.route(`${api}usage/`, route => route.fulfill({
    json: {
      plan: 'starter',
      limits: { users: 5, leads: 5000, requests_per_minute: 60 },
      used: { users: 1, leads: used },
    },
  }));
  const add = page.getByRole('button', { name: 'Add lead' });
  await page.goto('/');
  await expect(page.getByText('1000 more leads available on this plan.')).toBeVisible();
  await expect(add).toBeEnabled();
  used = 4750;
  await page.reload();
  await expect(page.getByText('Almost full. 250 more leads available on this plan.')).toBeVisible();
  await expect(add).toBeEnabled();
  used = 5000;
  await page.reload();
  await expect(add).toBeDisabled();
  await expect(page.getByText('Lead limit reached. You can still edit leads and log calls.')).toBeVisible();
  await page.getByRole('navigation').getByText('Plan & usage').click();
  await expect(page.getByRole('progressbar', { name: 'leads used' })).toHaveAttribute('value', '5000');
});
