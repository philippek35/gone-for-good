<!-- The three checks: the paper's main survey estimate (Table 3, column 3) put through three checks,
     drawn as our PS3 report draws it (its Figure 1): a dot for the estimate and a line for its 95%
     interval, one row per check. The reader slides between the checks (finger, cursor or arrow
     keys); the chosen row is lit and its p-value shown. Pointing at the axis tests whether a value
     lies inside the lit interval. Each check says where it comes from: the paper, our PS3
     replication, or arithmetic added for this website. It closes the extension section, as the
     recap of the survey result (until 5 Dec 2026 it opened the page). -->
<script lang="ts">
	import { scaleLinear } from 'd3-scale';
	import { Spring, prefersReducedMotion } from 'svelte/motion';
	import { survey, extension, v } from '#lib/data.ts';
	import { fmt } from '#lib/format.ts';
	import { tick } from '#lib/haptics.ts';
	import { play } from '#lib/sound.svelte.ts';
	import SourceTag from './SourceTag.svelte';
	import type { Kind } from '#lib/provenance.ts';

	const c3 = survey.find((c) => c.column === '(3)')!.interaction.full;
	const base0 = extension.find((e) => e.model === 'Baseline')!;
	const ext = extension.find((e) => e.model === 'State x White')!;

	interface Stop {
		label: string;
		short: string; // row name on narrow charts, where the full one would run into the estimate
		b: number;
		p: number;
		lo: number;
		hi: number;
		verdict: string;
		note: string;
		kinds: Kind[];
	}
	const STOPS: Stop[] = [
		{
			// the printed standard error with the full-precision estimate; interval and p-value are
			// our arithmetic (estimate ± 1.96 standard errors, normal distribution)
			label: 'As printed',
			short: 'As printed',
			b: c3.robust_dof.b,
			p: v('t3c3_p_printed'),
			lo: c3.robust_dof.ci_lo,
			hi: c3.robust_dof.ci_hi,
			verdict:
				'With the printed standard error the interval just stays below zero (p < 0.05), yet the paper gives the estimate one star, the usual mark for p < 0.10.',
			note: 'Estimate and standard error as printed in the paper’s Table 3, column 3. The interval and p-value are our arithmetic.',
			kinds: ['published', 'added']
		},
		{
			// as in the PS3 report, Table 5 and Figure 1 (t distribution, counties − 1 degrees of freedom)
			label: 'Clustered by county',
			short: 'Clustered',
			b: base0.b,
			p: base0.p,
			lo: base0.lo,
			hi: base0.hi,
			verdict:
				'Not significant at 5%: the interval reaches just above zero. This fits the paper’s one star.',
			note: 'Same estimate. Standard errors clustered by county, as the table note and the authors’ code specify.',
			kinds: ['replication']
		},
		{
			label: 'Within states',
			short: 'Within states',
			b: ext.b,
			p: ext.p,
			lo: ext.lo,
			hi: ext.hi,
			verdict: 'Close to zero, and the wide interval still includes the paper’s estimate.',
			note: 'Our extension: each state gets its own gap between white and non-white voters. Same respondents.',
			kinds: ['replication']
		}
	];
	const DIGITS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9];

	let stop = $state(0);
	let pos = $state(0); // the handle, 0 to 2; follows the finger while dragging
	let dragging = $state(false);
	let width = $state(640);
	let hx = $state<number | null>(null);
	let cross = $state(false);
	let track: HTMLDivElement;

	const S = $derived(STOPS[stop]);
	// the lit band behind the chosen row glides to it
	const lens = new Spring(0, { stiffness: 0.11, damping: 0.6 });

	let crossTimer = 0;
	function go(i: number) {
		i = Math.max(0, Math.min(STOPS.length - 1, i));
		if (i === stop) return;
		const before = STOPS[stop];
		const t = STOPS[i];
		stop = i;
		lens.set(i, { instant: prefersReducedMotion.current });
		// the moment the interval reaches zero gets its own pulse on the zero line
		if (before.hi < 0 !== t.hi < 0 && !prefersReducedMotion.current) {
			cross = false;
			clearTimeout(crossTimer);
			requestAnimationFrame(() => (cross = true));
			crossTimer = window.setTimeout(() => (cross = false), 900);
		}
		tick();
		// the pitch falls as the evidence weakens
		play('detent', [1.15, 1, 0.78][i]);
	}
	// ---- the step control: tap a step, or slide the handle (touch waits for a sideways move,
	// so a vertical swipe over it still scrolls the page)
	let start: { x: number; y: number } | null = null;
	function posAt(e: PointerEvent) {
		const r = track.getBoundingClientRect();
		const pad = r.width / 6;
		return Math.max(0, Math.min(2, ((e.clientX - r.left - pad) / (r.width - 2 * pad)) * 2));
	}
	function down(e: PointerEvent) {
		if (e.button !== 0) return;
		start = { x: e.clientX, y: e.clientY };
		track.setPointerCapture(e.pointerId);
		if (e.pointerType === 'mouse') {
			dragging = true;
			pos = posAt(e);
			go(Math.round(pos));
		}
	}
	function move(e: PointerEvent) {
		if (!start) return;
		if (!dragging) {
			if (Math.abs(e.clientX - start.x) < 6) return;
			dragging = true;
		}
		pos = posAt(e);
		go(Math.round(pos));
	}
	function up(e: PointerEvent) {
		if (!start) return;
		if (!dragging && e.type === 'pointerup') go(Math.round(posAt(e)));
		start = null;
		dragging = false;
		pos = stop;
	}
	function key(e: KeyboardEvent) {
		let i = stop;
		if (e.key === 'ArrowRight' || e.key === 'ArrowUp') i++;
		else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') i--;
		else if (e.key === 'Home') i = 0;
		else if (e.key === 'End') i = STOPS.length - 1;
		else return;
		e.preventDefault();
		go(i);
		pos = stop;
	}

	// ---- the chart: one row per check
	const D: [number, number] = [-1.55, 1.0];
	const M = { top: 46, right: 10, bottom: 40, left: 10 };
	const W = $derived(Math.max(width, 280));
	const H = $derived(W < 520 ? 214 : 236);
	const base = $derived(H - M.bottom);
	const x = $derived(
		scaleLinear()
			.domain(D)
			.range([M.left, W - M.right])
	);
	const gap = $derived((base - M.top - 34) / 2);
	const rowY = (i: number) => M.top + 16 + i * gap;
	const ticks = [-1.5, -1, -0.5, 0, 0.5, 1];

	// ---- pointing at the axis: is this value inside the lit 95% interval?
	const inside = $derived(hx !== null && hx >= S.lo && hx <= S.hi);
	let wasInside: boolean | null = null;
	let clearTimer = 0;
	function aim(e: PointerEvent) {
		if (e.pointerType !== 'mouse' && e.buttons === 0 && e.type === 'pointermove') return;
		const r = (e.currentTarget as SVGElement).getBoundingClientRect();
		const t = x.invert(((e.clientX - r.left) / r.width) * W);
		hx = Math.round(Math.max(D[0], Math.min(D[1], t)) * 100) / 100;
		clearTimeout(clearTimer);
		const now = hx >= S.lo && hx <= S.hi;
		if (wasInside !== null && now !== wasInside) {
			tick(5);
			play('tick', now ? 1.3 : 0.8);
		}
		wasInside = now;
	}
	function release(e: PointerEvent) {
		if (e.pointerType === 'mouse') return;
		clearTimer = window.setTimeout(() => {
			hx = null;
			wasInside = null;
		}, 2200);
	}
	function leave(e: PointerEvent) {
		if (e.pointerType !== 'mouse') return;
		hx = null;
		wasInside = null;
	}
	const hxRight = $derived(hx !== null && x(hx) > W * 0.62);
</script>

{#snippet odo(s: string)}
	<span class="odo" aria-hidden="true">
		{#each s.split('') as ch, i (i)}
			{#if ch >= '0' && ch <= '9'}
				<span class="odo__cell">
					<span
						class="odo__strip"
						style="transform: translateY({-Number(ch) * 10}%); transition-delay: {i * 28}ms"
					>
						{#each DIGITS as d (d)}<span>{d}</span>{/each}
					</span>
				</span>
			{:else}
				<span class="odo__ch">{ch}</span>
			{/if}
		{/each}
	</span>
{/snippet}

<div class="vdw">
	<figure class="vd" aria-labelledby="vd-label">
		<div class="vd__head">
			<h3 class="vd__title" id="vd-label">The survey result, put through three checks</h3>
			<p class="vd__hint">
				<span class="fine">
					Drag the handle or use the arrow keys. Point at the axis to test a value.
				</span>
				<span class="coarse">Slide the handle or tap a step. Touch the chart to test a value.</span>
			</p>
		</div>

		<div
			class="steps"
			class:dragging
			bind:this={track}
			role="slider"
			tabindex="0"
			aria-label="Check"
			aria-valuemin={1}
			aria-valuemax={3}
			aria-valuenow={stop + 1}
			aria-valuetext="{stop + 1} of 3, {S.label}"
			style="--p: {pos}"
			onpointerdown={down}
			onpointermove={move}
			onpointerup={up}
			onpointercancel={up}
			onkeydown={key}
		>
			<span class="steps__rail" aria-hidden="true"><span class="steps__fill"></span></span>
			{#each STOPS as s, i (s.label)}
				<span class="steps__stop" class:on={i <= stop} class:here={i === stop} aria-hidden="true">
					<span class="steps__dot"></span>
					<span class="steps__lab"><b class="num">{i + 1}</b> {s.label}</span>
				</span>
			{/each}
			<span class="steps__knob" aria-hidden="true"></span>
		</div>

		<div class="rd" role="status">
			<p class="rd__p">
				<span class="rd__plab">p =</span>
				{@render odo(fmt(S.p, 3))}<span class="visually-hidden">{fmt(S.p, 3)}</span>
			</p>
			<p class="rd__verdict">{S.verdict}</p>
			<p class="rd__note">{S.note}</p>
			<p class="rd__src">
				{#each S.kinds as k (k)}<SourceTag kind={k} />{/each}
			</p>
		</div>

		<div class="plot" bind:clientWidth={width}>
			<svg
				viewBox="0 0 {W} {H}"
				aria-hidden="true"
				class:cross
				onpointermove={aim}
				onpointerdown={aim}
				onpointerup={release}
				onpointercancel={release}
				onpointerleave={leave}
			>
				<defs>
					<pattern
						id="vd-hatch"
						width="6"
						height="6"
						patternUnits="userSpaceOnUse"
						patternTransform="rotate(45)"
					>
						<rect width="6" height="6" fill="var(--amber-soft)" />
						<line x1="0" y1="0" x2="0" y2="6" stroke="var(--amber-deep)" stroke-width="2.2" />
					</pattern>
				</defs>
				<rect
					class="lens"
					x={M.left - 6}
					width={W - M.left - M.right + 12}
					y={rowY(lens.current) - 30}
					height="50"
					rx="6"
				/>
				{#each ticks as t (t)}
					<line class="grid" x1={x(t)} x2={x(t)} y1={M.top - 6} y2={base} />
					<text class="tick" class:tick0={t === 0} x={x(t)} y={H - 8} text-anchor="middle">
						{t === 0 ? '0 = no gap' : fmt(t, 1)}
					</text>
				{/each}
				<line class="zero" x1={x(0)} x2={x(0)} y1={M.top - 4} y2={base} />
				<line class="axis" x1={M.left} x2={W - M.right} y1={base} y2={base} />

				{#each STOPS as r, i (r.label)}
					{@const yy = rowY(i)}
					{@const on = i === stop}
					<g class="row" class:on>
						<text class="row__lab" x={M.left} y={yy - 14}>
							<tspan class="num">{i + 1}</tspan>
							{W < 420 ? r.short : r.label}
						</text>
						{#if on}
							<rect class="band" x={x(r.lo)} width={x(r.hi) - x(r.lo)} y={yy - 5} height="10" />
							{#if r.hi > 0}
								<rect
									class="above"
									x={x(Math.max(r.lo, 0))}
									width={x(r.hi) - x(Math.max(r.lo, 0))}
									y={yy - 5}
									height="10"
								/>
							{/if}
							<text class="ci__lab" x={x(r.lo) - 6} y={yy + 4.5} text-anchor="end">
								{fmt(r.lo, 2)}
							</text>
							<text class="ci__lab" x={x(r.hi) + 6} y={yy + 4.5}>
								{fmt(r.hi, 2)}
							</text>
							<text class="est__lab" x={x(r.b)} y={yy - 12} text-anchor="middle">
								{fmt(r.b, 2)}
							</text>
						{:else}
							<line class="ci" x1={x(r.lo)} x2={x(r.hi)} y1={yy} y2={yy} />
							<line class="ci" x1={x(r.lo)} x2={x(r.lo)} y1={yy - 4} y2={yy + 4} />
							<line class="ci" x1={x(r.hi)} x2={x(r.hi)} y1={yy - 4} y2={yy + 4} />
						{/if}
						<circle class="est__dot" cx={x(r.b)} cy={yy} r={on ? 6.5 : 4} />
					</g>
				{/each}

				{#if hx !== null}
					<g class="aim" class:in={inside}>
						<line x1={x(hx)} x2={x(hx)} y1={M.top - 30} y2={base} />
						<text
							x={x(hx) + (hxRight ? -7 : 7)}
							y={M.top - 22}
							text-anchor={hxRight ? 'end' : 'start'}
						>
							{fmt(hx, 2)}: {inside ? 'inside' : 'outside'} the interval
						</text>
					</g>
				{/if}
			</svg>
		</div>

		<figcaption class="vd__axis">
			<p>
				Axis: percentage points by which white respondents were less likely than non-white ones to
				vote for Clinton, per extra factory layoff per 100 workers in their county. Paper’s Table 3,
				column 3. Steps 1 and 2 are discussed under <a href="#survey">survey results</a>, step 3 is
				our extension above.
			</p>
			<details class="vd__how">
				<summary>How to read the chart</summary>
				<p>
					Each dot is an estimate and each line its 95% interval: the values a test at the 5% level
					would not reject. If zero lies outside the line, the estimate is significant at 5%;
					hatching marks the part of the lit interval above zero. Step 1 is our arithmetic, the
					estimate ± 1.96 times the printed standard error. Steps 2 and 3 are from our PS3
					replication, as in its report (t distribution, counties − 1 degrees of freedom).
				</p>
			</details>
		</figcaption>
	</figure>
</div>

<style>
	.vdw {
		container: vd / inline-size;
	}
	.vd {
		display: grid;
		grid-template-areas: 'head' 'steps' 'rd' 'plot' 'axis';
		gap: 1.5rem;
		margin: 0;
		font-family: var(--f-sans);
	}
	@container vd (min-width: 760px) {
		.vd {
			grid-template-columns: minmax(0, 1.9fr) minmax(15rem, 1fr);
			grid-template-areas: 'head head' 'steps .' 'plot rd' 'axis .';
			gap: 2rem 4rem;
		}
		.steps {
			margin-top: 0.6rem;
		}
		.rd {
			align-self: center;
		}
	}
	/* phones in landscape, tablets: number beside its verdict */
	@container vd (min-width: 440px) and (max-width: 759px) {
		.rd {
			display: grid;
			grid-template-columns: auto minmax(0, 1fr);
			column-gap: 1.4rem;
			align-items: center;
		}
		.rd__note {
			grid-column: 1 / -1;
		}
		.rd__verdict {
			margin-top: 0;
		}
	}
	.vd__head {
		grid-area: head;
	}
	.vd__title {
		font-family: var(--f-serif);
		font-size: clamp(1.55rem, 1.2rem + 1.3vw, 2.3rem);
		font-weight: 500;
		line-height: 1.1;
		letter-spacing: -0.015em;
		text-wrap: balance;
	}
	.vd__hint {
		margin-top: 0.55rem;
		font-size: 0.86rem;
		color: var(--ink-3);
	}

	/* ---- step control */
	.steps {
		grid-area: steps;
		position: relative;
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		padding-top: 0.2rem;
		cursor: grab;
		touch-action: pan-y;
		user-select: none;
		-webkit-user-select: none;
		-webkit-tap-highlight-color: transparent;
		outline: none;
		border-radius: 8px;
	}
	.steps.dragging {
		cursor: grabbing;
	}
	.steps:focus-visible {
		box-shadow: 0 0 0 3px var(--focus);
	}
	.steps__rail {
		position: absolute;
		top: calc(0.2rem + 9px);
		left: calc(100% / 6);
		right: calc(100% / 6);
		height: 4px;
		border-radius: 2px;
		background: var(--rule);
		overflow: hidden;
	}
	.steps__fill {
		position: absolute;
		inset: 0;
		background: var(--ink);
		transform-origin: left;
		transform: scaleX(calc(var(--p) / 2));
		transition: transform var(--dur-spring) var(--ease-spring);
	}
	.steps__stop {
		position: relative;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.55rem;
		text-align: center;
	}
	.steps__dot {
		width: 22px;
		height: 22px;
		border-radius: 50%;
		background: var(--paper);
		box-shadow: inset 0 0 0 2px var(--rule-strong);
		transition: box-shadow var(--dur-ui) var(--ease-out);
	}
	.steps__stop.on .steps__dot {
		box-shadow: inset 0 0 0 2px var(--ink);
	}
	.steps__lab {
		font-size: 0.86rem;
		font-weight: 600;
		line-height: 1.25;
		color: var(--ink-3);
		transition: color var(--dur-ui) var(--ease-out);
	}
	.steps__lab b {
		margin-right: 0.15rem;
		font-weight: 750;
	}
	.steps__stop.here .steps__lab {
		color: var(--ink);
	}
	.steps__knob {
		position: absolute;
		top: 0.2rem;
		left: calc(100% / 6 + var(--p) * 100% / 3);
		width: 30px;
		height: 30px;
		margin: -4px 0 0 -15px;
		border-radius: 50%;
		background: var(--ink);
		box-shadow:
			0 0 0 4px var(--paper),
			0 2px 6px rgba(22, 34, 43, 0.25);
		transition:
			left var(--dur-spring) var(--ease-spring),
			transform var(--dur-press) var(--ease-out),
			box-shadow var(--dur-ui) var(--ease-out);
		pointer-events: none;
	}
	.steps.dragging .steps__knob {
		transform: scale(1.12);
		box-shadow:
			0 0 0 4px var(--paper),
			0 6px 16px rgba(22, 34, 43, 0.3);
		transition:
			transform var(--dur-press) var(--ease-out),
			box-shadow var(--dur-ui) var(--ease-out);
	}
	.steps.dragging .steps__fill {
		transition: none;
	}
	@media (hover: hover) and (pointer: fine) {
		.steps__stop:not(.here):hover .steps__lab {
			color: var(--ink);
		}
	}

	/* ---- readout */
	.rd {
		grid-area: rd;
		align-self: start;
	}
	.rd__p {
		display: flex;
		align-items: baseline;
		gap: 0.6rem;
		font-family: var(--f-display);
		font-size: clamp(3.6rem, 2.4rem + 5vw, 6.4rem);
		font-weight: 650;
		line-height: 0.9;
		letter-spacing: -0.01em;
		font-variant-numeric: tabular-nums;
	}
	.rd__plab {
		font-size: 0.42em;
		font-weight: 600;
		color: var(--ink-3);
	}
	.odo {
		display: inline-flex;
		user-select: none;
	}
	.odo__cell {
		display: inline-block;
		height: 1em;
		overflow: hidden;
	}
	.odo__strip {
		display: flex;
		flex-direction: column;
		transition: transform var(--dur-spring) var(--ease-spring);
	}
	@media (prefers-reduced-motion: reduce) {
		.odo__strip {
			transition-delay: 0s !important;
		}
	}
	.odo__strip span,
	.odo__ch {
		display: block;
		height: 1em;
		line-height: 1;
	}
	.rd__verdict {
		margin-top: 0.8rem;
		font-family: var(--f-serif);
		font-size: clamp(1.15rem, 1.02rem + 0.5vw, 1.4rem);
		font-weight: 550;
		line-height: 1.3;
		text-wrap: balance;
	}
	.rd__note {
		margin-top: 0.7rem;
		font-size: 0.86rem;
		line-height: 1.45;
		color: var(--ink-3);
	}
	.rd__src {
		display: flex;
		flex-wrap: wrap;
		gap: 0.35rem;
		margin-top: 0.6rem;
	}

	/* ---- chart */
	.plot {
		grid-area: plot;
	}
	svg {
		display: block;
		width: 100%;
		height: auto;
		overflow: visible;
		touch-action: pan-y;
		user-select: none;
		-webkit-user-select: none;
		cursor: crosshair;
	}
	.grid {
		stroke: var(--rule);
		stroke-width: 1;
		stroke-dasharray: 2 4;
	}
	.tick {
		font-size: 12px;
		fill: var(--ink-3);
		font-variant-numeric: tabular-nums;
	}
	.lens {
		fill: var(--paper-2);
	}
	.row__lab {
		font-size: 12px;
		font-weight: 600;
		fill: var(--ink-3);
		transition: fill var(--dur-ui) var(--ease-out);
	}
	.row__lab .num {
		font-weight: 750;
	}
	.row.on .row__lab {
		fill: var(--ink);
	}
	.ci {
		stroke: var(--ink-3);
		stroke-width: 1.6;
	}
	.band {
		fill: var(--amber-soft);
		stroke: var(--amber-deep);
		stroke-width: 1.5;
	}
	.above {
		fill: url(#vd-hatch);
		stroke: var(--amber-deep);
		stroke-width: 1.5;
	}
	.ci__lab {
		font-size: 12.5px;
		font-weight: 700;
		fill: var(--amber-deep);
		font-variant-numeric: tabular-nums;
	}
	.axis {
		stroke: var(--ink);
		stroke-width: 1.5;
	}
	.zero {
		stroke: var(--ink);
		stroke-width: 1.5;
	}
	.cross .zero {
		animation: zero-pulse 900ms var(--ease-out);
	}
	@keyframes zero-pulse {
		0% {
			stroke: var(--amber-deep);
			stroke-width: 1.5;
		}
		25% {
			stroke: var(--amber-deep);
			stroke-width: 5;
		}
		100% {
			stroke: var(--ink);
			stroke-width: 1.5;
		}
	}
	.tick0 {
		fill: var(--ink);
		font-weight: 650;
	}
	.est__dot {
		fill: var(--ink-3);
		stroke: var(--paper);
		stroke-width: 2;
	}
	.row.on .est__dot {
		fill: var(--ink);
	}
	.est__lab {
		font-size: 15px;
		font-weight: 750;
		fill: var(--ink);
		paint-order: stroke;
		stroke: var(--paper);
		stroke-width: 5px;
		font-variant-numeric: tabular-nums;
	}
	.aim line {
		stroke: var(--bad);
		stroke-width: 1.2;
	}
	.aim.in line {
		stroke: var(--ok);
	}
	.aim text {
		font-size: 12.5px;
		font-weight: 700;
		fill: var(--bad);
		paint-order: stroke;
		stroke: var(--paper);
		stroke-width: 4px;
		font-variant-numeric: tabular-nums;
	}
	.aim.in text {
		fill: var(--ok);
	}
	.vd__axis {
		grid-area: axis;
		font-size: 0.8rem;
		line-height: 1.5;
		color: var(--ink-3);
		max-width: 44rem;
	}
	.vd__how {
		margin-top: 0.4rem;
	}
	.vd__how summary {
		display: inline-block;
		cursor: pointer;
		font-weight: 650;
		color: var(--ink-2);
		text-decoration: underline;
		text-decoration-color: var(--rule-strong);
		text-underline-offset: 0.2em;
		padding: 0.35rem 0;
	}
	.vd__how p {
		margin-top: 0.3rem;
	}
</style>
