<!-- Lead graphic: every number in the paper's seven tables as one square, grouped by table.
     Slide a finger or the pointer along the squares to read each one: paper beside our
     replication. Squares near the pointer swell like a lens. Data: site.json comparison,
     built from pipeline/comparison.csv (printed cells vs the group notebook). -->
<script lang="ts">
	import { comparison, type Cell } from '#lib/data.ts';
	import { fmtInt } from '#lib/format.ts';
	import { prefersReducedMotion } from 'svelte/motion';

	const TABLES = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
	const groups = TABLES.map((t) => {
		const cells = comparison.filter((c) => c.t === t);
		return { t, n: Number(t.slice(1)), cells, same: cells.filter((c) => c.same).length };
	});
	const total = comparison.length;
	const same = comparison.filter((c) => c.same).length;

	let width = $state(1100);
	let active = $state<number | null>(null);
	let pinned = $state<number | null>(null);
	let pointer = $state<{ x: number; y: number } | null>(null);
	let wrap: HTMLDivElement | undefined = $state();

	/** Rows per column, cell pitch and positions: as many rows as it takes to keep squares readable. */
	const layout = $derived.by(() => {
		const W = Math.max(width, 280);
		const want = W >= 900 ? 12 : 10;
		const GAP = 1.7; // gap between tables, in pitches
		let R = 5;
		let p = 0;
		for (R = 5; R <= 24; R++) {
			const cols = groups.reduce((s, g) => s + Math.ceil(g.cells.length / R), 0);
			p = W / (cols + GAP * (groups.length - 1));
			if (p >= want) break;
		}
		const items: { x: number; y: number; c: Cell; g: number }[] = [];
		const heads: { x: number; w: number; g: (typeof groups)[number] }[] = [];
		let col = 0;
		groups.forEach((g, gi) => {
			const ncol = Math.ceil(g.cells.length / R);
			heads.push({ x: col * p, w: ncol * p, g });
			g.cells.forEach((c, k) => {
				items.push({
					x: (col + Math.floor(k / R)) * p + p / 2,
					y: (k % R) * p + p / 2,
					c,
					g: gi
				});
			});
			col += ncol + GAP;
		});
		// On narrow screens a small table is only a column or two wide and its label ("28/28")
		// would run into the next one: then every second label drops to a second line.
		const labelW = (h: (typeof heads)[number]) =>
			Math.max(h.w < 58 ? 2 : 7, `${h.g.same}/${h.g.cells.length}`.length) * 6.7;
		// a label that would run past the right edge is set flush right under its table
		const ends = heads.map((h) => h.x + labelW(h) > W);
		const stagger = heads.some(
			(h, i) => i < heads.length - 1 && h.x + labelW(h) + 6 > heads[i + 1].x
		);
		return { W, R, p, s: p * 0.78, H: R * p, items, heads, foot: stagger ? 78 : 46, stagger, ends };
	});

	const shown = $derived(active ?? pinned);
	const cell = $derived(shown === null ? null : layout.items[shown].c);

	function nearest(x: number, y: number) {
		let best = -1;
		let bd = Infinity;
		for (let i = 0; i < layout.items.length; i++) {
			const it = layout.items[i];
			const d = (it.x - x) ** 2 + (it.y - y) ** 2;
			if (d < bd) {
				bd = d;
				best = i;
			}
		}
		return Math.sqrt(bd) <= layout.p * 2.2 ? best : null;
	}

	function local(e: PointerEvent) {
		const r = wrap!.getBoundingClientRect();
		return { x: e.clientX - r.left, y: e.clientY - r.top };
	}
	function move(e: PointerEvent) {
		const pt = local(e);
		pointer = pt;
		const i = nearest(pt.x, pt.y);
		if (i !== active && i !== null && e.pointerType === 'touch' && !layout.items[i].c.same) {
			navigator.vibrate?.(8); // a small tick under the finger at each difference (Android)
		}
		active = i;
	}
	function leave() {
		pointer = null;
		active = null;
	}
	function press(e: PointerEvent) {
		move(e);
		// a click pins (or unpins) a square; a finger pins where it lifts (see release)
		if (e.pointerType !== 'touch' && active !== null) pinned = pinned === active ? null : active;
	}
	function release(e: PointerEvent) {
		if (e.pointerType === 'touch' && active !== null) pinned = active;
	}

	function key(e: KeyboardEvent) {
		const dirs: Record<string, [number, number]> = {
			ArrowLeft: [-1, 0],
			ArrowRight: [1, 0],
			ArrowUp: [0, -1],
			ArrowDown: [0, 1]
		};
		if (e.key === 'Escape') {
			pinned = null;
			return;
		}
		const d = dirs[e.key];
		if (!d && e.key !== 'Home' && e.key !== 'End') return;
		e.preventDefault();
		const items = layout.items;
		if (e.key === 'Home') pinned = 0;
		else if (e.key === 'End') pinned = items.length - 1;
		else if (pinned === null) pinned = 0;
		else {
			const cur = items[pinned];
			const [dx, dy] = d;
			let best = pinned;
			let score = Infinity;
			items.forEach((it, i) => {
				const ax = (it.x - cur.x) * dx + (it.y - cur.y) * dy;
				if (ax <= layout.p * 0.5) return;
				const across = Math.abs((it.x - cur.x) * dy - (it.y - cur.y) * dx);
				const s = ax + across * 3;
				if (s < score) {
					score = s;
					best = i;
				}
			});
			pinned = best;
		}
	}

	/** How much a square swells: a lens around the pointer. */
	function lens(x: number, y: number) {
		if (!pointer || prefersReducedMotion.current) return 1;
		const d = Math.hypot(x - pointer.x, y - pointer.y);
		const r = layout.p * 3.4;
		return d >= r ? 1 : 1 + 0.75 * (1 - d / r) ** 2;
	}

	const tableLabel = (t: string) => `Table ${t.slice(1)}`;
	const colLabel = (c: Cell) => (/^\(\d\)$/.test(c.col) ? `column ${c.col}` : c.col);
	const rowLabel = (c: Cell) =>
		c.row
			.replace(/ \(SE\)$/, ', standard error')
			.replace('Manufacturing Layoffs', 'manufacturing layoffs');
	function why(c: Cell) {
		if (c.same) return 'Same as printed.';
		if (c.t === 'T3' && c.row.endsWith('(SE)'))
			return 'Our standard error is larger: the printed ones are not clustered by county (section 08).';
		if (c.pub.replace(/\*/g, '') === c.grp.replace(/\*/g, ''))
			return 'Same estimate; the paper prints fewer stars than its own numbers give.';
		if (/Observations|counties/.test(c.row)) return 'The sample differs very slightly.';
		return 'Differs in the last digit.';
	}
</script>

<div class="sc">
	<div class="sc__read" aria-live="polite">
		{#if cell}
			<p class="sc__where">
				{tableLabel(cell.t)} · {colLabel(cell)} · {rowLabel(cell)}
			</p>
			<p class="sc__pair num">
				<span><small>Paper</small>{cell.pub}</span>
				<span class:diff={!cell.same}><small>Ours</small>{cell.grp}</span>
			</p>
			<p class="sc__why" class:diff={!cell.same}>{why(cell)}</p>
		{:else}
			<p class="sc__where lead-in">Every number in the paper’s seven tables, re-run</p>
			<p class="sc__pair num">
				<span class="sc__big">{fmtInt(same)}<small class="of">of {fmtInt(total)}</small></span>
			</p>
			<p class="sc__why">
				come out the same in our group’s code.
				<span class="sc__hint fine">Move the pointer along the squares to read each one.</span>
				<span class="sc__hint coarse">Slide a finger along the squares to read each one.</span>
			</p>
		{/if}
	</div>

	<!-- Focusable group: arrow keys move between squares; the pointer handlers add scrubbing. -->
	<!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions -->
	<div
		class="sc__field"
		class:is-live={pointer}
		bind:this={wrap}
		bind:clientWidth={width}
		style="height:{layout.H + layout.foot}px"
		role="group"
		tabindex="0"
		aria-label="{fmtInt(
			total
		)} numbers from the paper’s tables, one square each. Arrow keys move between them; Escape clears."
		onpointermove={move}
		onpointerdown={press}
		onpointerup={release}
		onpointerleave={leave}
		onpointercancel={leave}
		onkeydown={key}
		onblur={() => (pinned = null)}
	>
		<svg viewBox="0 0 {layout.W} {layout.H + layout.foot}" aria-hidden="true">
			{#each layout.items as it, i (i)}
				{@const k = lens(it.x, it.y)}
				<rect
					class="sq"
					class:diff={!it.c.same}
					x={it.x - layout.s / 2}
					y={it.y - layout.s / 2}
					width={layout.s}
					height={layout.s}
					rx={layout.s * 0.14}
					style="scale:{k}"
				/>
			{/each}
			{#if shown !== null}
				{@const it = layout.items[shown]}
				<rect
					class="sq sq--on"
					class:diff={!it.c.same}
					x={it.x - layout.s / 2}
					y={it.y - layout.s / 2}
					width={layout.s}
					height={layout.s}
					rx={layout.s * 0.14}
					style="scale:{prefersReducedMotion.current ? 1.5 : 1.9}"
				/>
			{/if}
			{#each layout.heads as h, hi (h.g.t)}
				{@const short = h.w < 58}
				{@const dy = layout.stagger && hi % 2 ? 32 : 0}
				{@const end = layout.ends[hi]}
				{@const tx = end ? h.x + h.w : h.x + (dy ? 4 : 0)}
				<g class="head" class:is-on={shown !== null && layout.items[shown].c.t === h.g.t}>
					<line x1={h.x} x2={h.x + h.w} y1={layout.H + 9} y2={layout.H + 9} />
					{#if dy}<line
							class="lead"
							x1={h.x}
							x2={h.x}
							y1={layout.H + 9}
							y2={layout.H + 13 + dy}
						/>{/if}
					<text x={tx} text-anchor={end ? 'end' : 'start'} y={layout.H + 26 + dy}>
						{short ? `T${h.g.n}` : tableLabel(h.g.t)}
					</text>
					<text class="cnt num" x={tx} text-anchor={end ? 'end' : 'start'} y={layout.H + 41 + dy}>
						{h.g.same}/{h.g.cells.length}
					</text>
				</g>
			{/each}
		</svg>
	</div>

	<p class="sc__key">
		<span><i class="k"></i>Same as printed</span>
		<span><i class="k diff"></i>Different</span>
		<span class="sc__src">
			One square per number: coefficients, standard errors, test statistics and sample sizes.
		</span>
	</p>
</div>

<style>
	.sc {
		font-family: var(--f-sans);
	}
	.sc__read {
		min-height: 7.4rem;
		padding-bottom: 0.9rem;
	}
	.sc__where {
		font-size: var(--fs-label);
		font-weight: 650;
		color: var(--ink-2);
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}
	.sc__where.lead-in {
		white-space: normal;
	}
	.sc__pair {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: 0.2rem 1.8rem;
		margin-top: 0.2rem;
		font: 800 clamp(2.3rem, 1.7rem + 2.2vw, 3.4rem) / 1 var(--f-display);
		letter-spacing: 0.005em;
	}
	.sc__pair span {
		display: inline-flex;
		align-items: baseline;
		gap: 0.5rem;
	}
	.sc__pair small {
		font: 650 0.78rem/1 var(--f-sans);
		color: var(--ink-3);
		letter-spacing: 0;
	}
	.sc__pair .diff {
		color: var(--c-white);
	}
	.sc__big .of {
		margin-left: 0.2rem;
		font: 800 0.5em/1 var(--f-display);
		color: var(--ink-3);
	}
	.sc__why {
		margin-top: 0.3rem;
		font-size: 0.9rem;
		line-height: 1.4;
		color: var(--ink-2);
	}
	.sc__why.diff {
		color: var(--c-white-ink);
		font-weight: 600;
	}
	.sc__hint {
		color: var(--ink-3);
	}
	.sc__field {
		position: relative;
		cursor: crosshair;
		/* a finger sliding sideways scrubs; up and down still scrolls the page */
		touch-action: pan-y;
		-webkit-tap-highlight-color: transparent;
		user-select: none;
		-webkit-user-select: none;
		border-radius: 4px;
	}
	.sc__field:focus-visible {
		outline-offset: 6px;
	}
	svg {
		width: 100%;
		height: 100%;
		overflow: visible;
	}
	.sq {
		fill: #34434e;
		transform-box: fill-box;
		transform-origin: center;
		transition:
			scale 140ms var(--ease-out),
			fill var(--dur-ui) var(--ease-out);
	}
	.sq.diff {
		fill: var(--amber);
	}
	.is-live .sq:not(.diff) {
		fill: #56656f;
	}
	.sq--on {
		fill: var(--ink) !important;
		stroke: var(--paper);
		stroke-width: 1.2px;
		paint-order: stroke;
		pointer-events: none;
		filter: drop-shadow(0 2px 3px rgba(22, 34, 43, 0.35));
		transition: none;
	}
	.sq--on.diff {
		fill: var(--c-white) !important;
	}
	.head line {
		stroke: var(--rule-strong);
		transition: stroke var(--dur-ui) var(--ease-out);
	}
	.head text {
		font-size: 11.5px;
		font-weight: 700;
		fill: var(--ink-2);
	}
	.head .cnt {
		font-weight: 500;
		fill: var(--ink-3);
	}
	.head.is-on line {
		stroke: var(--ink);
		stroke-width: 2;
	}
	/* the thin drop line to a label set on the second line */
	.head .lead,
	.head.is-on .lead {
		stroke-width: 1;
	}
	.head.is-on text {
		fill: var(--ink);
	}
	.sc__key {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.4rem 1.2rem;
		margin-top: 0.6rem;
		font-size: 0.8rem;
		color: var(--ink-2);
	}
	.sc__key span {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
	}
	.k {
		width: 0.7rem;
		height: 0.7rem;
		border-radius: 2px;
		background: #34434e;
	}
	.k.diff {
		background: var(--amber);
	}
	.sc__src {
		color: var(--ink-3);
	}
</style>
