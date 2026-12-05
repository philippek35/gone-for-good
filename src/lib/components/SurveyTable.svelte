<!-- Table 3 (CCES): the White × layoffs estimate with the printed standard errors and with the
     county-clustered ones that the authors' code and our replication produce. -->
<script lang="ts">
	import { scaleLinear } from 'd3-scale';
	import { Tween } from 'svelte/motion';
	import Segmented from './Segmented.svelte';
	import { survey } from '#lib/data.ts';
	import { fmt, fmtInt } from '#lib/format.ts';
	import { dur, easeOut } from '#lib/motion.ts';
	import { drawIn } from '#lib/drawin.ts';
	import { hl, pinnedHere } from '#lib/link.svelte.ts';

	type SE = 'printed' | 'cluster';
	let se = $state<SE>('printed');
	let width = $state(640);
	let root: HTMLDivElement | undefined = $state();

	const LABELS = [
		'(1) Basic controls',
		'(2) + county demography and white share',
		'(3) + service-sector layoffs',
		'(4) Outcome: voted at all'
	];
	const rows = survey.map((c, i) => ({
		label: LABELS[i],
		col: c.column,
		turnout: c.column === '(4)',
		printed: c.interaction.full.robust_dof,
		cluster: c.interaction.full.cluster,
		b2: c.interaction.b,
		sePrinted: c.interaction.se_published,
		seCluster: c.interaction.se_clustered,
		starsPrinted: c.interaction.stars_published,
		nobs: c.nobs.group,
		counties: c.counties.group,
		countiesPrinted: c.counties.published
	}));

	const half = new Tween(
		rows.map((r) => 1.96 * r.printed.se),
		{ easing: easeOut }
	);
	$effect(() => {
		half.set(
			rows.map((r) => 1.96 * (se === 'printed' ? r.printed.se : r.cluster.se)),
			{ duration: dur(520) }
		);
	});

	const labelW = $derived(width < 600 ? 0 : 250);
	const RH = $derived(labelW ? 48 : 60);
	const H = $derived(rows.length * RH + 46);
	// Narrow screens: label above its bar, bar shifted down.
	const dy = $derived(labelW ? 0 : 8);
	const x = $derived(
		scaleLinear()
			.domain([-1.4, 1.4])
			.range([labelW + 8, Math.max(width, 280) - 10])
	);
	const ticks = [-1, -0.5, 0, 0.5, 1];
	const sig = (p: number) => (p < 0.05 ? 'Yes' : 'No');
	// the usual convention (the paper's own legend has a typo: "*p < 0.01")
	const stars = (p: number) => (p < 0.01 ? '***' : p < 0.05 ? '**' : p < 0.1 ? '*' : '');

	// numbers in the text about a column light up its row (and the standard error they quote)
	const hot = $derived(hl.key?.match(/^t3c([1-4])_(int_b|b_full|p_printed|p_cluster)$/) ?? null);
	const hotRow = $derived(hot ? Number(hot[1]) - 1 : null);
	const hotSe = $derived(
		hot?.[2] === 'p_printed' ? 'printed' : hot?.[2] === 'p_cluster' ? 'cluster' : null
	);
	// a p-value tapped in this section's text switches the table to the errors it comes from
	$effect(() => {
		if (hotSe && pinnedHere(root)) se = hotSe;
	});
</script>

<div class="sv" bind:this={root}>
	<Segmented
		legend="Standard errors"
		name="sv-se"
		bind:value={se}
		options={[
			{ value: 'printed', label: 'As printed in the paper' },
			{ value: 'cluster', label: 'Clustered by county (our replication)' }
		]}
	/>

	<div class="plot" bind:clientWidth={width}>
		<svg viewBox="0 0 {Math.max(width, 280)} {H}" aria-hidden="true" use:drawIn>
			{#each ticks as t (t)}
				<line class="grid" class:zero={t === 0} x1={x(t)} x2={x(t)} y1="6" y2={H - 34} />
				<text class="tick" x={x(t)} y={H - 14} text-anchor="middle">
					{t === 0 ? '0' : fmt(t, 1)}
				</text>
			{/each}
			{#each rows as r, i (r.col)}
				{@const yy = 24 + i * RH + (r.turnout ? 8 : 0)}
				{@const h = half.current[i]}
				{@const b = r.cluster.b}
				{@const crosses = b - h < 0 && b + h > 0}
				{#if r.turnout}<line
						class="sep"
						x1="0"
						x2={Math.max(width, 280)}
						y1={yy - RH / 2 - 2}
						y2={yy - RH / 2 - 2}
					/>{/if}
				{#if labelW}
					<text class="lab" x="0" y={yy + 4}>{r.label}</text>
				{:else}
					<text class="lab halo" x="0" y={yy - 10}>{r.label}</text>
				{/if}
				<g
					class="m"
					class:turnout={r.turnout}
					class:crosses
					class:hot={hotRow === i}
					style="--i:{i}"
				>
					<line class="ci" x1={x(b - h)} x2={x(b + h)} y1={yy + dy} y2={yy + dy} />
					<line class="cap" x1={x(b - h)} x2={x(b - h)} y1={yy - 6 + dy} y2={yy + 6 + dy} />
					<line class="cap" x1={x(b + h)} x2={x(b + h)} y1={yy - 6 + dy} y2={yy + 6 + dy} />
					<circle cx={x(b)} cy={yy + dy} r="6" />
				</g>
			{/each}
		</svg>
		<p class="axis-note">
			Change in the probability, in percentage points, for one more layoff per 100 workers: white
			respondents compared with non-white respondents in the same county. Bars: 95% intervals
			(estimate ± 1.96 standard errors).
		</p>
	</div>

	<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
	<div class="scroll-x" tabindex="0" role="region" aria-label="Survey results table, scrollable">
		<table class="data-table">
			<caption class="visually-hidden">
				White × manufacturing layoffs, CCES 2016, four models
			</caption>
			<thead>
				<tr>
					<th scope="col">Model</th>
					<th scope="col">Estimate<span class="sub">paper’s stars</span></th>
					<th scope="col" class:hl={se === 'printed'}>Printed std. error (paper)</th>
					<th scope="col" class:hl={se === 'cluster'}>Clustered std. error (our replication)</th>
					<th scope="col">People<span class="sub">counties</span></th>
				</tr>
			</thead>
			<tbody>
				{#each rows as r, i (r.col)}
					<tr class:hot={hotRow === i}>
						<th scope="row">{r.col}<span class="long">{r.label.slice(3)}</span></th>
						<td><b>{fmt(r.b2, 2)}</b><sup>{r.starsPrinted}</sup></td>
						{#each [{ k: 'printed', s: r.sePrinted, f: r.printed }, { k: 'cluster', s: r.seCluster, f: r.cluster }] as c (c.k)}
							{@const st = stars(c.f.p)}
							<td class:hl={se === c.k} class:hot={hotRow === i && hotSe === c.k}>
								({fmt(c.s, 3)})
								<span class="p">{sig(c.f.p)} at 5%</span><span class="p">
									p = {fmt(c.f.p, 3)}
									<span class="st" class:diff={st !== r.starsPrinted}>{st}</span>
									{#if st !== r.starsPrinted}<span class="visually-hidden">
											(the paper prints {r.starsPrinted})
										</span>{/if}
								</span>
							</td>
						{/each}
						<td>
							{fmtInt(r.nobs)}
							<span class="sub">
								{fmtInt(r.counties)}{r.countiesPrinted !== r.counties ? '*' : ''}
							</span>
						</td>
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
</div>

<style>
	.plot {
		margin-top: 1.1rem;
	}
	svg {
		width: 100%;
		height: auto;
		overflow: visible;
		font-family: var(--f-sans);
	}
	.grid {
		stroke: var(--rule);
	}
	.grid.zero {
		stroke: var(--ink);
		stroke-width: 1.5;
	}
	.sep {
		stroke: var(--rule-strong);
		stroke-dasharray: 3 3;
	}
	.tick {
		font-size: 12px;
		fill: var(--ink-3);
		font-variant-numeric: tabular-nums;
	}
	.lab {
		font-size: 13px;
		font-weight: 600;
		fill: var(--ink);
	}
	.halo {
		paint-order: stroke;
		stroke: var(--paper);
		stroke-width: 4px;
		stroke-linejoin: round;
	}
	.m {
		color: var(--c-white);
	}
	.m.turnout {
		color: var(--ink-3);
	}
	.ci {
		stroke: currentColor;
		stroke-width: 3;
		stroke-linecap: round;
		opacity: 0.6;
		transform-box: fill-box;
		transform-origin: center;
		transition: stroke-width var(--dur-ui) var(--ease-out);
	}
	.m.hot .ci {
		stroke-width: 5;
		opacity: 0.85;
	}
	.m.hot circle {
		stroke: var(--amber-soft);
		stroke-width: 4;
	}
	tr.hot th,
	tr.hot td {
		background: color-mix(in srgb, var(--amber-soft) 45%, transparent);
	}
	td.hot {
		box-shadow: inset 0 0 0 2px var(--c-white);
	}
	/* first view: each interval opens out from its estimate */
	svg:global(.pre) .ci {
		transform: scaleX(0);
	}
	svg:global(.pre) .cap {
		opacity: 0;
	}
	svg:global(.pre) circle {
		opacity: 0;
	}
	svg:global(.drawing) .ci {
		transition: transform 700ms var(--ease-out) calc(var(--i) * 90ms);
	}
	svg:global(.drawing) .cap,
	svg:global(.drawing) circle {
		transition: opacity 260ms var(--ease-out) calc(var(--i) * 90ms);
	}
	.cap {
		stroke: currentColor;
		stroke-width: 2;
	}
	.m.crosses:not(.turnout) .ci,
	.m.crosses:not(.turnout) .cap {
		stroke-dasharray: 4 3;
	}
	circle {
		fill: currentColor;
		stroke: var(--paper);
		stroke-width: 2;
	}
	.axis-note {
		font-family: var(--f-sans);
		font-size: 0.8rem;
		color: var(--ink-3);
		margin: 0.2rem 0 1.1rem;
		max-width: 46rem;
	}
	.hl {
		background: #f7ebc3;
		transition: background-color var(--dur-ui) var(--ease-out);
	}
	.p,
	.sub {
		display: block;
		font-size: 0.75rem;
		color: var(--ink-3);
		white-space: nowrap;
	}
	@media (max-width: 599px) {
		.long {
			display: none;
		}
	}
	th .sub {
		font-weight: 400;
	}
	sup {
		font-size: 0.7em;
		width: 1.6em;
		display: inline-block;
		text-align: left;
	}
	/* the stars this standard error would give; marked where the paper prints others */
	.st {
		display: inline-block;
		min-width: 1.9em;
		margin-left: 0.2em;
		padding: 0 0.2em;
		border-radius: 3px;
		color: var(--ink);
		font-weight: 700;
	}
	.st.diff {
		background: var(--bad-soft);
		color: var(--bad);
	}
</style>
