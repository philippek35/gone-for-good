<!-- Illustration (made-up numbers): one county return, two different stories behind it.
     Scroll-driven: the text steps scroll past a sticky ballot grid. Works without JavaScript
     (all steps readable; the grid shows the first state). -->
<script lang="ts">
	import { onMount } from 'svelte';
	import { fmt } from '#lib/format.ts';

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
	/** The step shown before this one: it decides how the new ballots arrive. */
	let from = $state(0);
	let steps: HTMLElement[] = $state([]);

	function go(n: number) {
		if (n === step) return;
		from = step;
		step = n;
	}

	onMount(() => {
		const io = new IntersectionObserver(
			(entries) => {
				for (const e of entries) {
					if (e.isIntersecting) go(Number((e.target as HTMLElement).dataset.step));
				}
			},
			{ rootMargin: '-55% 0px -40% 0px' }
		);
		steps.forEach((s) => io.observe(s));
		return () => io.disconnect();
	});

	const st = $derived(STAGES[step]);

	// no sound here: it would play just from scrolling while reading

	// cell i: 0-59 white voters, 60-99 non-white voters
	function vote(i: number, s: { whiteDem: number; nonDem: number }) {
		return i < 60 ? (i < s.whiteDem ? 'd' : 'r') : i - 60 < s.nonDem ? 'd' : 'r';
	}
	const share = (k: number, of: number) => fmt((100 * k) / of, 1);
	const gap = (s: { whiteDem: number; nonDem: number }) =>
		(100 * s.whiteDem) / 60 - (100 * s.nonDem) / 40;

	// Ballots drop into their box from above. The first time, the bottom row lands first and
	// the rest stack on top; when voters switch, only their ballots drop, and in steps 2 and 3
	// the voters who did not switch fade back so the switchers stand out.
	const jitter = (i: number) => ((i * 7919) % 101) / 100; // fixed, so server and browser agree
	function delay(i: number, row: number, rows: number) {
		const firstFill = !STAGES[from].known;
		return Math.round((firstFill ? (rows - 1 - row) * 70 : 0) + jitter(i) * 160);
	}
	const switched = (i: number) =>
		(step === 2 || step === 3) && vote(i, STAGES[step]) !== vote(i, STAGES[1]);
	// the ballot that was there before stays underneath until the new one lands
	const under = (i: number) =>
		STAGES[from].known && from !== 4 && vote(i, STAGES[from]) !== vote(i, STAGES[step]);
</script>

{#snippet voters(s: { whiteDem: number; nonDem: number } | null, mini: boolean)}
	{#each [{ key: 'w', label: '60 white voters', start: 0, len: 60 }, { key: 'n', label: '40 non-white voters', start: 60, len: 40 }] as g (g.key)}
		<p class="g g--{g.key}" class:g--mini={mini}>{g.label}</p>
		<div class="ballots" class:ballots--mini={mini}>
			{#each Array.from({ length: g.len }, (_, j) => g.start + j) as i (i)}
				{@const c = s ? vote(i, s) : 'u'}
				{@const row = Math.floor((i - g.start) / 10)}
				<span class="cell" class:dim={!mini && (step === 2 || step === 3) && !switched(i)}>
					{#key c}
						{#if !mini && under(i)}
							<i
								class="under {vote(i, STAGES[from])}"
								style="--d:{delay(i, row, g.len / 10)}ms;--r:{row}"
							></i>
						{/if}
						{#if c !== 'u'}
							<i class="tile {c}" style="--d:{delay(i, row, g.len / 10)}ms;--r:{row}"></i>
						{/if}
					{/key}
				</span>
			{/each}
		</div>
	{/each}
{/snippet}

<div class="bs">
	<div class="bs__graphic" aria-hidden="true">
		<div class="panel" class:split={step === 4}>
			{#if step < 4}
				<!-- coming back from the two stories, the grid is simply there again -->
				<div class="grid-wrap" class:instant={from === 4}>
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
	/* each group is a ballot box: ballots drop in from above its top edge */
	.ballots:not(.ballots--mini) {
		overflow: hidden;
	}
	.cell {
		position: relative;
		aspect-ratio: 1;
		border-radius: 2px;
		background: var(--paper-2);
		box-shadow: inset 0 0 0 1px var(--rule-strong);
	}
	.tile,
	.under {
		position: absolute;
		inset: 0;
		border-radius: 2px;
	}
	.d {
		background: var(--c-dem);
	}
	.r {
		background: var(--c-rep);
	}
	.tile {
		z-index: 1;
		/* falls further from lower rows, so it takes a little longer */
		animation: drop calc(340ms + var(--r) * 30ms) cubic-bezier(0.55, 0, 0.8, 0.3) var(--d) backwards;
		transition: opacity var(--dur-state) var(--ease-out);
	}
	@keyframes drop {
		from {
			transform: translateY(calc((var(--r) + 1.3) * (-100% - 3px)));
		}
		88% {
			transform: translateY(0);
		}
		94% {
			transform: translateY(-2px);
		}
		to {
			transform: none;
		}
	}
	/* the old ballot, until the new one has landed on it */
	.under {
		animation: hold calc(var(--d) + 340ms + var(--r) * 30ms) step-end both;
	}
	@keyframes hold {
		to {
			opacity: 0;
		}
	}
	.cell.dim .tile {
		opacity: 0.32;
	}
	.instant .tile,
	.ballots--mini .tile {
		animation: none;
	}
	.instant .under {
		display: none;
	}
	@media (prefers-reduced-motion: reduce) {
		.tile {
			animation: appear var(--dur-explain) var(--ease-out) backwards;
		}
		.under {
			display: none;
		}
	}
	@keyframes appear {
		from {
			opacity: 0;
		}
	}
	.g {
		font-size: 0.74rem;
		font-weight: 650;
		margin: 0 0 0.3rem;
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
		padding: 1rem 1.15rem;
		background: var(--card);
		border: 1px solid var(--rule);
		border-radius: 3px;
		box-shadow: 0 1px 2px rgba(22, 34, 43, 0.05);
	}
	@media (max-width: 899px) {
		.step {
			min-height: 75vh;
			align-items: flex-end;
		}
	}
</style>
