<!-- Our extension: Table 3 col. 3 with and without a separate white/non-white voting gap in each state. -->
<script lang="ts">
	import { scaleLinear } from 'd3-scale';
	import { Tween } from 'svelte/motion';
	import Segmented from './Segmented.svelte';
	import { extension } from '#lib/data.ts';
	import { fmt, fmtInt } from '#lib/format.ts';
	import { dur, easeInOut } from '#lib/motion.ts';

	type Model = 'Baseline' | 'State x White';
	let model = $state<Model>('Baseline');
	let width = $state(640);

	const base = extension.find((e) => e.model === 'Baseline')!;
	const ext = extension.find((e) => e.model === 'State x White')!;
	const cur = $derived(model === 'Baseline' ? base : ext);
	const other = $derived(model === 'Baseline' ? ext : base);

	const pos = new Tween({ b: base.b, lo: base.lo, hi: base.hi }, { easing: easeInOut });
	$effect(() => {
		pos.set({ b: cur.b, lo: cur.lo, hi: cur.hi }, { duration: dur(640) });
	});

	const H = 120;
	const x = $derived(
		scaleLinear()
			.domain([-1.2, 0.7])
			.range([14, Math.max(width, 280) - 14])
	);
	const ticks = [-1, -0.5, 0, 0.5];
</script>

<div class="ex">
	<Segmented
		legend="Voting gap between white and non-white respondents"
		name="ex-model"
		bind:value={model}
		options={[
			{ value: 'Baseline', label: 'One gap for the whole country (paper)' },
			{ value: 'State x White', label: 'A separate gap in each state (our extension)' }
		]}
	/>

	<div class="plot" bind:clientWidth={width}>
		<svg viewBox="0 0 {Math.max(width, 280)} {H}" aria-hidden="true">
			{#each ticks as t (t)}
				<line class="grid" class:zero={t === 0} x1={x(t)} x2={x(t)} y1="8" y2={H - 34} />
				<text class="tick" x={x(t)} y={H - 14} text-anchor="middle">
					{t === 0 ? '0' : fmt(t, 1)}
				</text>
			{/each}
			<g class="ghost">
				<line x1={x(other.lo)} x2={x(other.hi)} y1="44" y2="44" />
				<circle cx={x(other.b)} cy="44" r="6" />
			</g>
			<g class="now">
				<line class="ci" x1={x(pos.current.lo)} x2={x(pos.current.hi)} y1="44" y2="44" />
				<line class="cap" x1={x(pos.current.lo)} x2={x(pos.current.lo)} y1="36" y2="52" />
				<line class="cap" x1={x(pos.current.hi)} x2={x(pos.current.hi)} y1="36" y2="52" />
				<circle cx={x(pos.current.b)} cy="44" r="8" />
				<text class="val" x={x(pos.current.b)} y="24" text-anchor="middle">
					{fmt(pos.current.b, 3)}
				</text>
			</g>
		</svg>
	</div>

	<dl class="facts num" aria-live="polite">
		<div>
			<dt>Estimate</dt>
			<dd>{fmt(cur.b, 3)}</dd>
		</div>
		<div>
			<dt>95% interval</dt>
			<dd>{fmt(cur.lo, 3)} to {fmt(cur.hi, 3)}</dd>
		</div>
		<div>
			<dt>p-value</dt>
			<dd>{fmt(cur.p, 3)}</dd>
		</div>
		<div>
			<dt>Respondents · counties</dt>
			<dd>{fmtInt(cur.nobs)} · {fmtInt(cur.counties)}</dd>
		</div>
	</dl>
</div>

<style>
	.plot {
		margin-top: 1.2rem;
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
	.tick {
		font-size: 12px;
		fill: var(--ink-3);
		font-variant-numeric: tabular-nums;
	}
	.ghost line {
		stroke: var(--rule-strong);
		stroke-width: 2;
		stroke-dasharray: 3 3;
	}
	.ghost circle {
		fill: var(--paper);
		stroke: var(--rule-strong);
		stroke-width: 2;
	}
	.now {
		color: var(--c-white);
	}
	.now .ci {
		stroke: currentColor;
		stroke-width: 4;
		stroke-linecap: round;
		opacity: 0.6;
	}
	.now .cap {
		stroke: currentColor;
		stroke-width: 2;
	}
	.now circle {
		fill: currentColor;
		stroke: var(--paper);
		stroke-width: 2.5;
	}
	.val {
		font-size: 14px;
		font-weight: 750;
		fill: var(--c-white-ink);
		font-variant-numeric: tabular-nums;
	}
	.facts {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(9.5rem, 1fr));
		gap: 0.8rem 1.4rem;
		margin: 0.4rem 0 0;
		font-family: var(--f-sans);
	}
	.facts div {
		border-top: 1px solid var(--rule);
		padding-top: 0.45rem;
	}
	.facts dt {
		font-size: var(--fs-label);
		font-weight: 620;
		color: var(--ink-2);
	}
	.facts dd {
		margin: 0.15rem 0 0;
		font: 700 1.5rem/1.15 var(--f-display);
		letter-spacing: 0.01em;
	}
</style>
