<!-- Dynamic results table: the paper's county models (Table 2; Table 6 cols 3-4) next to our replication. -->
<script lang="ts">
	import { scaleLinear } from 'd3-scale';
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import Segmented from './Segmented.svelte';
	import { county } from '#lib/data.ts';
	import { fmt, fmtInt } from '#lib/format.ts';
	import { dur, easeOut } from '#lib/motion.ts';

	type Election = '2016' | '2012' | '2008';
	type Whose = 'all' | 'split';
	type Ctrl = 'Baseline' | '+ white population share' | '+ white share + service layoffs';

	let election = $state<Election>('2016');
	let whose = $state<Whose>('split');
	let ctrl = $state<Ctrl>('Baseline');
	let width = $state(640);

	$effect(() => {
		if (election !== '2016') {
			whose = 'split';
		}
	});

	const spec = $derived(
		election === '2016'
			? county.find((c) => c.election === '2016' && c.whose === whose && c.label === ctrl)!
			: county.find((c) => c.election === election)!
	);

	const TERM = {
		all: { label: 'All workers’ layoffs', color: 'var(--ink)' },
		white: { label: 'White workers’ layoffs', color: 'var(--c-white)' },
		nonwhite: { label: 'Non-white workers’ layoffs', color: 'var(--c-nonwhite)' }
	} as const;

	// one tweened slot per term, so dots slide between specifications
	const slots = {
		all: new Tween({ b: -0.066, se: 0.019, on: 0 }, { easing: easeOut }),
		white: new Tween({ b: -0.234, se: 0.033, on: 1 }, { easing: easeOut }),
		nonwhite: new Tween({ b: 0.185, se: 0.034, on: 1 }, { easing: easeOut })
	};
	$effect(() => {
		for (const term of ['all', 'white', 'nonwhite'] as const) {
			const r = spec.rows.find((x) => x.term === term);
			// untrack: with reduced motion the tween updates at once, and reading it here would loop
			const cur = untrack(() => slots[term].current);
			slots[term].set(r ? { b: r.published.b, se: r.published.se, on: 1 } : { ...cur, on: 0 }, {
				duration: dur(r ? 360 : 180)
			});
		}
	});

	const M = { left: 12, right: 12 };
	const x = $derived(
		scaleLinear()
			.domain([-0.35, 0.3])
			.range([M.left, Math.max(width, 280) - M.right])
	);
	const ticks = [-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3];
	const rowsShown = $derived(spec.rows.map((r) => r.term));
	const same = (a: number, b: number) => Math.abs(a - b) < 1e-9;
</script>

<div class="ct">
	<div class="ct__controls">
		<Segmented
			legend="Election"
			name="ct-election"
			bind:value={election}
			options={[
				{ value: '2016', label: '2016' },
				{ value: '2012', label: '2012' },
				{ value: '2008', label: '2008' }
			]}
		/>
		<Segmented
			legend="Whose layoffs"
			name="ct-whose"
			bind:value={whose}
			options={[
				{ value: 'all', label: 'All workers', disabled: election !== '2016' },
				{ value: 'split', label: 'Split by race' }
			]}
		/>
		<Segmented
			legend="Extra controls"
			name="ct-ctrl"
			bind:value={ctrl}
			options={[
				{ value: 'Baseline', label: 'None', disabled: election !== '2016' },
				{
					value: '+ white population share',
					label: '+ White population share',
					disabled: election !== '2016'
				},
				{
					value: '+ white share + service layoffs',
					label: '+ White share and service layoffs',
					disabled: election !== '2016'
				}
			]}
		/>
	</div>

	<div class="strip" bind:clientWidth={width}>
		<svg viewBox="0 0 {Math.max(width, 280)} 112" aria-hidden="true">
			{#each ticks as t (t)}
				<line class="grid" class:zero={t === 0} x1={x(t)} x2={x(t)} y1="6" y2="86" />
				<text class="tick" x={x(t)} y="104" text-anchor="middle">{t === 0 ? '0' : fmt(t, 1)}</text>
			{/each}
			{#each ['white', 'nonwhite', 'all'] as const as term, i (term)}
				{@const s = slots[term].current}
				{@const yy = term === 'all' ? 46 : term === 'white' ? 30 : 62}
				<g class="mark" style="opacity:{s.on}; color:{TERM[term].color}">
					<line class="ci" x1={x(s.b - 1.96 * s.se)} x2={x(s.b + 1.96 * s.se)} y1={yy} y2={yy} />
					<circle cx={x(s.b)} cy={yy} r="6.5" />
				</g>
			{/each}
		</svg>
		<p class="strip__axis">
			<span>← Democrats lost ground</span><span>Democrats gained →</span>
		</p>
	</div>

	<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
	<div class="scroll-x" tabindex="0" role="region" aria-label="Table 2, scrollable">
		<table class="data-table ct__table">
			<caption class="visually-hidden">
				{spec.election} election, county level: paper and our replication. Change in Democratic share,
				in points, for one more layoff per 100 workers.
			</caption>
			<thead>
				<tr>
					<th scope="col">Layoffs</th>
					<th scope="col">Paper</th>
					<th scope="col">Our replication</th>
					<th scope="col">Same?</th>
				</tr>
			</thead>
			<tbody>
				{#each spec.rows as r (r.term)}
					<tr>
						<th scope="row">
							<i class="key" style="background:{TERM[r.term].color}"></i>{TERM[r.term].label}
						</th>
						<td class="est">
							<b>{fmt(r.published.b, 3)}</b><sup>{r.published.stars}</sup>
							<span class="se">({fmt(r.published.se, 3)})</span>
						</td>
						<td class="est">
							<b>{fmt(r.group.b, 3)}</b><sup>{r.group.stars}</sup>
							<span class="se">({fmt(r.group.se, 3)})</span>
						</td>
						<td class="ok">
							{same(r.published.b, r.group.b) &&
							same(r.published.se, r.group.se) &&
							r.published.stars === r.group.stars
								? '✓ Yes'
								: 'No'}
						</td>
					</tr>
				{/each}
				<tr class="meta">
					<th scope="row">Counties</th>
					<td class="est">{fmtInt(spec.nobs.published)}</td>
					<td class="est">{fmtInt(spec.nobs.group)}</td>
					<td class="ok">{same(spec.nobs.published, spec.nobs.group) ? '✓ Yes' : 'No'}</td>
				</tr>
			</tbody>
		</table>
	</div>
	<p class="ct__read" aria-live="polite">
		{#each spec.rows as r, i (r.term)}
			{#if i > 0}{' '}{/if}<span>
				<strong
					style="color:{r.term === 'white'
						? 'var(--c-white-ink)'
						: r.term === 'nonwhite'
							? 'var(--c-nonwhite-ink)'
							: 'var(--ink)'}"
				>
					{TERM[r.term].label}:
				</strong>
				one more per 100 workers goes with a Democratic share {fmt(Math.abs(r.published.b), 3)} points
				{r.published.b < 0 ? 'lower' : 'higher'}.
			</span>
		{/each}
		<span class="src">
			Paper: {spec.source.paper}. Ours: group {spec.source.group}. Models include state fixed
			effects{spec.election === '2016'
				? ', unemployment and demographic controls'
				: ' and the controls listed in the paper'}.
		</span>
	</p>
</div>

<style>
	.ct__controls {
		display: flex;
		flex-wrap: wrap;
		gap: 1rem 2rem;
		margin-bottom: 1.2rem;
	}
	.strip svg {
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
	.tick {
		font-size: 12px;
		fill: var(--ink-3);
		font-variant-numeric: tabular-nums;
	}
	.mark .ci {
		stroke: currentColor;
		stroke-width: 3;
		stroke-linecap: round;
		opacity: 0.55;
	}
	.mark circle {
		fill: currentColor;
		stroke: var(--paper);
		stroke-width: 2;
	}
	.strip__axis {
		display: flex;
		justify-content: space-between;
		font-family: var(--f-sans);
		font-size: 0.78rem;
		color: var(--ink-3);
		margin: 0.1rem 0 1rem;
	}
	.ct__table .est {
		white-space: nowrap;
	}
	.ct__table .se {
		display: block;
		color: var(--ink-2);
		font-size: 0.9em;
	}
	.ct__table sup {
		font-size: 0.7em;
		width: 1.6em;
		display: inline-block;
		text-align: left;
	}
	.ct__table .ok {
		color: var(--ink-2);
		white-space: nowrap;
	}
	.ct__table .meta th,
	.ct__table .meta td {
		color: var(--ink-2);
		font-weight: 400;
	}

	.key {
		display: inline-block;
		width: 0.6rem;
		height: 0.6rem;
		border-radius: 50%;
		margin-right: 0.45rem;
		vertical-align: 0.05em;
	}
	.ct__read {
		margin-top: 0.9rem;
		font-family: var(--f-sans);
		font-size: 0.9rem;
		line-height: 1.5;
		color: var(--ink);
		max-width: 52rem;
	}
	.ct__read .src {
		display: block;
		margin-top: 0.4rem;
		color: var(--ink-3);
		font-size: 0.8rem;
	}
</style>
