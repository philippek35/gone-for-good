// Automated accessibility audit (axe-core, WCAG 2.2 A and AA rules) with every fold-out open.
// Fails on serious or critical findings; lists the rest in the report.
import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

for (const [name, path] of [
	['main page', './'],
	['notes page', 'notes/']
] as const)
	for (const width of [390, 1440]) {
		test(`accessibility audit, ${name}, at ${width}px`, async ({ page }, info) => {
			test.skip(info.project.name !== 'chromium');
			await page.setViewportSize({ width, height: 900 });
			await page.goto(path);
			await page.evaluate(() =>
				document.querySelectorAll('details').forEach((d) => (d.open = true))
			);
			const result = await new AxeBuilder({ page })
				.withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
				.analyze();
			const summary = result.violations.map(
				(v) => `${v.impact}: ${v.id} (${v.nodes.length}) ${v.nodes[0]?.target.join(' ')}`
			);
			await info.attach('axe-violations', {
				body: summary.join('\n') || 'none',
				contentType: 'text/plain'
			});
			const severe = result.violations.filter(
				(v) => v.impact === 'serious' || v.impact === 'critical'
			);
			expect(
				severe.map(
					(v) =>
						`${v.id}: ${v.nodes
							.map((n) => n.target.join(' '))
							.slice(0, 5)
							.join(' | ')}`
				)
			).toEqual([]);
		});
	}
