import { expect, test } from '@playwright/test';
import { api, leads, session } from '../contracts/http.js';
import { login } from '../fixtures/crm.js';

const viewport = { width: 390, height: 844 };
test.use({ viewport, isMobile: true, hasTouch: true, screenshot: 'off' });

test('mobile leads fit the viewport and Escape dismisses Create lead', async ({ page }) => {
  await login(page.request, 'sam');
  let reads = 0;
  await page.route('**/api/v1/**', async route => {
    const request = route.request();
    const path = new URL(request.url()).pathname;
    const metered = path !== session && path !== `${api}health/`;
    if (request.method() !== 'GET' || (metered && ++reads > 4)) {
      await route.abort('blockedbyclient');
      throw new Error(`Mobile read-only budget blocked ${request.method()} ${path}`);
    }
    await route.continue();
  });

  const [list] = await Promise.all([
    page.waitForResponse(response => new URL(response.url()).pathname === leads),
    page.goto('/'),
  ]);
  expect(list.status()).toBe(200);
  await list.finished();
  const width = () => page.evaluate(() => document.documentElement.scrollWidth);
  const add = page.getByRole('button', { name: 'Add lead', exact: true });
  await expect(add).toBeInViewport();
  await expect.poll(width).toBeLessThanOrEqual(viewport.width);
  await add.tap();

  const dialog = page.getByRole('dialog', { name: 'Create lead', exact: true });
  await expect(dialog).toBeVisible();
  await expect(dialog.getByRole('button', { name: 'Create lead', exact: true })).toBeVisible();
  await expect.poll(width).toBeLessThanOrEqual(viewport.width);
  await page.keyboard.press('Escape');
  await expect(dialog).toBeHidden();
  await expect(add).toBeVisible();
});
