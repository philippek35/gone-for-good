<!-- White workers' layoffs across specifications: published estimates, intervals = estimate ± 1.96 SE (our arithmetic). -->
<script lang="ts">
	import { scaleLinear } from 'd3-scale';
	import { county } from '#lib/data.ts';
	import { fmt } from '#lib/format.ts';
	import { drawIn } from '#lib/drawin.ts';
	import { hl } from '#lib/link.svelte.ts';
	import { hover, unsettle } from '#lib/sound.svelte.ts';

	const ROWS = [
		{ id: 'T2(4)', label: '2016, baseline', sub: 'Table 2, col. 4', key: 't2c4_white_b' },
		{
			id: 'T2(5)',
			label: '2016, + white population share',
			sub: 'Table 2, col. 5',
			key: 't2c5_white_b'
		},
		{
			id: 'T2(6)',
			label: '2016, + white share and service layoffs',
			sub: 'Table 2, col. 6',
			key: 't2c6_white_b'
		},
		{ id: 'T6(4)', label: '2012', sub: 'Table 6, col. 4', key: 't6c4_white_b' },
		{ id: 'T6(3)', label: '2008', sub: 'Table 6, col. 3', key: 't6c3_white_b' }
	].map((r) => {
		const s = county.find((c) => c.id === r.id)!;
		const e = s.rows.find((x) => x.term === 'white')!.published;
		return { ...r, b: e.b, se: e.se, stars: e.stars, lo: e.b - 1.96 * e.se, hi: e.b + 1.96 * e.se };
	});

	let width = $state(640);
	let active = $state<number | null>(null);
	// a number pointed at in the text lights up its row
	const linked = $derived(ROWS.findIndex((r) => r.key === hl.key));
	const shown = $derived(active ?? (linked >= 0 ? linked : null));
	const labelW = $derived(width < 560 ? 0 : 250);
	const RH = 46;
	const H = ROWS.length * RH + 40;
	const x = $derived(
		scaleLinear()
			.domain([-0.35, 0.1])
			.range([labelW + 10, Math.max(width, 280) - 14])
	);
	const ticks = [-0.3, -0.2, -0.1, 0, 0.1];
</script>

<div class="cc" bind:clientWidth={width}>
	<svg viewBox="0 0 {Math.max(width, 280)} {H}" role="img" aria-labelledby="cc-desc" use:drawIn>
		<desc id="cc-desc">
			{ROWS.map(
				(r) => `${r.label}: ${fmt(r.b, 3)}, 95% interval ${fmt(r.lo, 3)} to ${fmt(r.hi, 3)}`
			).join('; ')}.
		</desc>
		{#each ticks as t (t)}
			<line class="grid" class:zero={t === 0} x1={x(t)} x2={x(t)} y1="4" y2={H - 30} />
			<text class="tick" x={x(t)} y={H - 10} text-anchor="middle">{t === 0 ? '0' : fmt(t, 1)}</text>
		{/each}
		{#each ROWS as r, i (r.id)}
			{@const yy = 22 + i * RH}
			<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
			<g
				class="row"
				class:dim={shown !== null && shown !== i}
				class:on={shown === i}
				style="--i:{i}"
				tabindex="0"
				role="img"
				aria-label="{r.label}: {fmt(r.b, 3)}, interval {fmt(r.lo, 3)} to {fmt(r.hi, 3)}"
				onpointerenter={() => {
					active = i;
					// a more negative estimate clicks lower
					hover('tick', 2 ** (r.b * 3));
				}}
				onpointerleave={(e) => {
					unsettle();
					if (e.pointerType !== 'touch') active = null;
				}}
				onfocus={() => (active = i)}
				onblur={() => (active = null)}
			>
				<rect class="hit" x="0" y={yy - RH / 2} width={Math.max(width, 280)} height={RH} />
				{#if labelW}
					<text class="lab" x="0" y={yy - 2}>{r.label}</text>
					<text class="sub" x="0" y={yy + 13}>{r.sub}</text>
				{:else}
					<text class="lab" x={x(0.1)} y={yy - 10} text-anchor="end">{r.label}</text>
				{/if}
				<line
					class="ci"
					x1={x(r.lo)}
					x2={x(r.hi)}
					y1={yy + (labelW ? 0 : 6)}
					y2={yy + (labelW ? 0 : 6)}
				/>
				<circle cx={x(r.b)} cy={yy + (labelW ? 0 : 6)} r="6.5" />
				<text class="val" x={x(r.hi) + 8} y={yy + (labelW ? 4 : 10)}>{fmt(r.b, 3)}</text>
			</g>
		{/each}
	</svg>
</div>

<style>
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
	.row {
		outline: none;
		transition: opacity var(--dur-ui) var(--ease-out);
	}
	.row.dim {
		opacity: 0.35;
	}
	.row:focus-visible .hit {
		stroke: var(--focus);
		stroke-width: 2;
	}
	.hit {
		fill: transparent;
	}
	.lab {
		font-size: 13px;
		font-weight: 650;
		fill: var(--ink);
	}
	.sub {
		font-size: 11.5px;
		fill: var(--ink-3);
	}
	.ci {
		stroke: var(--c-white);
		stroke-width: 3;
		stroke-linecap: round;
		opacity: 0.55;
		transform-box: fill-box;
		transform-origin: center;
		transition:
			stroke-width var(--dur-ui) var(--ease-out),
			opacity var(--dur-ui) var(--ease-out);
	}
	circle {
		fill: var(--c-white);
		stroke: var(--paper);
		stroke-width: 2;
		transform-box: fill-box;
		transform-origin: center;
		transition: transform var(--dur-ui) var(--ease-out);
	}
	.row {
		cursor: default;
		-webkit-tap-highlight-color: transparent;
	}
	.row.on .ci {
		stroke-width: 5;
		opacity: 0.8;
	}
	.row.on circle {
		transform: scale(1.25);
	}
	svg:global(.drawing) .ci {
		transition: transform 640ms var(--ease-out) calc(120ms + var(--i) * 70ms);
	}
	svg:global(.drawing) circle {
		transition:
			transform 420ms var(--ease-out) calc(var(--i) * 70ms),
			opacity 420ms var(--ease-out) calc(var(--i) * 70ms);
	}
	/* first view: each estimate drops in, then its interval opens out */
	svg:global(.pre) .ci {
		transform: scaleX(0);
	}
	svg:global(.pre) circle {
		transform: scale(0.3);
		opacity: 0;
	}
	.val {
		font-size: 12px;
		font-weight: 700;
		fill: var(--c-white-ink);
		font-variant-numeric: tabular-nums;
	}
</style>
