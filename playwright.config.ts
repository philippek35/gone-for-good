import { defineConfig, devices } from '@playwright/test';

// Runs against the production build (npm run build && npm run preview).
export default defineConfig({
	testDir: 'tests',
	testMatch: '**/*.e2e.ts',
	fullyParallel: true,
	timeout: 120_000,
	expect: { timeout: 5_000 },
	reporter: [['list'], ['html', { open: 'never', outputFolder: 'playwright-report' }]],
	// SITE_URL=https://... npm test checks the published site instead of a local build.
	use: {
		baseURL: process.env.SITE_URL ?? 'http://localhost:4173',
		actionTimeout: 10_000,
		trace: 'retain-on-failure'
	},
	webServer: process.env.SITE_URL
		? undefined
		: {
				command: 'npm run build && npm run preview -- --port 4173 --strictPort',
				port: 4173,
				reuseExistingServer: !process.env.CI,
				timeout: 180_000
			},
	projects: [
		{ name: 'chromium', use: { ...devices['Desktop Chrome'] } },
		{ name: 'webkit-smoke', use: { ...devices['Desktop Safari'] }, grep: /@smoke/ }
	]
});
