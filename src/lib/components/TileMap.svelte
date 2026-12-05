<!-- State tile map, ported from the PS3/PS4 build (js/tilemap.js) with the same behaviour,
     colours and caption. County averages from the authors' county file; each state keeps
     its tile in all views. -->
<script lang="ts">
	import { interpolateRgbBasis } from 'd3-interpolate';
	import { scaleSequential, scaleLinear, scalePoint } from 'd3-scale';
	import { max as d3max } from 'd3-array';
	import { line as d3line } from 'd3-shape';
	import { rgb } from 'd3-color';
	import Segmented from './Segmented.svelte';
	import { states, type StateRow } from '#lib/data.ts';
	import { fmt, fmtInt } from '#lib/format.ts';
	import { GRID, inkOn, isMoveKey, nextTile } from '#lib/grid.ts';
	import { pick } from '#lib/pick.svelte.ts';
	import { drawIn } from '#lib/drawin.ts';
	import { tick } from '#lib/haptics.ts';
	import { play, hover, settle, unsettle } from '#lib/sound.svelte.ts';

	type Metric = 'layoffs_all' | 'layoffs_white' | 'layoffs_nonwhite' | 'dem_change';
	type Year = '2008' | '2012' | '2016';

	const MEASURES: Record<Metric, string> = {
		layoffs_all: 'Manufacturing layoffs',
		layoffs_white: 'Manufacturing layoffs of white workers',
		layoffs_nonwhite: 'Manufacturing layoffs of non-white workers',
		dem_change: 'Democratic two-party vote swing'
	};
	const SHORT: Record<Metric, string> = {
		layoffs_all: 'All layoffs',
		layoffs_white: 'White workers',
		layoffs_nonwhite: 'Non-white workers',
		dem_change: 'Democratic swing (pts)'
	};
	const YEARS: Year[] = ['2008', '2012', '2016'];
	const NATIONAL = 'US';
	const STEP = 40;
	const BOX = 37;
	const COLORS = { dem: '#2a5db0', rep: '#c23b2e' };
	const amber = interpolateRgbBasis(['#f6efdb', '#f7d573', '#efb225', '#b67913', '#704605']);
	const swing = interpolateRgbBasis([COLORS.rep, '#e5a295', '#efede4', '#a4bce1', COLORS.dem]);

	let metric = $state<Metric>('layoffs_all');
	let year = $state<Year>('2016');
	let compareWith = $state(NATIONAL);
	// The selected state is shared with the cover map.
	const selected = $derived(pick.code);
	$effect(() => {
		if (compareWith === pick.code) compareWith = NATIONAL;
	});
	let width = $state(600);
	let compareOpen = $state(false);
	let tip = $state<{ x: number; y: number; s: StateRow } | null>(null);
	let svgEl: SVGSVGElement | undefined = $state();
	let wrapEl: HTMLDivElement | undefined = $state();

	const catalog = [...states.years['2016'].states].sort((a, b) => a.name.localeCompare(b.name));
	const banks: Record<string, Map<string, StateRow>> = {};
	for (const y of YEARS) {
		const m = new Map(states.years[y].states.map((s) => [s.postal, s] as [string, StateRow]));
		m.set(NATIONAL, {
			...(states.years[y].national as StateRow),
			name: 'US county average',
			postal: NATIONAL
		});
		banks[y] = m;
	}
	const scales = Object.fromEntries(
		(Object.keys(MEASURES) as Metric[]).map((m) => {
			const finite = YEARS.flatMap((y) => states.years[y].states.map((s) => s[m])).filter(
				(v): v is number => Number.isFinite(v)
			);
			const high = d3max(finite, (v) => Math.abs(v)) ?? 1;
			const low = m === 'dem_change' ? -high : 0;
			return [
				m,
				scaleSequential(m === 'dem_change' ? swing : amber)
					.domain([low, high])
					.clamp(true)
			];
		})
	) as unknown as Record<Metric, (v: number) => string>;

	const rows = $derived(states.years[year].states);
	const scale = $derived(scales[metric]);
	const small = $derived(width < 408);
	const unit = $derived(metric === 'dem_change' ? 'percentage points' : 'per 100 workers');
	const period = $derived(`${Number(year) - 4}–${Number(year) - 1}`);
	const title = $derived(
		metric === 'dem_change'
			? `Democratic two-party vote swing, ${Number(year) - 4} to ${year} (percentage points)`
			: `${MEASURES[metric]} per 100 workers, ${period}`
	);
	const sel = $derived(banks[year].get(selected)!);
	const other = $derived(banks[year].get(compareWith)!);
	const national = $derived(states.years[year].national);
	const ranked = $derived(
		rows
			.filter((s) => Number.isFinite(s[metric]))
			.sort((a, b) => (b[metric] as number) - (a[metric] as number))
	);
	const hasMissing = $derived(rows.some((s) => !Number.isFinite(s[metric])));
	const legend = $derived.by(() => {
		const dom = (scale as unknown as { domain(): number[] }).domain();
		const [lo, hi] = dom;
		const stops = Array.from({ length: 9 }, (_, i) => scale(lo + ((hi - lo) * i) / 8)).join(', ');
		return { lo, hi, stops };
	});

	function ink(fill: string) {
		const c = rgb(fill);
		return inkOn(c.r, c.g, c.b);
	}
	const valueText = (v: number | null | undefined, d = 1) =>
		Number.isFinite(v) ? fmt(v as number, d) : 'No data';
	const fillOf = (s: StateRow) =>
		Number.isFinite(s[metric]) ? scale(s[metric] as number) : 'url(#tile-missing)';
	const inkOf = (s: StateRow) =>
		Number.isFinite(s[metric]) ? ink(scale(s[metric] as number)) : '#fff';

	function choose(code: string) {
		if (swept) {
			// the click that ends a slide across the map: the slide already chose
			swept = false;
			return;
		}
		if (compareWith === code) compareWith = NATIONAL;
		pick.code = code;
		compareOpen = true;
		tip = null;
		play('tick');
	}

	// Slide a finger (or drag with the button held) across the map: each tile passed over
	// becomes the selected state, with a light tick under the finger on phones.
	let down = $state(false);
	let swept = false;
	let startCode: string | null = null;
	function stateAt(e: PointerEvent) {
		const el = document.elementFromPoint(e.clientX, e.clientY);
		return (el?.closest('[data-state]') as SVGGElement | null)?.dataset.state ?? null;
	}
	function sweepStart(e: PointerEvent) {
		if (e.button !== 0) return;
		down = true;
		swept = false;
		startCode = stateAt(e);
	}
	function sweep(e: PointerEvent) {
		if (!down) return;
		const code = stateAt(e);
		if (!code || code === pick.code) return;
		// jitter inside the tile first pressed is still a click
		if (!swept && code === startCode) return;
		swept = true;
		if (compareWith === code) compareWith = NATIONAL;
		pick.code = code;
		if (e.pointerType === 'touch') tick();
		settle('tick', pitchOf(banks[year].get(code)!));
	}
	function sweepEnd() {
		down = false;
	}

	const codes = catalog.map((c) => c.postal);
	function navigate(event: KeyboardEvent, s: StateRow) {
		if (event.key === 'Enter' || event.key === ' ') {
			event.preventDefault();
			choose(s.postal);
			return;
		}
		if (!isMoveKey(event.key)) return;
		event.preventDefault();
		const next = nextTile(s.postal, event.key, codes);
		if (next) svgEl?.querySelector<SVGGElement>(`[data-state="${next}"]`)?.focus();
	}

	// pitch of a state's click: lower for more layoffs, or for a bigger Democratic loss
	function pitchOf(s: StateRow) {
		const v = s[metric];
		if (!Number.isFinite(v)) return 1;
		const [lo, hi] = (scale as unknown as { domain(): number[] }).domain();
		const t = metric === 'dem_change' ? ((v as number) - lo) / (hi - lo) : 1 - (v as number) / hi;
		return 0.65 * (1.5 / 0.65) ** Math.min(1, Math.max(0, t));
	}

	function showTip(e: PointerEvent, s: StateRow) {
		if (e.pointerType === 'touch' || !wrapEl) return;
		if (tip?.s !== s) hover('tick', pitchOf(s));
		const r = wrapEl.getBoundingClientRect();
		tip = { x: e.clientX - r.left, y: e.clientY - r.top, s };
	}

	// trend panel
	const trend = $derived.by(() => {
		const series = [
			{ code: selected, key: 'pin' },
			{ code: compareWith, key: 'reference' }
		].map(({ code, key }) => ({
			code,
			key,
			name: banks['2016'].get(code)!.name,
			points: YEARS.map((y) => ({
				year: y,
				value: banks[y].get(code)![metric] as number | null,
				n: banks[y].get(code)!.n_valid[metric]
			}))
		}));
		const finite = series
			.flatMap((s) => s.points.map((p) => p.value))
			.filter((v): v is number => Number.isFinite(v));
		const low = Math.min(0, ...finite);
		const high = Math.max(0, ...finite);
		const x = scalePoint<string>()
			.domain(YEARS)
			.range([200 / 6, (200 * 5) / 6]);
		const y = scaleLinear()
			.domain(high === low ? [low, low + 1] : [low, high])
			.nice()
			.range([57, 8]);
		const path = d3line<{ year: string; value: number | null }>()
			.defined((p) => Number.isFinite(p.value))
			.x((p) => x(p.year)!)
			.y((p) => y(p.value as number));
		return { series, x, y, path };
	});
</script>

<div class="tm">
	<div class="tm__controls" role="group" aria-label="Map options">
		<Segmented
			legend="Show"
			name="tm-var"
			bind:value={metric}
			options={[
				{ value: 'layoffs_all', label: 'All layoffs' },
				{ value: 'layoffs_white', label: 'White workers’ layoffs' },
				{ value: 'layoffs_nonwhite', label: 'Non-white workers’ layoffs' },
				{ value: 'dem_change', label: 'Change in Democratic share' }
			]}
		/>
		<Segmented
			legend="Election"
			name="tm-year"
			bind:value={year}
			options={YEARS.map((y) => ({ value: y, label: y }))}
		/>
	</div>

	<div class="tm__grid">
		<div class="tm__map">
			<p class="tm__title" aria-live="polite">{title}</p>
			<div class="tm__svg" bind:clientWidth={width} bind:this={wrapEl}>
				<svg
					bind:this={svgEl}
					viewBox="0 0 441 321"
					role="group"
					aria-label="State tiles. Arrow keys move between states. Enter or Space selects a state."
					class:sweeping={down}
					use:drawIn
					onpointerdown={sweepStart}
					onpointermove={sweep}
					onpointerup={sweepEnd}
					onpointercancel={sweepEnd}
					onpointerleave={sweepEnd}
				>
					<defs>
						<pattern id="tile-missing" patternUnits="userSpaceOnUse" width="7" height="7">
							<rect width="7" height="7" fill="#384650" />
							<path d="M-2 2l4-4 M0 7l7-7 M5 9l4-4" stroke="#667781" stroke-width="1" />
						</pattern>
					</defs>
					{#each rows as s (s.postal)}
						{@const isSel = s.postal === selected}
						<g
							class="tile"
							class:is-selected={isSel}
							role="button"
							data-state={s.postal}
							tabindex={isSel ? 0 : -1}
							aria-pressed={isSel}
							aria-label="{s.postal}{small
								? ''
								: ' ' +
									(Number.isFinite(s[metric])
										? fmt(s[metric] as number, 1)
										: '—')}: {s.name}, {valueText(s[metric], 2)}{Number.isFinite(s[metric])
								? ' ' + unit
								: ''}, {fmtInt(s.n_valid[metric])} counties with data"
							transform="translate({GRID[s.postal][0] * STEP + 2},{GRID[s.postal][1] * STEP + 2})"
							style="--c:{GRID[s.postal][0] + GRID[s.postal][1] * 0.35}"
							onclick={() => choose(s.postal)}
							onkeydown={(e) => navigate(e, s)}
							onpointerenter={(e) => showTip(e, s)}
							onpointermove={(e) => showTip(e, s)}
							onpointerleave={() => {
								tip = null;
								unsettle();
							}}
						>
							<g class="tile__in">
								<rect class="tile-bg" width={BOX} height={BOX} rx="2" fill={fillOf(s)} />
								<rect
									class="tile-ring"
									x="-0.6"
									y="-0.6"
									width={BOX + 1.2}
									height={BOX + 1.2}
									rx="2.5"
								/>
								<!-- One text element, so the visible text reads "AL 9.2" (matches the accessible name). -->
								<text text-anchor="middle" fill={inkOf(s)}>
									<tspan
										class="tile__code"
										x={BOX / 2}
										y={small ? 23.5 : 17}
										font-size={small ? 15 : 12.5}
									>
										{s.postal}
									</tspan>{#if !small}{' '}<tspan
											class="tile__val"
											x={BOX / 2}
											y="29"
											font-size="9.4"
										>
											{Number.isFinite(s[metric]) ? fmt(s[metric] as number, 1) : '—'}
										</tspan>{/if}
								</text>
							</g>
						</g>
					{/each}
					<!-- one frame that glides from tile to tile as the selection moves -->
					<rect
						class="sel-ring"
						width={BOX + 1.2}
						height={BOX + 1.2}
						rx="2.5"
						style="transform: translate({GRID[selected][0] * STEP + 1.4}px, {GRID[selected][1] *
							STEP +
							1.4}px)"
					/>
				</svg>
				{#if tip}
					<div class="tip" style="left:{tip.x}px; top:{tip.y}px" aria-hidden="true">
						<strong>{tip.s.name}</strong>
						{valueText(tip.s[metric], 2)}{Number.isFinite(tip.s[metric]) ? ' ' + unit : ''}<br
						/>{fmtInt(tip.s.n_valid[metric])} counties with data
					</div>
				{/if}
			</div>
			<div class="legend num">
				<span class="legend__pair">
					{fmt(legend.lo, 1)}<span
						class="ramp"
						style="background:linear-gradient(90deg, {legend.stops})"
					></span>{fmt(legend.hi, 1)}
				</span>
				{#if hasMissing}<span class="legend__missing"><i></i>No data</span>{/if}
				{#if metric === 'dem_change'}<span>
						Democrats lost ground in red and gained in blue.
					</span>{/if}
			</div>
			<p class="tm__caption" aria-live="polite">
				{#if !Number.isFinite(sel[metric])}
					<strong>{sel.name}</strong> has no data for this measure.
				{:else}
					{@const nv = sel.n_valid[metric]}
					{@const counties =
						nv === 1
							? 'a single county’s figure'
							: `the plain average of ${fmtInt(nv)} county figures`}
					<strong>{sel.name}: {valueText(sel[metric], 1)}.</strong>
					{#if metric === 'dem_change'}
						This is {counties}: each county’s change in the Democratic share of the two-party vote
						from {Number(year) - 4} to {year}, in percentage points. Every county counts once, so it
						is not the statewide result.
					{:else}
						This is {counties}: each county’s manufacturing layoffs{metric === 'layoffs_white'
							? ' of white workers'
							: metric === 'layoffs_nonwhite'
								? ' of non-white workers'
								: ''} over {period} for every 100 workers. Every county counts once, rural or big city.
						<span class="fine">Click a tile, or drag across the map, to read another state.</span>
						<span class="coarse">
							Tap a tile, or slide a finger across the map, to read another state.
						</span>
					{/if}
				{/if}
			</p>
		</div>

		<aside class="tm__side" aria-label="Highest and lowest states">
			<p class="label">Highest</p>
			<ol class="rank num">
				{#each ranked.slice(0, 5) as s (s.postal)}<li>
						<span>{s.name}</span><b>{fmt(s[metric] as number, 2)}</b>
					</li>{/each}
			</ol>
			<p class="label">Lowest</p>
			<ol class="rank num">
				{#each ranked.slice(-5).reverse() as s (s.postal)}<li>
						<span>{s.name}</span><b>{fmt(s[metric] as number, 2)}</b>
					</li>{/each}
			</ol>
			<p class="side-note">
				Across {fmtInt(national.n_valid[metric])} counties with data, the average was {fmt(
					national[metric] as number,
					2
				)}
				{unit}.
			</p>
		</aside>
	</div>

	<details class="drawer" bind:open={compareOpen}>
		<summary>Compare a state across elections</summary>
		<div class="compare">
			<div class="compare__controls">
				<label>
					Selected state
					<select value={selected} onchange={(e) => choose(e.currentTarget.value)}>
						{#each catalog as s (s.postal)}<option value={s.postal}>{s.name}</option>{/each}
					</select>
				</label>
				<p class="compare__value num">
					<strong>{valueText(sel[metric], 2)}</strong>
					<span>
						{metric === 'dem_change' ? 'percentage-point swing' : 'layoffs per 100 workers'}
					</span>
				</p>
				<p class="side-note">
					{fmtInt(sel.n_valid[metric])}
					{sel.n_valid[metric] === 1 ? 'county' : 'counties'} with data
				</p>
				<label>
					Compare with
					<select bind:value={compareWith}>
						<option value={NATIONAL}>US county average</option>
						{#each catalog as s (s.postal)}<option
								value={s.postal}
								disabled={s.postal === selected}
							>
								{s.name}
							</option>{/each}
					</select>
				</label>
				<p class="side-note">
					{valueText(other[metric], 2)}{Number.isFinite(other[metric]) ? ' ' + unit : ''} · {fmtInt(
						other.n_valid[metric]
					)}
					{other.n_valid[metric] === 1 ? 'county' : 'counties'}
				</p>
			</div>
			<div class="trend">
				<svg viewBox="0 0 200 62" class="trend__svg" aria-hidden="true">
					<line class="trend__now" x1={trend.x(year)} x2={trend.x(year)} y1="3" y2="60" />
					<line class="trend__zero" x1="5" x2="194" y1={trend.y(0)} y2={trend.y(0)} />
					{#each [...trend.series].reverse() as s (s.key)}
						<g class={s.key}>
							<path d={trend.path(s.points) ?? ''} />
							{#each s.points.filter((p) => Number.isFinite(p.value)) as p (p.year)}
								<circle
									cx={trend.x(p.year)}
									cy={trend.y(p.value as number)}
									r={p.year === year ? 3.8 : 2.5}
								/>
							{/each}
						</g>
					{/each}
				</svg>
				<table class="trend__table num">
					<caption class="visually-hidden">{MEASURES[metric]}, {unit}, by election year</caption>
					<thead>
						<tr>
							<th scope="col"><span class="visually-hidden">Area</span></th>
							{#each YEARS as y (y)}<th scope="col" class:now={y === year}>{y}</th>{/each}
						</tr>
					</thead>
					<tbody>
						{#each trend.series as s (s.key)}
							<tr class={s.key}>
								<th scope="row">
									<span aria-hidden="true">{s.code}</span><span class="visually-hidden">
										{s.name}
									</span>
								</th>
								{#each s.points as p (p.year)}
									<td class:now={p.year === year} title="{fmtInt(p.n)} counties with data">
										{Number.isFinite(p.value) ? fmt(p.value as number, 1) : '—'}
									</td>
								{/each}
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		</div>
	</details>

	<details class="drawer">
		<summary>Show the numbers as a table</summary>
		<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
		<div class="scroll-x" tabindex="0" role="region" aria-label="State data, scrollable">
			<table class="data-table">
				<caption class="tm__tcap">{title}. County counts refer to the selected measure.</caption>
				<thead>
					<tr>
						<th scope="col">State</th>
						<th scope="col">Counties with data</th>
						{#each Object.keys(SHORT) as k (k)}<th scope="col" class:active={k === metric}>
								{SHORT[k as Metric]}
							</th>{/each}
					</tr>
				</thead>
				<tbody>
					{#each [...rows].sort((a, b) => a.name.localeCompare(b.name)) as s (s.postal)}
						<tr>
							<th scope="row">{s.name}</th>
							<td>{s.n_valid[metric]}</td>
							{#each Object.keys(SHORT) as k (k)}<td class:active={k === metric}>
									{valueText(s[k as Metric], 2)}
								</td>{/each}
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	</details>
</div>

<style>
	.tm__controls {
		display: flex;
		flex-wrap: wrap;
		gap: 1rem 2rem;
		margin-bottom: 1.4rem;
	}
	.tm__grid {
		display: grid;
		gap: 1.5rem 2.5rem;
	}
	@media (min-width: 820px) {
		.tm__grid {
			grid-template-columns: minmax(0, 3fr) minmax(12rem, 1fr);
		}
	}
	.tm__title {
		font-family: var(--f-sans);
		font-weight: 650;
		font-size: 0.95rem;
		margin-bottom: 0.6rem;
	}
	.tm__svg {
		position: relative;
	}
	.tm__svg svg {
		width: 100%;
		height: auto;
		overflow: visible;
		font-family: var(--f-sans);
	}
	.tm__svg svg {
		touch-action: pan-y;
		-webkit-user-select: none;
		user-select: none;
	}
	.tile {
		cursor: pointer;
		outline: none;
		-webkit-tap-highlight-color: transparent;
	}
	/* while sliding, the tiles do not press in; the frame does the talking */
	.sweeping .tile:active .tile__in {
		transform: none;
	}
	/* press feedback: the tile gives a little under the pointer */
	.tile__in {
		transform-box: fill-box;
		transform-origin: center;
		transition: transform var(--dur-press) var(--ease-out);
	}
	.tile:active .tile__in {
		transform: scale(0.92);
	}
	.tile-bg {
		stroke: var(--paper);
		stroke-width: 2;
		transition: fill 380ms ease;
	}
	.tile-ring {
		fill: none;
		stroke: none;
	}
	.tile text {
		pointer-events: none;
		font-weight: 700;
	}
	.tile .tile__val {
		font-weight: 500;
	}
	.tile:focus-visible .tile-ring {
		stroke: var(--focus);
		stroke-width: 2.8px;
		stroke-dasharray: 4 2;
	}
	@media (hover: hover) and (pointer: fine) {
		.tile:hover .tile-ring {
			stroke: var(--ink);
			stroke-width: 2px;
		}
	}
	.sel-ring {
		fill: none;
		stroke: var(--ink);
		stroke-width: 2.8px;
		pointer-events: none;
		transition: transform var(--dur-ui) var(--ease-out);
	}
	/* first view: the tiles settle in from west to east */
	svg:global(.pre) .tile__in {
		opacity: 0;
		transform: translateY(8px) scale(0.86);
	}
	svg:global(.pre) .sel-ring {
		opacity: 0;
	}
	svg:global(.drawing) .tile__in {
		transition:
			transform 560ms var(--ease-out) calc(var(--c) * 32ms),
			opacity 360ms var(--ease-out) calc(var(--c) * 32ms);
	}
	svg:global(.drawing) .sel-ring {
		transition: opacity 300ms var(--ease-out) 520ms;
	}
	.tip {
		position: absolute;
		z-index: 5;
		transform: translate(12px, -110%);
		pointer-events: none;
		padding: 0.45rem 0.6rem;
		background: var(--ink);
		color: var(--paper);
		font-family: var(--f-sans);
		font-size: 0.8rem;
		line-height: 1.4;
		border-radius: 4px;
		white-space: nowrap;
		font-variant-numeric: tabular-nums;
	}
	.tip strong {
		display: block;
	}
	.legend {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.4rem 1rem;
		margin-top: 0.7rem;
		font-family: var(--f-sans);
		font-size: 0.8rem;
		color: var(--ink-2);
	}
	.legend__pair,
	.legend__missing {
		display: inline-flex;
		align-items: center;
		gap: 0.45rem;
	}
	.ramp {
		width: clamp(5rem, 13vw, 12rem);
		height: 9px;
	}
	.legend__missing i {
		width: 14px;
		height: 14px;
		background: repeating-linear-gradient(135deg, #384650 0 3px, #87969a 4px, #384650 5px);
	}
	/* the readout: set like a figure caption, under a hairline rule */
	.tm__caption {
		margin-top: 0.9rem;
		padding-top: 0.7rem;
		border-top: 1px solid var(--rule);
		color: var(--ink-2);
		font-family: var(--f-sans);
		font-size: 0.92rem;
		line-height: 1.5;
		max-width: 60ch;
	}
	.tm__caption strong {
		color: var(--ink);
		font-variant-numeric: tabular-nums;
	}
	.tm__side .label {
		margin: 0.2rem 0 0.3rem;
	}
	.rank {
		list-style: none;
		padding: 0;
		margin: 0 0 1.1rem;
		font-family: var(--f-sans);
		font-size: 0.88rem;
	}
	.rank li {
		display: flex;
		justify-content: space-between;
		gap: 0.8rem;
		border-bottom: 1px solid var(--rule);
		padding: 0.24rem 0;
	}
	.side-note {
		font-family: var(--f-sans);
		font-size: 0.8rem;
		line-height: 1.45;
		color: var(--ink-2);
	}
	.drawer {
		border-top: 1px solid var(--rule-strong);
		margin-top: 1.1rem;
		font-family: var(--f-sans);
	}
	.drawer:last-child {
		border-bottom: 1px solid var(--rule-strong);
		margin-top: 0;
	}
	.drawer summary {
		cursor: pointer;
		font-size: 0.92rem;
		font-weight: 650;
		padding: 0.7rem 0;
	}
	.drawer::details-content {
		block-size: 0;
		overflow: clip;
		transition:
			block-size var(--dur-state) var(--ease-out),
			content-visibility var(--dur-state) allow-discrete;
	}
	.drawer[open]::details-content {
		block-size: auto;
	}
	.compare {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		align-items: center;
		gap: 1.3rem;
		max-width: 42rem;
		padding: 0.4rem 0 1.1rem;
	}
	@media (max-width: 600px) {
		.compare {
			grid-template-columns: minmax(0, 1fr);
		}
	}
	.compare__controls label {
		display: block;
		font-size: 0.82rem;
		font-weight: 650;
	}
	.compare__controls select {
		display: block;
		width: 100%;
		margin-top: 0.3rem;
		padding: 0.45rem;
		font: inherit;
		font-size: 0.94rem;
		color: var(--ink);
		background: var(--paper);
		border: 1px solid var(--rule-strong);
		border-radius: 3px;
	}
	.compare__value {
		margin: 0.5rem 0 0;
	}
	.compare__value strong {
		font: 700 2.1rem/1 var(--f-display);
	}
	.compare__value span {
		font-size: 0.86rem;
	}
	.compare__controls .side-note {
		margin: 0.25rem 0 0.7rem;
	}
	.trend__svg {
		width: calc(100% - 2.6rem);
		margin-left: 2.6rem;
		overflow: visible;
	}
	.trend__now {
		stroke: #61707a;
		stroke-dasharray: 2 3;
	}
	.trend__zero {
		stroke: var(--rule-strong);
	}
	.trend__svg path {
		fill: none;
		stroke: currentColor;
		stroke-width: 2.4;
	}
	.trend__svg .pin,
	.trend__table .pin {
		color: #795100;
	}
	.trend__svg .reference,
	.trend__table .reference {
		color: #315b78;
	}
	.trend__svg .pin circle {
		fill: currentColor;
	}
	.trend__svg .reference circle {
		fill: var(--paper);
		stroke: currentColor;
		stroke-width: 1.7;
	}
	.trend__svg .reference path {
		stroke-dasharray: 5 3;
	}
	.trend__table {
		width: 100%;
		border-collapse: collapse;
		table-layout: fixed;
		font-size: 0.8rem;
	}
	.trend__table th,
	.trend__table td {
		text-align: center;
		padding: 0.08rem 0;
	}
	.trend__table thead th:first-child {
		width: 2.6rem;
	}
	.trend__table tbody th {
		text-align: left;
	}
	.trend__table tbody th::before {
		content: '';
		display: inline-block;
		width: 0.8rem;
		margin-right: 0.2rem;
		border-top: 2px solid;
		vertical-align: middle;
	}
	.trend__table .reference th::before {
		border-top-style: dashed;
	}
	.trend__table .now {
		font-weight: 750;
	}
	.active {
		background: #f7ebc3;
	}
	.tm__tcap {
		font-weight: 650;
		padding: 0.6rem 0;
		line-height: 1.45;
		font-size: 0.86rem;
	}
</style>
