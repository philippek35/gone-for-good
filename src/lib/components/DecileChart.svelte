<!-- Ten equal groups of counties, sorted by 2016 layoffs, and their average swing. Descriptive. -->
<script lang="ts">
	import { scaleBand, scaleLinear } from 'd3-scale';
	import { interpolateRgbBasis } from 'd3-interpolate';
	import { Tween } from 'svelte/motion';
	import Segmented from './Segmented.svelte';
	import { deciles } from '#lib/data.ts';
	import { fmt, fmtInt } from '#lib/format.ts';
	import { dur, easeOut } from '#lib/motion.ts';
	import { drawIn } from '#lib/drawin.ts';
	import { hl } from '#lib/link.svelte.ts';
	import { tick } from '#lib/haptics.ts';
	import { settle, unsettle } from '#lib/sound.svelte.ts';

	type Whose = 'all' | 'white' | 'nonwhite';
	let whose = $state<Whose>('all');
	let width = $state(640);
	let focus = $state<number | null>(null);

	const WHO: Record<Whose, string> = {
		all: 'manufacturing layoffs',
		white: 'layoffs of white workers',
		nonwhite: 'layoffs of non-white workers'
	};
	const amber = interpolateRgbBasis(['#f7d573', '#efb225', '#b67913', '#704605']);

	const H = 300;
	const M = { top: 28, right: 8, bottom: 46, left: 44 };
	const bins = $derived(deciles[whose].bins);
	const ys = new Tween(
		deciles.all.bins.map((b) => b.y),
		{ duration: 0, easing: easeOut }
	);
	$effect(() => {
		ys.set(
			bins.map((b) => b.y),
			{ duration: dur(420) }
		);
	});

	const x = $derived(
		scaleBand<number>()
			.domain(bins.map((_, i) => i))
			.range([M.left, Math.max(width, 300) - M.right])
			.padding(0.22)
	);
	const y = scaleLinear()
		.domain([-11, 0])
		.range([H - M.bottom, M.top]);
	const ticks = [0, -2, -4, -6, -8, -10];
	const W = $derived(Math.max(width, 300));

	// numbers in the text above point at the first and last tenth
	const linked = $derived(
		whose !== 'all'
			? null
			: hl.key === 'desc_dec_low_y'
				? 0
				: hl.key === 'desc_dec_high_y'
					? 9
					: null
	);
	const shown = $derived(focus ?? linked);

	// Slide a finger or move the pointer along the bars: the nearest tenth is read out.
	let plotEl: SVGSVGElement | undefined = $state();
	function scrub(e: PointerEvent) {
		if (!plotEl) return;
		const r = plotEl.getBoundingClientRect();
		const px = ((e.clientX - r.left) / r.width) * W;
		let best = 0;
		let bd = Infinity;
		bins.forEach((_, i) => {
			const d = Math.abs(x(i)! + x.bandwidth() / 2 - px);
			if (d < bd) {
				bd = d;
				best = i;
			}
		});
		if (best !== focus) {
			if (e.pointerType === 'touch') tick();
			// heard as well as seen: a deeper fall in the Democratic share plays a lower click
			settle('tick', 2 ** ((bins[best].y + 6) / 5));
		}
		focus = best;
	}
	function release(e: PointerEvent) {
		unsettle();
		// a mouse leaving clears the read-out; a finger lifting keeps the last bar
		if (e.pointerType !== 'touch') focus = null;
	}
</script>

<div class="dc">
	<Segmented
		legend="Sort counties by"
		name="dc-whose"
		bind:value={whose}
		options={[
			{ value: 'all', label: 'All layoffs' },
			{ value: 'white', label: 'White workers’ layoffs' },
			{ value: 'nonwhite', label: 'Non-white workers’ layoffs' }
		]}
	/>
	<div class="dc__plot" bind:clientWidth={width}>
		<!-- Pointer handlers add scrubbing; each bar is also reachable by keyboard. -->
		<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
		<svg
			bind:this={plotEl}
			viewBox="0 0 {W} {H}"
			role="img"
			aria-labelledby="dc-desc"
			class:has-focus={shown !== null}
			use:drawIn
			onpointermove={scrub}
			onpointerdown={scrub}
			onpointerleave={release}
		>
			<desc id="dc-desc">
				Ten groups of about {fmtInt(bins[0].n)} counties each, from fewest to most {WHO[whose]} per 100
				workers in 2012–2015. Average change in the Democratic share of the two-party vote from 2012 to
				2016: {bins.map((b, i) => `group ${i + 1}, ${fmt(b.y, 1)} points`).join('; ')}.
			</desc>
			{#each ticks as t (t)}
				<g class="tick" transform="translate(0,{y(t)})">
					<line x1={M.left - 6} x2={W - M.right} class:zero={t === 0} />
					<text x={M.left - 10} dy="0.32em" text-anchor="end">{t === 0 ? '0' : fmt(t, 0)}</text>
				</g>
			{/each}
			<text class="axis-title" x={M.left - 38} y={M.top - 14}>
				Change in Democratic share, points
			</text>
			{#each bins as b, i (i)}
				{@const yy = ys.current[i] ?? b.y}
				<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
				<g
					class="bar"
					class:is-focus={shown === i}
					style="--i:{i}"
					tabindex="0"
					role="img"
					aria-label="Group {i + 1}: {fmtInt(b.n)} counties with {fmt(b.x_min, 1)} to {fmt(
						b.x_max,
						1
					)} layoffs per 100 workers. Average swing {fmt(b.y, 1)} points."
					onfocus={() => (focus = i)}
					onblur={() => (focus = null)}
				>
					<rect
						class="hit"
						x={x(i)! - 3}
						y={M.top}
						width={x.bandwidth() + 6}
						height={H - M.top - M.bottom + 30}
					/>
					<rect
						class="fill"
						x={x(i)}
						y={y(0)}
						width={x.bandwidth()}
						height={Math.max(0, y(yy) - y(0))}
						fill={amber(i / 9)}
					/>
					{#if i === 0 || i === 9 || shown === i}
						<text class="val" x={x(i)! + x.bandwidth() / 2} y={y(yy) + 16} text-anchor="middle">
							{fmt(yy, 1)}
						</text>
					{/if}
				</g>
			{/each}
			<text class="xlab" x={x(0)! + x.bandwidth() / 2} y={H - M.bottom + 30} text-anchor="middle">
				Fewest
			</text>
			<text class="xlab" x={x(9)! + x.bandwidth() / 2} y={H - M.bottom + 30} text-anchor="middle">
				Most
			</text>
			{#if shown !== null}
				{@const yy = ys.current[shown] ?? bins[shown].y}
				<!-- guide from the bar to the axis, with the value on the axis -->
				<g class="guide" aria-hidden="true">
					<line x1={M.left - 2} x2={x(shown)!} y1={y(yy)} y2={y(yy)} />
					<rect x="2" y={y(yy) - 10} width={M.left - 8} height="20" rx="3" />
					<text x={M.left - 10} y={y(yy)} dy="0.34em" text-anchor="end">{fmt(yy, 1)}</text>
				</g>
			{/if}
			<text class="xlab mid" x={(M.left + W) / 2} y={H - M.bottom + 30} text-anchor="middle">
				Tenths of counties, by {WHO[whose]} per 100 workers →
			</text>
		</svg>
		<p class="dc__readout" aria-live="polite">
			{#if shown !== null}
				{@const b = bins[shown]}
				<strong>Group {shown + 1}:</strong>
				{fmtInt(b.n)} counties with {fmt(b.x_min, 1)}–{fmt(b.x_max, 1)} layoffs per 100 workers (average
				{fmt(b.x, 1)}). The Democratic share changed by {fmt(b.y, 1)} points on average.
			{:else}
				<span class="fine">Move the pointer along the bars to read each tenth.</span><span
					class="coarse"
				>
					Slide a finger along the bars to read each tenth.
				</span>
				Least-hit tenth: {fmt(bins[0].y, 1)} points; most-hit tenth: {fmt(bins[9].y, 1)} points.
			{/if}
		</p>
	</div>
</div>

<style>
	.dc__plot {
		margin-top: 1.2rem;
	}
	svg {
		width: 100%;
		height: auto;
		overflow: visible;
		font-family: var(--f-sans);
	}
	.tick line {
		stroke: var(--rule);
		stroke-width: 1;
	}
	.tick line.zero {
		stroke: var(--ink);
		stroke-width: 1.5;
	}
	.tick text,
	.xlab {
		font-size: 12px;
		fill: var(--ink-3);
		font-variant-numeric: tabular-nums;
	}
	.xlab.mid {
		fill: var(--ink-2);
	}
	@media (max-width: 520px) {
		.xlab.mid {
			display: none;
		}
	}
	.axis-title {
		font-size: 12px;
		font-weight: 650;
		fill: var(--ink-2);
	}
	svg {
		cursor: crosshair;
		touch-action: pan-y;
		-webkit-tap-highlight-color: transparent;
		user-select: none;
		-webkit-user-select: none;
	}
	.bar {
		outline: none;
	}
	.bar .fill {
		transform-box: fill-box;
		transform-origin: top;
		transition: opacity var(--dur-ui) var(--ease-out);
	}
	svg:global(.drawing) .bar .fill {
		transition: transform 720ms var(--ease-out) calc(var(--i) * 45ms);
	}
	/* first view: bars hang down from zero */
	svg:global(.pre) .bar .fill {
		transform: scaleY(0);
	}
	.has-focus .bar:not(.is-focus) .fill {
		opacity: 0.4;
	}
	.guide line {
		stroke: var(--ink);
		stroke-width: 1;
		stroke-dasharray: 3 3;
	}
	.guide rect {
		fill: var(--ink);
	}
	.guide text {
		font-size: 11.5px;
		font-weight: 700;
		fill: var(--paper);
		font-variant-numeric: tabular-nums;
	}
	.bar .hit {
		fill: transparent;
	}
	.bar:focus-visible .hit {
		stroke: var(--focus);
		stroke-width: 2;
	}
	.bar.is-focus .hit {
		fill: rgba(22, 34, 43, 0.05);
	}
	.val {
		font-size: 12px;
		font-weight: 700;
		fill: var(--ink);
		font-variant-numeric: tabular-nums;
	}
	.dc__readout {
		min-height: 3.2em;
		margin-top: 0.4rem;
		font-family: var(--f-sans);
		font-size: 0.88rem;
		color: var(--ink-2);
		line-height: 1.45;
	}
</style>
