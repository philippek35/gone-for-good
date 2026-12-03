<!-- Illustration (made-up numbers): one county return, two different stories behind it.
     Scroll-driven: the text steps scroll past a sticky ballot grid. Works without JavaScript
     (all steps readable; the grid shows the first state). -->
<script lang="ts">
	import { onMount } from 'svelte';
	import { fmt } from '#lib/format.ts';
	import { play } from '#lib/sound.svelte.ts';

	type Stage = { whiteDem: number; nonDem: number; known: boolean };
	const STAGES: Stage[] = [
		{ whiteDem: 0, nonDem: 0, known: false },
		{ whiteDem: 30, nonDem: 20, known: true },
		{ whiteDem: 25, nonDem: 20, known: true },
		{ whiteDem: 30, nonDem: 15, known: true },
		{ whiteDem: 30, nonDem: 20, known: true }
	];
	const WAYS = [
		{ name: 'Story 1', whiteDem: 25, nonDem: 20 },
		{ name: 'Story 2', whiteDem: 30, nonDem: 15 }
	];

	let step = $state(0);
	let steps: HTMLElement[] = $state([]);

	onMount(() => {
		const io = new IntersectionObserver(
			(entries) => {
				for (const e of entries) {
					if (e.isIntersecting) step = Number((e.target as HTMLElement).dataset.step);
				}
			},
			{ rootMargin: '-55% 0px -40% 0px' }
		);
		steps.forEach((s) => io.observe(s));
		return () => io.disconnect();
	});

	const st = $derived(STAGES[step]);

	// with sound on: a soft whoosh as the story moves on (rising forwards, falling back), and a
	// small pluck for each voter who changes sides, higher for the Democrat, lower for the Republican
	let prev = -1;
	$effect(() => {
		const s = step;
		if (prev >= 0 && s !== prev) cue(prev, s);
		prev = s;
	});
	function cue(from: number, to: number) {
		play('whoosh', to > from ? 1.2 : 0.8);
		const a = STAGES[from];
		const b = STAGES[to];
		if (from >= 4 || to >= 4 || !a.known || !b.known) return;
		const flips: string[] = [];
		for (let i = 0; i < 100; i++) if (vote(i, a) !== vote(i, b)) flips.push(vote(i, b));
		if (flips.length > 12) return;
		flips.forEach((v, k) =>
			window.setTimeout(() => play('tap', v === 'd' ? 1.15 : 0.8), 160 + k * 45)
		);
	}
	// cell i: 0-59 white voters, 60-99 non-white voters
	function vote(i: number, s: { whiteDem: number; nonDem: number }) {
		return i < 60 ? (i < s.whiteDem ? 'd' : 'r') : i - 60 < s.nonDem ? 'd' : 'r';
	}
	const share = (k: number, of: number) => fmt((100 * k) / of, 1);
	const gap = (s: { whiteDem: number; nonDem: number }) =>
		(100 * s.whiteDem) / 60 - (100 * s.nonDem) / 40;
</script>

{#snippet voters(s: { whiteDem: number; nonDem: number } | null, mini: boolean)}
	{#each [{ key: 'w', label: '60 white voters', start: 0, len: 60 }, { key: 'n', label: '40 non-white voters', start: 60, len: 40 }] as g (g.key)}
		<p class="g g--{g.key}" class:g--mini={mini}>{g.label}</p>
		<div class="ballots" class:ballots--mini={mini}>
			{#each Array.from({ length: g.len }, (_, j) => g.start + j) as i (i)}
				<span
					class="cell {s ? vote(i, s) : 'u'}"
					style={mini ? undefined : `--d:${((i % 10) * 18 + Math.floor(i / 10) * 9) % 220}ms`}
				></span>
			{/each}
		</div>
	{/each}
{/snippet}

<div class="bs">
	<div class="bs__graphic" aria-hidden="true">
		<div class="panel" class:split={step === 4}>
			{#if step < 4}
				<div class="grid-wrap">
					{@render voters(st.known ? st : null, false)}
				</div>
				<div class="readout">
					<p class="ret">
						<span class="label">County return</span>
						<b class="num">{st.known ? st.whiteDem + st.nonDem : '—'}</b> of 100 vote Democratic
					</p>
					<div class="bar">
						<i style="transform:scaleX({st.known ? (st.whiteDem + st.nonDem) / 100 : 0})"></i>
					</div>
					<p class="svy" class:hide={step < 2}>
						<span class="label">A survey would also see</span>
						White {st.whiteDem} of 60 ({share(st.whiteDem, 60)}%) · Non-white {st.nonDem} of 40 ({share(
							st.nonDem,
							40
						)}%)
					</p>
				</div>
			{:else}
				{#each WAYS as w (w.name)}
					<div class="mini">
						<p class="label">{w.name}</p>
						{@render voters(w, true)}
						<p class="ret small"><b class="num">45</b> of 100 Democratic</p>
						<p class="svy small">
							White {share(w.whiteDem, 60)}% · Non-white {share(w.nonDem, 40)}%<br /><b>
								Gap: {gap(w) > 0 ? '+' : ''}{fmt(gap(w), 1)} points
							</b>
						</p>
					</div>
				{/each}
			{/if}
		</div>
		<p class="keyline">
			<span><i class="k k--d"></i>Democratic</span><span><i class="k k--r"></i>Republican</span>
		</p>
	</div>

	<div class="bs__steps">
		<section class="step" data-step="0" bind:this={steps[0]}>
			<p>Picture a county with 100 voters: 60 white and 40 non-white. Each square is one voter.</p>
		</section>
		<section class="step" data-step="1" bind:this={steps[1]}>
			<p>
				In the last election, 50 of them voted for the Democrat: 30 white voters and 20 non-white
				voters.
			</p>
		</section>
		<section class="step" data-step="2" bind:this={steps[2]}>
			<p>
				This time the Democrat gets 45. <strong>One story:</strong> five white voters switched to the
				Republican. Among white voters the Democratic share falls from 50% to 41.7%.
			</p>
		</section>
		<section class="step" data-step="3" bind:this={steps[3]}>
			<p>
				<strong>Another story:</strong> the white voters stayed put and five non-white voters switched
				instead. The non-white Democratic share falls from 50% to 37.5%.
			</p>
		</section>
		<section class="step" data-step="4" bind:this={steps[4]}>
			<p>
				The county return reads 45 of 100 either way. It counts ballots, not who cast them. A survey
				that records each voter’s race can tell the stories apart: in story 1 white voters are 8.3
				points less Democratic than non-white voters; in story 2 they are 12.5 points more.
			</p>
		</section>
	</div>
</div>

<style>
	.bs {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		font-family: var(--f-sans);
	}
	@media (min-width: 900px) {
		.bs {
			grid-template-columns: minmax(16rem, 22rem) minmax(0, 1fr);
			gap: 0 3rem;
		}
		.bs__graphic {
			grid-column: 2;
			grid-row: 1;
		}
		.bs__steps {
			grid-column: 1;
			grid-row: 1;
		}
	}
	.bs__graphic {
		position: sticky;
		top: 3.6rem;
		align-self: start;
		z-index: 1;
		background: var(--paper);
		padding: 0.6rem 0 0.8rem;
	}
	@media (min-width: 900px) {
		.bs__graphic {
			top: 14vh;
			padding: 0;
		}
	}
	.panel {
		display: grid;
		grid-template-columns: minmax(0, 15rem) minmax(0, 1fr);
		gap: 1.2rem;
		align-items: center;
		min-height: 15rem;
	}
	.panel.split {
		grid-template-columns: 1fr 1fr;
		align-items: start;
	}
	.mini .ret.small {
		margin-top: 0.5rem;
	}
	@media (max-width: 560px) {
		.panel {
			grid-template-columns: minmax(0, 9.5rem) minmax(0, 1fr);
			min-height: 11rem;
			gap: 0.9rem;
		}
	}
	.ballots {
		display: grid;
		grid-template-columns: repeat(10, 1fr);
		gap: 3px;
	}
	.ballots--mini {
		gap: 2px;
		max-width: 10rem;
	}
	.cell {
		position: relative;
		aspect-ratio: 1;
		border-radius: 2px;
		background: var(--paper-2);
		box-shadow: inset 0 0 0 1px var(--rule-strong);
	}
	.cell::before,
	.cell::after {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: 2px;
		opacity: 0;
		transition: opacity var(--dur-explain) var(--ease-out);
		transition-delay: var(--d, 0ms);
	}
	.cell::before {
		background: var(--c-dem);
	}
	.cell::after {
		background: var(--c-rep);
	}
	.cell.d::before,
	.cell.r::after {
		opacity: 1;
	}
	@media (prefers-reduced-motion: reduce) {
		.cell::before,
		.cell::after {
			transition-delay: 0ms;
		}
	}
	.ballots--mini .cell::before,
	.ballots--mini .cell::after {
		transition: none;
	}
	.g {
		font-size: 0.74rem;
		font-weight: 650;
		margin: 0 0 0.3rem;
		padding-left: 0.45rem;
		border-left: 3px solid currentColor;
		line-height: 1.1;
	}
	.g + .ballots + .g,
	.ballots + .g {
		margin-top: 0.7rem;
	}
	.g--mini {
		font-size: 0.68rem;
	}
	.g--w {
		color: var(--c-white-ink);
	}
	.g--n {
		color: var(--c-nonwhite-ink);
	}
	.readout .label {
		display: block;
		margin-bottom: 0.15rem;
	}
	.ret {
		font-size: 0.95rem;
	}
	.ret b {
		font: 800 2.4rem/1 var(--f-display);
		margin-right: 0.15rem;
	}
	.ret.small b {
		font-size: 1.7rem;
	}
	.bar {
		height: 8px;
		margin: 0.5rem 0 1rem;
		background: var(--c-rep);
		border-radius: 999px;
		overflow: hidden;
	}
	.bar i {
		display: block;
		height: 100%;
		background: var(--c-dem);
		transform-origin: left center;
		transition: transform var(--dur-explain) var(--ease-out);
	}
	.svy {
		font-size: 0.85rem;
		line-height: 1.45;
		color: var(--ink-2);
		transition: opacity var(--dur-state) var(--ease-out);
	}
	.svy.hide {
		opacity: 0;
	}
	.svy.small {
		font-size: 0.8rem;
	}
	.mini {
		animation: rise var(--dur-explain) var(--ease-out) both;
	}
	.mini:nth-child(2) {
		animation-delay: 80ms;
	}
	@keyframes rise {
		from {
			opacity: 0;
			transform: translateY(8px);
		}
	}
	.keyline {
		display: flex;
		flex-wrap: wrap;
		gap: 0.3rem 0.9rem;
		margin-top: 0.7rem;
		font-size: 0.75rem;
		color: var(--ink-3);
	}
	.keyline span {
		display: inline-flex;
		align-items: center;
		gap: 0.3rem;
	}
	.k {
		width: 0.7rem;
		height: 0.7rem;
		border-radius: 2px;
	}
	.k--d {
		background: var(--c-dem);
	}
	.k--r {
		background: var(--c-rep);
	}

	.bs__steps {
		padding-bottom: 20vh;
	}
	.step {
		min-height: 62vh;
		display: flex;
		align-items: center;
		padding: 1rem 0;
	}
	.step:first-child {
		min-height: 40vh;
	}
	.step p {
		font-family: var(--f-serif);
		font-size: 1.08rem;
		line-height: 1.55;
		padding: 1rem 1.1rem;
		background: var(--paper);
		border: 1px solid var(--rule);
		border-left: 4px solid var(--amber);
		border-radius: 4px;
		box-shadow: 0 8px 24px -18px rgba(22, 34, 43, 0.45);
	}
	@media (max-width: 899px) {
		.step {
			min-height: 75vh;
			align-items: flex-end;
		}
	}
</style>
