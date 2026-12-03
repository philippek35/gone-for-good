<!-- Lead graphic: the paper's main survey estimate (Table 3, column 3) put through three checks.
     The reader slides between the checks (finger, cursor or arrow keys); the curve and its 95%
     interval move with the data. Pointing at the axis tests whether any value lies inside the
     interval. Numbers are shown only at the three stops, never for the frames in between. -->
<script lang="ts">
	import { scaleLinear } from 'd3-scale';
	import { Spring, prefersReducedMotion } from 'svelte/motion';
	import { survey, extension, v } from '#lib/data.ts';
	import { fmt } from '#lib/format.ts';
	import { tick } from '#lib/haptics.ts';
	import { play } from '#lib/sound.svelte.ts';

	const c3 = survey.find((c) => c.column === '(3)')!.interaction.full;
	const ext = extension.find((e) => e.model === 'State x White')!;

	interface Stop {
		label: string;
		b: number;
		se: number;
		p: number;
		lo: number;
		hi: number;
		verdict: string;
		note: string;
	}
	const STOPS: Stop[] = [
		{
			label: 'As printed',
			b: c3.robust_dof.b,
			se: c3.robust_dof.se,
			p: v('t3c3_p_printed'),
			lo: c3.robust_dof.ci_lo,
			hi: c3.robust_dof.ci_hi,
			verdict: 'Significant at the 5% level: the whole interval lies below zero.',
			note: 'Standard errors as printed in the paper’s Table 3, column 3.'
		},
		{
			label: 'Clustered by county',
			b: c3.cluster.b,
			se: c3.cluster.se,
			p: v('t3c3_p_cluster'),
			lo: c3.cluster.ci_lo,
			hi: c3.cluster.ci_hi,
			verdict: 'Not significant at 5%: the interval now reaches above zero.',
			note: 'Same estimate. Errors clustered by county, as the table note and the authors’ code call for.'
		},
		{
			label: 'Within states',
			b: ext.b,
			se: ext.se,
			p: ext.p,
			lo: ext.lo,
			hi: ext.hi,
			verdict: 'Close to zero, and the wide interval still includes the paper’s estimate.',
			note: 'Our extension: each state gets its own gap between white and non-white voters.'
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
	const sp = new Spring(
		{ b: STOPS[0].b, se: STOPS[0].se, lo: STOPS[0].lo, hi: STOPS[0].hi },
		{ stiffness: 0.11, damping: 0.6 }
	);

	let crossTimer = 0;
	function go(i: number) {
		i = Math.max(0, Math.min(STOPS.length - 1, i));
		if (i === stop) return;
		const before = STOPS[stop];
		const t = STOPS[i];
		stop = i;
		sp.set({ b: t.b, se: t.se, lo: t.lo, hi: t.hi }, { instant: prefersReducedMotion.current });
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

	// ---- the chart
	const D: [number, number] = [-1.55, 1.0];
	const M = { top: 50, right: 10, bottom: 52, left: 10 };
	const W = $derived(Math.max(width, 280));
	const H = $derived(W < 520 ? 220 : 280);
	const base = $derived(H - M.bottom);
	const x = $derived(
		scaleLinear()
			.domain(D)
			.range([M.left, W - M.right])
	);
	const y = $derived(scaleLinear().domain([0, 1.62]).range([base, M.top]));
	const ticks = [-1.5, -1, -0.5, 0, 0.5, 1];
	const dens = (t: number, b: number, se: number) =>
		Math.exp(-0.5 * ((t - b) / se) ** 2) / (se * Math.sqrt(2 * Math.PI));
	function curve(a: number, z: number, b: number, se: number, closed: boolean) {
		if (z <= a) return '';
		const n = Math.max(8, Math.round((x(z) - x(a)) / 3));
		let d = '';
		for (let i = 0; i <= n; i++) {
			const t = a + ((z - a) * i) / n;
			d += (i ? 'L' : closed ? 'L' : 'M') + x(t).toFixed(1) + ',' + y(dens(t, b, se)).toFixed(1);
		}
		return closed ? `M${x(a).toFixed(1)},${base}${d}L${x(z).toFixed(1)},${base}Z` : d;
	}
	const cur = $derived(sp.current);
	const whole = $derived(curve(D[0], D[1], cur.b, cur.se, true));
	const edge = $derived(curve(D[0], D[1], cur.b, cur.se, false));
	const band = $derived(curve(Math.max(cur.lo, D[0]), Math.min(cur.hi, D[1]), cur.b, cur.se, true));
	const above = $derived(curve(Math.max(cur.lo, 0), Math.min(cur.hi, D[1]), cur.b, cur.se, true));
	const ghost = $derived(curve(D[0], D[1], STOPS[0].b, STOPS[0].se, false));
	const peak = $derived(y(dens(cur.b, cur.b, cur.se)));

	// ---- pointing at the axis: is this value inside the 95% interval?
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
			<h2 class="vd__title" id="vd-label">The survey result, put through three checks</h2>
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
				{#each ticks as t (t)}
					<line class="grid" x1={x(t)} x2={x(t)} y1={M.top - 6} y2={base} />
					<text class="tick" class:tick0={t === 0} x={x(t)} y={H - 8} text-anchor="middle">
						{t === 0 ? '0 = no gap' : fmt(t, 1)}
					</text>
				{/each}

				<path class="tails" d={whole} />
				<path class="band" d={band} />
				{#if above}<path class="above" d={above} />{/if}
				{#if stop > 0}<path class="ghost" d={ghost} />{/if}
				<path class="edge" d={edge} />

				<line class="zero" x1={x(0)} x2={x(0)} y1={M.top - 4} y2={base} />

				<line class="axis" x1={M.left} x2={W - M.right} y1={base} y2={base} />

				<!-- the estimate -->
				<line class="est" x1={x(cur.b)} x2={x(cur.b)} y1={base} y2={peak} />
				<circle class="est__dot" cx={x(cur.b)} cy={base} r="6" />
				<text class="est__lab" x={x(cur.b)} y={peak - 9} text-anchor="middle">{fmt(cur.b, 2)}</text>

				<!-- the 95% interval under the axis -->
				<g class="ci">
					<line x1={x(cur.lo)} x2={x(cur.hi)} y1={base + 12} y2={base + 12} />
					<line x1={x(cur.lo)} x2={x(cur.lo)} y1={base + 6} y2={base + 18} />
					<line x1={x(cur.hi)} x2={x(cur.hi)} y1={base + 6} y2={base + 18} />
					<text x={x(cur.lo) - 5} y={base + 16} text-anchor="end">{fmt(S.lo, 2)}</text>
					<text x={x(cur.hi) + 5} y={base + 16}>{fmt(S.hi, 2)}</text>
				</g>

				{#if hx !== null}
					<g class="aim" class:in={inside}>
						<line x1={x(hx)} x2={x(hx)} y1={M.top - 36} y2={base + 20} />
						<text
							x={x(hx) + (hxRight ? -7 : 7)}
							y={M.top - 26}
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
				column 3, and our replication; more in <a href="#survey">section 08</a> and
				<a href="#extension">09</a>.
			</p>
			<details class="vd__how">
				<summary>How to read the curve</summary>
				<p>
					The curve is centred on the estimate and spread by its standard error. Amber marks the 95%
					interval, hatching the part of it above zero, and the dashed line shows the curve as
					printed. If zero lies outside the amber, the estimate is significant at 5%.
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
	.tails {
		fill: var(--paper-2);
	}
	.band {
		fill: var(--amber-soft);
	}
	.above {
		fill: url(#vd-hatch);
	}
	.edge {
		fill: none;
		stroke: var(--amber-deep);
		stroke-width: 2;
		stroke-linejoin: round;
	}
	.ghost {
		fill: none;
		stroke: var(--ink-3);
		stroke-width: 1.2;
		stroke-dasharray: 4 4;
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
	.est {
		stroke: var(--ink);
		stroke-width: 1.5;
	}
	.est__dot {
		fill: var(--ink);
		stroke: var(--paper);
		stroke-width: 2;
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
	.ci line {
		stroke: var(--amber-deep);
		stroke-width: 2;
	}
	.ci text {
		font-size: 12.5px;
		font-weight: 700;
		fill: var(--amber-deep);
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
