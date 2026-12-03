<!-- One part of an exam question: prompt, an optional answer widget, the worked answer and a
     Done toggle. A right answer in the widget ticks Done by itself. -->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import Answer from './Answer.svelte';
	import { quiz, setDone } from '#lib/quiz.svelte.ts';

	let {
		id,
		letter,
		children,
		task,
		answer
	}: { id: string; letter: string; children: Snippet; task?: Snippet; answer: Snippet } = $props();
	const done = $derived(!!quiz.done[id]);
</script>

<li class="part" class:done>
	<span class="part__mark" aria-hidden="true">
		<span class="part__letter">{letter}</span>
		<svg class="part__tick" viewBox="0 0 16 16"><path d="M3.5 8.5l3 3 6-7" /></svg>
	</span>
	<div class="part__body">
		<div class="part__prompt">
			<span class="visually-hidden">Part {letter}.</span>
			{@render children()}
		</div>
		{#if task}{@render task()}{/if}
		<div class="part__foot">
			<Answer>{@render answer()}</Answer>
			<button
				type="button"
				class="part__done"
				aria-pressed={done}
				onclick={() => setDone(id, !done)}
			>
				<span class="part__box" aria-hidden="true"></span><span class="visually-hidden">
					Part {letter}:
				</span>Done
			</button>
		</div>
	</div>
</li>

<style>
	.part {
		display: grid;
		grid-template-columns: 2rem minmax(0, 1fr);
		gap: 0 0.85rem;
		padding: 1.15rem 0;
		border-top: 1px solid var(--rule);
	}
	.part__mark {
		position: relative;
		display: grid;
		place-items: center;
		width: 2rem;
		height: 2rem;
		border-radius: 50%;
		border: 1.5px solid var(--ink);
		font: 800 1.05rem/1 var(--f-display);
		text-transform: lowercase;
		transition:
			background-color var(--dur-ui) var(--ease-out),
			border-color var(--dur-ui) var(--ease-out),
			color var(--dur-ui) var(--ease-out);
	}
	.part__letter,
	.part__tick {
		grid-area: 1 / 1;
		transition:
			opacity var(--dur-ui) var(--ease-out),
			transform var(--dur-ui) var(--ease-out);
	}
	.part__tick {
		width: 1.05rem;
		height: 1.05rem;
		fill: none;
		stroke: #fff;
		stroke-width: 2.4;
		stroke-linecap: round;
		stroke-linejoin: round;
		opacity: 0;
		transform: scale(0.6);
	}
	.done .part__mark {
		background: var(--ok);
		border-color: var(--ok);
	}
	.done .part__letter {
		opacity: 0;
		transform: scale(0.6);
	}
	.done .part__tick {
		opacity: 1;
		transform: none;
	}
	.part__prompt {
		font-size: 1rem;
		line-height: 1.55;
		padding-top: 0.2rem;
	}
	.part__foot {
		position: relative;
	}
	.part__done {
		position: absolute;
		top: 0.6rem;
		right: 0;
		display: inline-flex;
		align-items: center;
		gap: 0.45rem;
		min-height: 2.15rem;
		padding: 0.3rem 0.8rem 0.3rem 0.55rem;
		font-family: var(--f-sans);
		font-size: 0.84rem;
		font-weight: 650;
		color: var(--ink-2);
		background: transparent;
		border: 1.5px solid var(--rule-strong);
		border-radius: 999px;
		cursor: pointer;
		touch-action: manipulation;
		transition:
			transform var(--dur-press) var(--ease-out),
			border-color var(--dur-ui) var(--ease-out),
			background-color var(--dur-ui) var(--ease-out),
			color var(--dur-ui) var(--ease-out);
	}
	.part__done:active {
		transform: scale(0.96);
	}
	.part__box {
		position: relative;
		width: 0.95rem;
		height: 0.95rem;
		border: 1.5px solid currentColor;
		border-radius: 4px;
		transition: background-color var(--dur-ui) var(--ease-out);
	}
	.part__box::after {
		content: '';
		position: absolute;
		left: 0.24rem;
		top: 0.06rem;
		width: 0.28rem;
		height: 0.52rem;
		border: solid #fff;
		border-width: 0 2px 2px 0;
		transform: rotate(45deg) scale(0.4);
		opacity: 0;
		transition:
			transform var(--dur-ui) var(--ease-out),
			opacity var(--dur-ui) var(--ease-out);
	}
	.part__done[aria-pressed='true'] {
		color: var(--ok);
		border-color: var(--ok);
		background: var(--ok-soft);
	}
	.part__done[aria-pressed='true'] .part__box {
		background: var(--ok);
		border-color: var(--ok);
	}
	.part__done[aria-pressed='true'] .part__box::after {
		transform: rotate(45deg);
		opacity: 1;
	}
	@media (hover: hover) and (pointer: fine) {
		.part__done:not([aria-pressed='true']):hover {
			border-color: var(--ink);
			color: var(--ink);
		}
	}
	@media (max-width: 420px) {
		.part {
			grid-template-columns: 1.7rem minmax(0, 1fr);
			gap: 0 0.6rem;
		}
		.part__mark {
			width: 1.7rem;
			height: 1.7rem;
		}
	}
</style>
