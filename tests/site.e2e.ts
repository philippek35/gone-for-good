// End-to-end checks for the article page and the replication notes page at four widths.
// Each width: no console errors, no horizontal scroll, every control works by
// pointer (mouse, or touch on narrow screens) and by keyboard, and reduced motion
// shortens all motion. Screenshots of every section go to review/<width>/.
import { expect, test, type Locator, type Page } from '@playwright/test';
import { mkdirSync } from 'node:fs';

const WIDTHS = [320, 390, 768, 1440] as const;

function collectErrors(page: Page) {
	const errors: string[] = [];
	page.on('console', (m) => {
		if (m.type() === 'error') errors.push(`console: ${m.text()}`);
	});
	page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
	page.on('requestfailed', (r) => errors.push(`requestfailed: ${r.url()}`));
	return errors;
}

async function open(page: Page, path = './') {
	// Relative, so a SITE_URL with a repository path (GitHub Pages) also works.
	await page.goto(path);
	await page.evaluate(() => document.fonts.ready);
}

/** Scroll through the whole page so scroll-driven parts run at least once. */
async function scrollThrough(page: Page) {
	const height = await page.evaluate(() => document.documentElement.scrollHeight);
	const step = await page.evaluate(() => Math.round(innerHeight * 0.8));
	for (let y = 0; y < height; y += step) {
		await page.evaluate((top) => window.scrollTo(0, top), y);
		await page.waitForTimeout(40);
	}
}

async function horizontalOverflow(page: Page) {
	return page.evaluate(
		() => document.documentElement.scrollWidth - document.documentElement.clientWidth
	);
}

/** The label of a segmented-control option, found by its exact text within a section. */
function option(page: Page, section: string, text: string) {
	return page.locator(`${section} label`).filter({ has: page.getByText(text, { exact: true }) });
}

/** Pointer press that matches the device: tap on touch screens, click otherwise. */
async function press(loc: Locator, touch: boolean) {
	await loc.scrollIntoViewIfNeeded();
	if (touch) await loc.tap();
	else await loc.click();
}

for (const width of WIDTHS) {
	const touch = width < 768;

	test.describe(`${width}px`, () => {
		test.use({ viewport: { width, height: touch ? 844 : 900 }, hasTouch: touch });

		test(`loads cleanly, no horizontal scroll @smoke`, async ({ page }) => {
			const errors = collectErrors(page);
			await open(page);
			await scrollThrough(page);
			expect(await horizontalOverflow(page)).toBeLessThanOrEqual(0);
			// Open every fold-out and check again.
			await page.evaluate(() =>
				document.querySelectorAll('details').forEach((d) => (d.open = true))
			);
			await page.waitForTimeout(400);
			expect(await horizontalOverflow(page)).toBeLessThanOrEqual(0);
			expect(errors).toEqual([]);
		});

		test('screenshots of every section', async ({ page }, info) => {
			test.skip(info.project.name !== 'chromium');
			const dir = `review/${width}`;
			mkdirSync(dir, { recursive: true });
			await open(page);
			await scrollThrough(page);
			await page.evaluate(() => window.scrollTo(0, 0));
			// The sticky bar would be stitched into tall element screenshots.
			await page.addStyleTag({ content: 'header.bar { position: static !important; }' });
			const parts = page.locator('header.mast, main > section[id], footer');
			const n = await parts.count();
			// masthead, ten sections, footer
			expect(n).toBeGreaterThanOrEqual(12);
			for (let i = 0; i < n; i++) {
				const part = parts.nth(i);
				const id =
					(await part.getAttribute('id')) ?? (await part.evaluate((e) => e.tagName.toLowerCase()));
				await part.scrollIntoViewIfNeeded();
				await page.waitForTimeout(150);
				await part.screenshot({
					path: `${dir}/${String(i).padStart(2, '0')}-${id}.png`,
					animations: 'disabled'
				});
			}
		});

		test('tile map: pointer and keyboard', async ({ page }) => {
			await open(page);
			const ohio = page.locator('[data-state="OH"]');
			await press(ohio, touch);
			await expect(ohio).toHaveAttribute('aria-pressed', 'true');

			// Keyboard: arrow moves focus to a neighbour, Enter selects it.
			await ohio.focus();
			await page.keyboard.press('ArrowRight');
			const focused = await page.evaluate(
				() => (document.activeElement as HTMLElement | null)?.dataset.state
			);
			expect(focused).toBeTruthy();
			expect(focused).not.toBe('OH');
			await page.keyboard.press('Enter');
			await expect(page.locator(`[data-state="${focused}"]`)).toHaveAttribute(
				'aria-pressed',
				'true'
			);

			// Measure switch by pointer, election switch by keyboard (native radios).
			await press(option(page, '#where', 'Change in Democratic share'), touch);
			await expect(page.locator('.tm__title')).toContainText('Democratic');
			await page.locator('input[name="tm-year"]:checked').focus();
			await page.keyboard.press('ArrowLeft');
			await expect(page.locator('input[name="tm-year"]:checked')).toHaveValue('2012');

			// Fold-outs under the map.
			const drawer = page.locator('.tm details').last();
			await press(drawer.locator('summary'), touch);
			await expect(drawer).toHaveAttribute('open', '');
		});

		test('charts and tables respond to their controls', async ({ page }) => {
			await open(page);

			// Figure 2: decile sort.
			const readout = page.locator('.dc__readout');
			const before = await readout.textContent();
			await press(option(page, '#pattern', 'White workers’ layoffs'), touch);
			await expect(readout).not.toHaveText(before ?? '');
			await page.locator('input[name="dc-whose"]:checked').focus();
			await page.keyboard.press('ArrowRight');
			await expect(page.locator('input[name="dc-whose"]:checked')).toHaveValue('nonwhite');

			// Table 1: election switch shows the 2012 estimate.
			await press(option(page, '#counties', '2012'), touch);
			await expect(page.locator('#counties table')).toContainText('−0.102');

			// Table 2: standard-error switch.
			await press(option(page, '#survey', 'Clustered by county (our replication)'), touch);
			await expect(page.locator('input[name="sv-se"]:checked')).not.toHaveValue('printed');
		});

		test('contents menu, notes and answers', async ({ page }) => {
			await open(page);

			// Contents menu: opens, closes with Escape, links jump to sections.
			const btn = page.getByRole('button', { name: 'Contents' });
			await press(btn, touch);
			await expect(btn).toHaveAttribute('aria-expanded', 'true');
			await page.keyboard.press('Escape');
			await expect(btn).toHaveAttribute('aria-expanded', 'false');
			await press(btn, touch);
			await press(page.locator('#toc a[href="#test"]'), touch);
			await expect(page).toHaveURL(/#test$/);

			// Answers fold out by pointer and by keyboard.
			const answers = page.locator('details.ans');
			await press(answers.nth(0).locator('summary'), touch);
			await expect(answers.nth(0)).toHaveAttribute('open', '');
			await answers.nth(1).locator('summary').focus();
			await page.keyboard.press('Enter');
			await expect(answers.nth(1)).toHaveAttribute('open', '');

			// Notes: margin notes on wide screens, tap-to-open below the line otherwise.
			const term = page.locator('button.term').first();
			const note = page.locator('.note').first();
			if (width >= 1180) {
				await term.scrollIntoViewIfNeeded();
				await expect(note).toBeVisible();
			} else {
				await expect(note).toBeHidden();
				await press(term, touch);
				await expect(note).toBeVisible();
				await term.focus();
				await page.keyboard.press('Enter');
				await expect(note).toBeHidden();
			}
		});

		test('three-checks chart: slide, tap and keys move through the checks', async ({ page }) => {
			await open(page);
			const steps = page.locator('.vd .steps');
			const p = page.locator('.vd .rd__p .visually-hidden');
			await steps.scrollIntoViewIfNeeded();
			await expect(p).toHaveText('0.046');
			const box = (await steps.boundingBox())!;
			const at = (i: number) => box.x + box.width / 6 + (i * box.width) / 3;
			const y = box.y + 12;
			// Phones tap a step; a mouse drags the handle from step 1 to step 2.
			if (touch) await page.touchscreen.tap(at(1), y);
			else {
				await page.mouse.move(at(0), y);
				await page.mouse.down();
				await page.mouse.move(at(1), y, { steps: 6 });
				await page.mouse.up();
			}
			await expect(steps).toHaveAttribute('aria-valuenow', '2');
			await expect(p).toHaveText('0.068');
			await steps.focus();
			await page.keyboard.press('End');
			await expect(steps).toHaveAttribute('aria-valuenow', '3');
			await expect(page.locator('.vd .rd__verdict')).toContainText('Close to zero');
			// Pointing at the paper's estimate on the axis: still inside the new interval.
			const plot = page.locator('.vd .plot svg');
			await plot.scrollIntoViewIfNeeded();
			const svg = (await plot.boundingBox())!;
			const x = svg.x + 10 + ((-0.51 + 1.55) / 2.55) * (svg.width - 20);
			if (touch) await page.touchscreen.tap(x, svg.y + svg.height / 2);
			else await page.mouse.move(x, svg.y + svg.height / 2);
			await expect(page.locator('.vd .aim')).toContainText('inside the interval');
			await steps.focus();
			await page.keyboard.press('Home');
			await expect(p).toHaveText('0.046');
		});

		test('numbers in the text light up their figure', async ({ page }) => {
			await open(page);
			// Move Table 1 away from the model the text quotes, then tap the number.
			await press(option(page, '#counties', '2008'), touch);
			const num = page.locator('#counties .n--link[data-k="t2c4_nonwhite_b"]');
			await press(num, touch);
			await expect(num).toHaveClass(/pinned/);
			await expect(page.locator('input[name="ct-election"]:checked')).toHaveValue('2016');
			await expect(page.locator('#counties tr.hot')).toContainText('Non-white');
			await page.keyboard.press('Escape');
			await expect(num).not.toHaveClass(/pinned/);
			// Table 2: a tapped p-value switches to the standard errors it comes from.
			await press(page.locator('#survey .n--link[data-k="t3c3_p_cluster"]'), touch);
			await expect(page.locator('input[name="sv-se"]:checked')).toHaveValue('cluster');
		});

		test('exam questions: checks, progress and starting again', async ({ page }) => {
			await open(page);
			await page.evaluate(() => localStorage.clear());
			await open(page);
			const progress = page.locator('.qp__text');
			await expect(progress).toContainText('0 of 9');

			// 1b: a numeric check. Wrong sign first, then the right interval with a comma decimal.
			const nc = page.locator('#test .nc').first();
			const [lo, hi] = [nc.locator('input').nth(0), nc.locator('input').nth(1)];
			await lo.fill('0.299');
			await hi.fill('0.169');
			await press(nc.getByRole('button', { name: 'Check' }), touch);
			await expect(nc.locator('.nc__fb')).toContainText('Check the sign');
			await lo.fill('−0,299');
			await hi.fill('-0.169');
			await hi.press('Enter');
			await expect(nc.locator('.nc__fb')).toContainText('Right.');

			// 2b: a choice. Wrong, then right.
			const cc = page.locator('#test .cc').first();
			await press(cc.locator('label').first(), touch);
			await expect(cc.locator('.cc__fb')).toContainText('Not quite.');
			await press(cc.locator('label').nth(1), touch);
			await expect(cc.locator('.cc__fb')).toContainText('Right.');

			// 1a: a self-marked part.
			await press(page.getByRole('button', { name: /^Part a:?\s*Done$/ }).first(), touch);
			await expect(progress).toContainText('3 of 9');

			// Kept in this browser, and cleared by Start again.
			await open(page);
			await expect(progress).toContainText('3 of 9');
			await press(page.getByRole('button', { name: 'Start again' }), touch);
			await expect(progress).toContainText('0 of 9');
			await expect(page.locator('#test .nc input').first()).toHaveValue('');
		});
	});
}

test.describe('gestures by mouse', () => {
	test.use({ viewport: { width: 1440, height: 900 } });

	async function drag(page: Page, from: Locator, to: Locator) {
		await from.scrollIntoViewIfNeeded();
		const a = (await from.boundingBox())!;
		const b = (await to.boundingBox())!;
		await page.mouse.move(a.x + a.width / 2, a.y + a.height / 2);
		await page.mouse.down();
		await page.mouse.move(b.x + b.width / 2, b.y + b.height / 2, { steps: 10 });
		await page.mouse.up();
	}

	test('dragging across the map and along a switch', async ({ page }) => {
		await open(page);
		// Map: sweep from Washington to Minnesota; the last state passed over is chosen,
		// and the compare drawer (opened by a plain click) stays shut.
		await drag(page, page.locator('[data-state="WA"]'), page.locator('[data-state="MN"]'));
		await expect(page.locator('[data-state="MN"]')).toHaveAttribute('aria-pressed', 'true');
		await expect(page.locator('.tm details').first()).not.toHaveAttribute('open', '');
		// Switch: slide the thumb from the first option to the last.
		await drag(
			page,
			option(page, '#where', 'All layoffs'),
			option(page, '#where', 'Change in Democratic share')
		);
		await expect(page.locator('input[name="tm-var"]:checked')).toHaveValue('dem_change');
	});
});

test.describe('sound', () => {
	test.use({ viewport: { width: 1440, height: 900 } });

	test('off by default, plays once on (not while scrolling), and the choice is kept', async ({
		page
	}) => {
		// count the synthesised notes actually started
		await page.addInitScript(() => {
			const w = window as unknown as { plays: number };
			w.plays = 0;
			for (const C of [OscillatorNode, AudioBufferSourceNode]) {
				const start = C.prototype.start as (...a: number[]) => void;
				C.prototype.start = function (this: AudioScheduledSourceNode, ...a: number[]) {
					w.plays++;
					return start.apply(this, a);
				};
			}
		});
		await open(page);
		const plays = () => page.evaluate(() => (window as unknown as { plays: number }).plays);
		const btn = page.getByRole('button', { name: 'Sound effects' });
		await expect(btn).toHaveAttribute('aria-pressed', 'false');
		await page.locator('.vd .steps').focus();
		await page.keyboard.press('ArrowRight');
		expect(await plays()).toBe(0);

		await btn.click();
		await expect(btn).toHaveAttribute('aria-pressed', 'true');
		const afterSwitch = await plays();
		expect(afterSwitch).toBeGreaterThan(0);
		await page.locator('.vd .steps').focus();
		await page.keyboard.press('ArrowRight');
		await expect.poll(plays).toBeGreaterThan(afterSwitch);

		// pointing at a state on the map clicks; the page scrolling under a still mouse does not
		const wa = page.locator('[data-state="WA"]');
		await wa.scrollIntoViewIfNeeded();
		const b = (await wa.boundingBox())!;
		await page.mouse.move(b.x - 20, b.y + b.height / 2);
		const beforeHover = await plays();
		await page.mouse.move(b.x + b.width / 2, b.y + b.height / 2, { steps: 4 });
		await expect.poll(plays).toBeGreaterThan(beforeHover);
		await page.waitForTimeout(300);
		const beforeScroll = await plays();
		for (let i = 0; i < 30; i++) {
			await page.mouse.wheel(0, 120);
			await page.waitForTimeout(30);
		}
		await page.waitForTimeout(300);
		expect(await plays()).toBe(beforeScroll);

		await page.reload();
		await expect(page.getByRole('button', { name: 'Sound effects' })).toHaveAttribute(
			'aria-pressed',
			'true'
		);
	});
});

// The replication notes page: the technical detail moved off the main page.
for (const width of WIDTHS) {
	const touch = width < 768;

	test.describe(`notes ${width}px`, () => {
		test.use({ viewport: { width, height: touch ? 844 : 900 }, hasTouch: touch });

		test('notes page: reached from the main page, loads cleanly, no horizontal scroll @smoke', async ({
			page
		}) => {
			const errors = collectErrors(page);
			await open(page);
			await press(page.locator('.mast__notes a'), touch);
			await expect(page).toHaveURL(/\/notes\/$/);
			await expect(page.getByRole('heading', { level: 1 })).toHaveText('Replication notes');
			await page.evaluate(() => document.fonts.ready);
			await scrollThrough(page);
			expect(await horizontalOverflow(page)).toBeLessThanOrEqual(0);
			await page.evaluate(() =>
				document.querySelectorAll('details').forEach((d) => (d.open = true))
			);
			await page.waitForTimeout(400);
			expect(await horizontalOverflow(page)).toBeLessThanOrEqual(0);
			// the notes page has no player, so no section offers to play a chapter
			await expect(page.locator('.sec__listen')).toHaveCount(0);
			// every section of the notes page is in its contents menu
			const ids = await page.locator('main > section[id]').evaluateAll((s) => s.map((e) => e.id));
			expect(ids).toEqual([
				'assumptions',
				'robustness',
				'who',
				'standard-errors',
				'related',
				'extension-detail',
				'limits',
				'sources'
			]);
			// the other page is one step away: last in the contents menu, and in the bar on wide screens
			await expect(page.locator('#toc .toc__other a')).toHaveText(/Main page/);
			await expect(page.locator('.bar__other')).toBeVisible({ visible: width > 760 });
			// the footer carries its own styles on this page
			await expect(page.locator('.foot .col')).toHaveCSS('display', 'flex');
			await press(page.locator('.foot a').first(), touch);
			await expect(page).not.toHaveURL(/\/notes\//);
			expect(errors).toEqual([]);
		});

		test('notes page: extension chart and ballot story respond', async ({ page }) => {
			await open(page, 'notes/');
			// Figure 6: extension switch, by pointer and by keyboard.
			await press(
				option(page, '#extension-detail', 'A separate gap in each state (our extension)'),
				touch
			);
			await expect(page.locator('#extension-detail dd').first()).toHaveText('−0.049');
			await page.locator('input[name="ex-model"]:checked').focus();
			await page.keyboard.press('ArrowLeft');
			await expect(page.locator('#extension-detail dd').first()).toHaveText('−0.513');

			// Figure 5: the last step of the ballot story splits the county into two stories.
			await page
				.locator('[data-step="4"]')
				.evaluate((e) => e.scrollIntoView({ block: 'center', behavior: 'instant' }));
			await expect(page.locator('.bs .panel.split')).toBeVisible();

			// a link from the main page lands on its section
			await open(page);
			await press(page.locator('#survey a[href$="notes/#standard-errors"]'), touch);
			await expect(page).toHaveURL(/\/notes\/#standard-errors$/);
		});

		test('leaving the main page for the notes stops the podcast', async ({ page }) => {
			test.skip(width !== 1440);
			// keep a handle on the (detached) audio element the player creates
			await page.addInitScript(() => {
				const w = window as unknown as { __audio: HTMLMediaElement[] };
				w.__audio = [];
				const play = HTMLMediaElement.prototype.play;
				HTMLMediaElement.prototype.play = function () {
					w.__audio.push(this);
					return play.call(this);
				};
			});
			await open(page);
			const row = page.locator('.listen');
			await press(row.locator('.go'), touch);
			await expect(row.getByRole('button', { name: 'Pause' })).toBeVisible();
			await press(page.locator('.mast__notes a'), touch);
			await expect(page).toHaveURL(/\/notes\/$/);
			const paused = () =>
				page.evaluate(() =>
					(window as unknown as { __audio: HTMLMediaElement[] }).__audio.every((a) => a.paused)
				);
			await expect.poll(paused).toBe(true);
		});

		test('notes page: screenshots of every section', async ({ page }, info) => {
			test.skip(info.project.name !== 'chromium');
			const dir = `review/${width}`;
			mkdirSync(dir, { recursive: true });
			await open(page, 'notes/');
			await scrollThrough(page);
			await page.evaluate(() => window.scrollTo(0, 0));
			await page.addStyleTag({ content: 'header.bar { position: static !important; }' });
			const parts = page.locator('header.mast, main > section[id], footer');
			const n = await parts.count();
			expect(n).toBe(10);
			for (let i = 0; i < n; i++) {
				const part = parts.nth(i);
				const id =
					(await part.getAttribute('id')) ?? (await part.evaluate((e) => e.tagName.toLowerCase()));
				await part.scrollIntoViewIfNeeded();
				await page.waitForTimeout(150);
				await part.screenshot({
					path: `${dir}/notes-${String(i).padStart(2, '0')}-${id}.png`,
					animations: 'disabled'
				});
			}
		});
	});
}

test.describe('podcast', () => {
	for (const width of [320, 390, 1440] as const) {
		const touch = width < 768;
		test.describe(`${width}px`, () => {
			test.use({ viewport: { width, height: touch ? 844 : 900 }, hasTouch: touch });

			test('listen, keys on the timeline, transcript and the docked player', async ({ page }) => {
				await open(page);
				const row = page.locator('.listen');
				await expect(row.locator('.go')).toContainText(/Listen · \d+:\d\d min/);
				await press(row.locator('.go'), touch);
				await expect(row.getByRole('button', { name: 'Pause' })).toBeVisible();
				const played = row.locator('.time').first();
				await expect.poll(() => played.textContent(), { timeout: 10_000 }).not.toBe('0:00');

				// keys on the timeline: on to the next chapter, then back to the start
				await row.getByRole('slider', { name: 'Position in the audio' }).focus();
				// (the audio keeps playing, so allow a few seconds of drift on a busy machine)
				await page.keyboard.press('PageUp');
				await expect(played).toHaveText(/^0:(4[89]|5\d)$/);
				await page.keyboard.press('Home');
				await expect(played).toHaveText(/^0:0\d$/);

				// the transcript opens in a sheet, lights the turn being heard and plays from a chapter
				await press(row.getByRole('button', { name: 'Transcript' }), touch);
				const sheet = page.getByRole('dialog', { name: 'Transcript' });
				await expect(sheet).toBeVisible();
				await expect(sheet.locator('.turn.now')).toHaveCount(1);
				// all twelve chapters are recorded and can be played from here
				await expect(sheet.getByRole('button', { name: /^Play chapter \d+ from/ })).toHaveCount(12);
				await press(sheet.getByRole('button', { name: /^Play chapter 2 from/ }), touch);
				await expect(sheet.locator('.ctl__ch')).toHaveText('The question');
				await expect(sheet.locator('.ctl__t')).toHaveText(/^0:(4[89]|5\d) \//);
				await page.keyboard.press('Escape');
				await expect(sheet).toBeHidden();
				await expect(row.getByRole('button', { name: 'Transcript' })).toBeFocused();

				// a section's Listen button plays the chapter about that section, and a small player
				// docks at the bottom once the Listen row has scrolled away
				const survey = page.locator('#survey .sec__listen');
				await survey.scrollIntoViewIfNeeded();
				await press(survey, touch);
				await expect(survey).toContainText('Playing');
				const dock = page.getByRole('region', { name: 'Audio companion' });
				await expect(dock).toBeVisible();
				await expect(dock).toContainText("The replication's main finding");

				// the transcript, opened now, starts at the turn being heard (chapter 9 of 12)
				await page.evaluate(() => window.scrollTo(0, 0));
				await press(row.getByRole('button', { name: 'Transcript' }), touch);
				await expect(sheet.locator('.ctl__ch')).toHaveText("The replication's main finding");
				const lit = await sheet.locator('.turn.now').evaluate((n) => {
					const b = n.closest('.body')!.getBoundingClientRect();
					const r = n.getBoundingClientRect();
					return r.top >= b.top && r.top < b.bottom;
				});
				expect(lit).toBe(true);
				await page.keyboard.press('Escape');
				await expect(sheet).toBeHidden();

				await page.locator('#where').scrollIntoViewIfNeeded();
				await expect(dock).toBeVisible();
				await press(dock.getByRole('button', { name: 'Stop and close the player' }), touch);
				await expect(dock).toBeHidden();
				expect(await horizontalOverflow(page)).toBe(0);
			});
		});
	}
});

test('link preview: both pages carry share tags, and the card image is served', async ({
	page,
	request
}) => {
	const pages = [
		{ path: './', title: 'Factory layoffs and the white vote, re-examined', url: /\/$/ },
		{ path: 'notes/', title: 'Replication notes · Gone for Good', url: /\/notes\/$/ }
	];
	for (const p of pages) {
		await page.goto(p.path);
		const meta = (sel: string) => page.locator(`head meta[${sel}]`).getAttribute('content');
		expect(await meta('property="og:title"')).toBe(p.title);
		expect(await meta('property="og:description"')).toBeTruthy();
		expect(await meta('property="og:url"')).toMatch(/^https:\/\//);
		expect(await meta('property="og:url"')).toMatch(p.url);
		expect(await meta('property="og:image"')).toMatch(/^https:\/\/.+\/share\.png$/);
		expect(await meta('name="twitter:card"')).toBe('summary_large_image');
	}
	const img = await request.get('share.png');
	expect(img.status()).toBe(200);
	expect(img.headers()['content-type']).toContain('image/png');
});

test.describe('byline and share button', () => {
	test.use({
		viewport: { width: 1440, height: 900 },
		permissions: ['clipboard-read', 'clipboard-write']
	});

	test('names open their profiles in a new tab; Share in the footer copies the published address', async ({
		page
	}) => {
		await open(page);
		const names = page.locator('.mast__by a');
		await expect(names).toHaveCount(4);
		for (const href of await names.evaluateAll((a) => a.map((e) => e.getAttribute('href'))))
			expect(href).toMatch(/^https:\/\/www\.linkedin\.com\/in\/[\w-]+\/$/);
		// no stray spaces inside the links
		for (const t of await names.allTextContents()) expect(t).toBe(t.trim());

		for (const t of await names.evaluateAll((a) => a.map((e) => e.getAttribute('target'))))
			expect(t).toBe('_blank');

		const share = page.locator('.foot button.share');
		await share.click();
		await expect(share).toHaveText('Link copied');
		const copied = await page.evaluate(() => navigator.clipboard.readText());
		expect(copied).toBe(await page.locator('head meta[property="og:url"]').getAttribute('content'));
	});
});

test.describe('reduced motion', () => {
	test.use({ reducedMotion: 'reduce', viewport: { width: 1440, height: 900 } });

	test('every animation is short and has no stagger', async ({ page }) => {
		await open(page);
		const dur = await page.evaluate(() =>
			getComputedStyle(document.documentElement).getPropertyValue('--dur-explain').trim()
		);
		// Minified CSS may print 160ms as .16s.
		const ms = dur.endsWith('ms') ? parseFloat(dur) : parseFloat(dur) * 1000;
		expect(ms).toBe(160);

		// Trigger the motion-heavy controls, then inspect every running animation.
		await page.locator('.vd .steps').focus();
		await page.keyboard.press('End');
		await option(page, '#pattern', 'White workers’ layoffs').click();
		await option(page, '#counties', '2012').click();
		await page.waitForTimeout(60);
		const timings = () =>
			page.evaluate(() =>
				document.getAnimations().map((a) => {
					const t = a.effect?.getTiming() ?? {};
					return Number(t.delay ?? 0) + Number(t.duration ?? 0);
				})
			);
		for (const t of await timings()) expect(t).toBeLessThanOrEqual(200);

		// The notes page: the ballot story and the extension chart.
		await open(page, 'notes/');
		await page
			.locator('[data-step="3"]')
			.evaluate((e) => e.scrollIntoView({ block: 'center', behavior: 'instant' }));
		await option(page, '#extension-detail', 'A separate gap in each state (our extension)').click();
		await page.waitForTimeout(60);
		for (const t of await timings()) expect(t).toBeLessThanOrEqual(200);
	});
});
