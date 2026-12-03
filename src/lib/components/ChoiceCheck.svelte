<!-- Pick one of three answers; each choice explains why it is right or wrong. The right one marks
     the part as done. Native radios, so arrow keys and screen readers work as usual. -->
<script lang="ts">
	import { play } from '#lib/sound.svelte.ts';
	import { quiz, setDone } from '#lib/quiz.svelte.ts';

	let {
		id,
		legend,
		options
	}: {
		id: string;
		legend: string;
		options: { label: string; correct?: boolean; why: string }[];
	} = $props();

	let chosen = $state<number | null>(null);
	$effect(() => {
		void quiz.round;
		chosen = null;
	});

	function choose(i: number) {
		chosen = i;
		play(options[i].correct ? 'ok' : 'no');
		if (options[i].correct) setDone(id, true);
	}
	const picked = $derived(chosen === null ? null : options[chosen]);
</script>

<fieldset class="cc" data-state={picked ? (picked.correct ? 'ok' : 'bad') : ''}>
	<legend>{legend}</legend>
	<div class="cc__opts">
		{#each options as o, i (o.label)}
			<label
				class="cc__opt"
				class:is-on={chosen === i}
				data-v={chosen === i ? (o.correct ? 'ok' : 'bad') : ''}
			>
				<input
					type="radio"
					name="cc-{id}"
					value={i}
					checked={chosen === i}
					onchange={() => choose(i)}
				/>
				<span class="cc__dot" aria-hidden="true"></span>
				<span class="cc__label">{o.label}</span>
			</label>
		{/each}
	</div>
	<p class="cc__fb" role="status">
		{#if picked}<b>{picked.correct ? 'Right.' : 'Not quite.'}</b> {picked.why}{/if}
	</p>
</fieldset>

<style>
	.cc {
		margin: 0.85rem 0 0;
		padding: 0;
		border: 0;
		min-width: 0;
		font-family: var(--f-sans);
	}
	legend {
		padding: 0;
		margin-bottom: 0.5rem;
		font-size: 0.8rem;
		font-weight: 650;
		color: var(--ink-2);
	}
	.cc__opts {
		display: grid;
		gap: 0.4rem;
	}
	.cc__opt {
		position: relative;
		display: flex;
		align-items: flex-start;
		gap: 0.65rem;
		padding: 0.65rem 0.8rem;
		background: #fff;
		border: 1.5px solid var(--rule);
		border-radius: 9px;
		cursor: pointer;
		touch-action: manipulation;
		-webkit-tap-highlight-color: transparent;
		font-size: 0.92rem;
		line-height: 1.4;
		transition:
			border-color var(--dur-ui) var(--ease-out),
			background-color var(--dur-ui) var(--ease-out),
			transform var(--dur-press) var(--ease-out);
	}
	.cc__opt:active {
		transform: scale(0.985);
	}
	.cc__opt input {
		position: absolute;
		inset: 0;
		opacity: 0;
		margin: 0;
		cursor: pointer;
	}
	.cc__dot {
		flex: none;
		position: relative;
		width: 1.1rem;
		height: 1.1rem;
		margin-top: 0.1rem;
		border: 1.5px solid var(--rule-strong);
		border-radius: 50%;
		transition:
			border-color var(--dur-ui) var(--ease-out),
			background-color var(--dur-ui) var(--ease-out);
	}
	.cc__dot::after {
		content: '';
		position: absolute;
		inset: 3px;
		border-radius: 50%;
		background: #fff;
		transform: scale(0.4);
		opacity: 0;
		transition:
			transform var(--dur-ui) var(--ease-out),
			opacity var(--dur-ui) var(--ease-out);
	}
	.cc__opt.is-on .cc__dot::after {
		transform: none;
		opacity: 1;
	}
	.cc__opt input:focus-visible ~ .cc__label {
		outline: 2.5px solid var(--focus);
		outline-offset: 2px;
		border-radius: 2px;
	}
	@media (hover: hover) and (pointer: fine) {
		.cc__opt:not(.is-on):hover {
			border-color: var(--ink-2);
		}
	}
	.cc__opt[data-v='ok'] {
		border-color: var(--ok);
		background: var(--ok-soft);
	}
	.cc__opt[data-v='ok'] .cc__dot {
		border-color: var(--ok);
		background: var(--ok);
	}
	.cc__opt[data-v='bad'] {
		border-color: var(--bad);
		background: var(--bad-soft);
	}
	.cc__opt[data-v='bad'] .cc__dot {
		border-color: var(--bad);
		background: var(--bad);
	}
	.cc__fb {
		min-height: 1.4rem;
		margin-top: 0.55rem;
		font-size: 0.88rem;
		line-height: 1.45;
		color: var(--ink-2);
	}
	.cc[data-state='ok'] .cc__fb b {
		color: var(--ok);
	}
	.cc[data-state='bad'] .cc__fb b {
		color: var(--bad);
	}
</style>
