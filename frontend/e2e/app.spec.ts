import { test, expect } from '@playwright/test';

test('full interview prep happy path', async ({ page }) => {
  // Dashboard loads and shows the three technologies.
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'Ace your next interview' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'JavaScript' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'TypeScript' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Playwright' })).toBeVisible();

  // Select JavaScript.
  await page.getByRole('heading', { name: 'JavaScript' }).click();
  await expect(page.getByRole('heading', { name: 'JavaScript' })).toBeVisible();

  // Start an MCQ quiz on Beginner difficulty.
  await page.getByRole('button', { name: 'MCQ Quiz' }).first().click();
  await expect(page.getByText('Question 1 of')).toBeVisible();

  // Answer the first question (option A) and submit through all.
  const total = await page.locator('text=/Question 1 of (\\d+)/').first().textContent();
  const count = Number(total?.match(/(\d+)$/)?.[1] || 10);

  for (let i = 0; i < count; i++) {
    await page.getByRole('radio').first().click();
    if (i < count - 1) {
      await page.getByRole('button', { name: 'Next' }).click();
    }
  }
  await page.getByRole('button', { name: 'Submit Quiz' }).click();

  // Results page.
  await expect(page.getByRole('heading', { name: 'Quiz Results' })).toBeVisible();
  await expect(page.getByText('Show Answer').first()).toBeVisible();
  await page.getByText('Show Answer').first().click();
  await expect(page.getByText('Hide Answer').first()).toBeVisible();

  // Back to dashboard and into coding.
  await page.getByText('Back to dashboard').click();
  await page.getByRole('heading', { name: 'JavaScript' }).click();
  await page.getByRole('button', { name: 'Coding Interview' }).first().click();

  // Select the first coding problem.
  await page.locator('a').filter({ hasText: 'Two Sum' }).first().click();
  await expect(page.getByRole('heading', { name: 'Two Sum' })).toBeVisible();

  // Run the starter code (will fail, but exercises the run path).
  await page.getByRole('button', { name: 'Run' }).click();
  await expect(page.getByText('Run Output')).toBeVisible();

  // Submit.
  await page.getByRole('button', { name: 'Submit' }).click();
  await expect(page.getByText('Submit Results')).toBeVisible();
});
