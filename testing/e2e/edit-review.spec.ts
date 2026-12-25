import { expect, test } from '@playwright/test';
import { leads } from '../contracts/http.js';
import { login } from '../fixtures/crm.js';

test('reapply only the edited field, then recover the last valid filtered page', async ({ page }) => {
  await login(page.request, 'casey');
  const rows = Array.from({ length: 26 }, (_, i) => ({
    id: `00000000-0000-4000-8000-${String(i).padStart(12, '0')}`,
    name: `Customer ${i + 1}`, email: '', phone: '', company: 'Original',
    source: 'Other', status: 'new', owner: 'Casey Lane', version: 1,
    created_at: '2026-01-01T00:00:00Z', updated_at: '2026-01-01T00:00:00Z',
  }));
  const last = rows[25];
  await page.route(`${leads}?*`, route => {
    const params = new URL(route.request().url()).searchParams;
    const current = Number(params.get('page'));
    const status = params.get('status');
    const visible = rows.filter(row => !status || row.status === status);
    return route.fulfill({ json: {
      page: current, page_size: 25, count: visible.length,
      results: visible.slice((current - 1) * 25, current * 25),
    } });
  });
  await page.route(`${leads}${last.id}/`, route => {
    if (route.request().method() === 'GET') return route.fulfill({ json: { ...last, calls: [] } });
    const patch = route.request().postDataJSON();
    if (patch.version === 1) {
      Object.assign(last, { version: 2, company: 'Changed by manager' });
      return route.fulfill({ status: 409, json: { code: 'version_conflict', message: 'Lead changed.' } });
    }
    expect(patch).toEqual({ version: 2, status: 'qualified' });
    Object.assign(last, patch, { version: 3 });
    return route.fulfill({ json: last });
  });
  await page.goto('/');
  await page.getByRole('button', { name: 'New', exact: true }).click();
  await page.getByRole('button', { name: 'Next page' }).click();
  await page.getByText(last.name, { exact: true }).click();
  await page.getByRole('button', { name: 'Edit', exact: true }).click();
  const statusField = page.getByRole('combobox', { name: 'Status', exact: true });
  await statusField.selectOption('qualified');
  const save = page.getByRole('button', { name: 'Save changes' });
  await save.click();
  await expect(page.getByText('Changed by manager')).toBeVisible();
  await page.getByRole('button', { name: 'Reapply my changes' }).click();
  await expect(page.getByLabel('Company', { exact: true })).toHaveValue('Changed by manager');
  await expect(statusField).toHaveValue('qualified');
  await save.click();
  await expect(page.getByRole('dialog').getByText('Qualified', { exact: true })).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('row')).toHaveCount(26); // Header and 25 matching leads.
  await expect(page.getByText(last.name, { exact: true })).toHaveCount(0);
});
