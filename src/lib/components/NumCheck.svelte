<!-- Type a number, press Check: right, close, wrong sign, or not yet (with a hint).
     A right answer marks the part as done. Answers come from the number registry. -->
<script lang="ts">
	import { play } from '#lib/sound.svelte.ts';
	import { prefersReducedMotion } from 'svelte/motion';
	import { parseNumber, quiz, setDone } from '#lib/quiz.svelte.ts';

	type Field = { label: string; answer: number; tol: number };
	type Verdict = 'ok' | 'close' | 'sign' | 'bad' | 'empty';

	let {
		id,
		fields,
		hint,
		success,
		interval = false
	}: {
		id: string;
		fields: Field[];
		hint: string;
		success: string;
		/** two fields that form an interval: accept them in either order */
		interval?: boolean;
	} = $props();

	let values = $state<string[]>([]);
	let verdicts = $state<Verdict[] | null>(null);
	let rowEl: HTMLDivElement | undefined = $state();

	$effect(() => {
		// start empty, and empty again when the reader starts the questions over
		void quiz.round;
		values = fields.map(() => '');
		verdicts = null;
	});

	function judge(x: number | null, f: Field): Verdict {
		if (x === null) return 'empty';
		const d = Math.abs(x - f.answer);
		if (d <= f.tol) return 'ok';
		if (f.answer !== 0 && Math.abs(-x - f.answer) <= f.tol) return 'sign';
		if (d <= 4 * f.tol) return 'close';
		return 'bad';
	}

	const SCORE: Record<Verdict, number> = { ok: 3, close: 2, sign: 1, bad: 0, empty: 0 };
	const score = (vs: Verdict[]) => vs.reduce((s, v) => s + SCORE[v], 0);

	function check(e: SubmitEvent) {
		e.preventDefault();
		const xs = values.map(parseNumber);
		verdicts = fields.map((f, i) => judge(xs[i], f));
		// An interval may be typed either way round: keep the reading that comes closer.
		// (Comparing the order first would hide a sign slip: 0.299 and 0.169 are the right
		// bounds without their minus signs, but in the wrong order once the signs are off.)
		if (interval && xs.length === 2) {
			const swapped = fields.map((f, i) => judge(xs[1 - i], f));
			if (score(swapped) > score(verdicts)) verdicts = swapped;
		}
		play(verdicts.every((v) => v === 'ok') ? 'ok' : 'no');
		if (verdicts.every((v) => v === 'ok')) {
			setDone(id, true);
		} else if (!prefersReducedMotion.current) {
			rowEl?.animate(
				[
					{ transform: 'translateX(0)' },
					{ transform: 'translateX(-5px)' },
					{ transform: 'translateX(4px)' },
					{ transform: 'translateX(-2px)' },
					{ transform: 'translateX(0)' }
				],
				{ duration: 280, easing: 'ease-out' }
			);
		}
	}

	const status = $derived.by(() => {
		if (!verdicts) return '';
		if (verdicts.every((v) => v === 'ok')) return 'ok';
		if (verdicts.includes('empty')) return 'empty';
		if (verdicts.includes('sign')) return 'sign';
		if (verdicts.every((v) => v === 'ok' || v === 'close')) return 'close';
		return 'bad';
	});
	const message = $derived(
		{
			'': '',
			ok: `Right. ${success}`,
			empty: 'Type a number in each box, for example −0.25.',
			sign: 'Check the sign.',
			close: `Close. Check your rounding. ${hint}`,
			bad: `Not yet. ${hint}`
		}[status]
	);
</script>

<form class="nc" data-state={status} onsubmit={check} novalidate>
	<div class="nc__row" bind:this={rowEl}>
		{#each fields as f, i (f.label)}
			<label class="nc__field" data-v={verdicts?.[i] ?? ''}>
				<span class="nc__label">{f.label}</span>
				<input
					type="text"
					autocomplete="off"
					autocapitalize="off"
					spellcheck="false"
					enterkeyhint="done"
					placeholder="0.000"
					bind:value={values[i]}
					oninput={() => (verdicts = null)}
				/>
			</label>
		{/each}
		<button class="nc__btn" type="submit">Check</button>
	</div>
	<p class="nc__fb" role="status">
		{#if message}<span class="nc__icon" aria-hidden="true"></span>{message}{/if}
	</p>
</form>

<style>
	.nc {
		margin-top: 0.85rem;
		font-family: var(--f-sans);
	}
	.nc__row {
		display: flex;
		flex-wrap: wrap;
		align-items: flex-end;
		gap: 0.6rem;
	}
	.nc__field {
		display: grid;
		gap: 0.25rem;
		flex: 1 1 8.5rem;
		max-width: 12rem;
	}
	.nc__label {
		font-size: 0.76rem;
		font-weight: 650;
		color: var(--ink-2);
	}
	input {
		width: 100%;
		min-height: 2.75rem;
		padding: 0.5rem 0.7rem;
		font: 600 1rem/1.2 var(--f-sans);
		font-variant-numeric: tabular-nums;
		color: var(--ink);
		background: #fff;
		border: 1.5px solid var(--rule-strong);
		border-radius: 8px;
		transition:
			border-color var(--dur-ui) var(--ease-out),
			box-shadow var(--dur-ui) var(--ease-out),
			background-color var(--dur-ui) var(--ease-out);
	}
	input::placeholder {
		color: #9aa3a8;
	}
	input:focus {
		outline: none;
		border-color: var(--ink);
		box-shadow: 0 0 0 3px rgba(31, 95, 191, 0.25);
	}
	[data-v='ok'] input {
		border-color: var(--ok);
		background: var(--ok-soft);
	}
	[data-v='close'] input,
	[data-v='sign'] input {
		border-color: var(--amber-deep);
		background: #fbf1d3;
	}
	[data-v='bad'] input,
	[data-v='empty'] input {
		border-color: var(--bad);
		background: var(--bad-soft);
	}
	.nc__btn {
		min-height: 2.75rem;
		padding: 0.5rem 1.15rem;
		font-size: 0.9rem;
		font-weight: 700;
		color: var(--paper);
		background: var(--ink);
		border: 0;
		border-radius: 8px;
		cursor: pointer;
		touch-action: manipulation;
		box-shadow:
			0 1px 0 rgba(255, 255, 255, 0.12) inset,
			0 2px 6px -2px rgba(22, 34, 43, 0.5);
		transition:
			transform var(--dur-press) var(--ease-out),
			background-color var(--dur-ui) var(--ease-out);
	}
	.nc__btn:active {
		transform: scale(0.96);
	}
	@media (hover: hover) and (pointer: fine) {
		.nc__btn:hover {
			background: #24343f;
		}
	}
	.nc__fb {
		display: flex;
		align-items: flex-start;
		gap: 0.45rem;
		min-height: 1.4rem;
		margin-top: 0.55rem;
		font-size: 0.88rem;
		line-height: 1.45;
		color: var(--ink-2);
	}
	.nc[data-state='ok'] .nc__fb {
		color: var(--ok);
		font-weight: 600;
	}
	.nc[data-state='bad'] .nc__fb,
	.nc[data-state='empty'] .nc__fb {
		color: var(--bad);
	}
	.nc[data-state='close'] .nc__fb,
	.nc[data-state='sign'] .nc__fb {
		color: var(--amber-deep);
	}
	/* a filled circle in the feedback colour with a white glyph: ! or ✓ */
	.nc__icon {
		position: relative;
		flex: none;
		width: 1.1rem;
		height: 1.1rem;
		margin-top: 0.12rem;
		border-radius: 50%;
		background: currentColor;
		--icon: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M8 3v6M8 11.5v1.5' stroke='%23000' stroke-width='2.2' stroke-linecap='round'/%3E%3C/svg%3E");
		animation: pop var(--dur-ui) var(--ease-out);
	}
	.nc[data-state='ok'] .nc__icon {
		--icon: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M3.5 8.5l3 3 6-7' fill='none' stroke='%23000' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
	}
	.nc__icon::after {
		content: '';
		position: absolute;
		inset: 0;
		background: #fff;
		mask: var(--icon) center / 75% no-repeat;
		-webkit-mask: var(--icon) center / 75% no-repeat;
	}
	@keyframes pop {
		from {
			opacity: 0;
			transform: scale(0.6);
		}
	}
</style>
