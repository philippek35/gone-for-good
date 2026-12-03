<!-- Progress across the three questions: one segment per part, grouped by question.
     Kept only in this browser; "Start again" empties every answer box. -->
<script lang="ts">
	import { onMount } from 'svelte';
	import { PARTS, quiz, loadQuiz, resetQuiz } from '#lib/quiz.svelte.ts';

	onMount(loadQuiz);
	const done = $derived(PARTS.filter((p) => quiz.done[p]).length);
	const all = $derived(done === PARTS.length);
</script>

<div class="qp" class:all>
	<div class="qp__bar" aria-hidden="true">
		{#each [0, 1, 2] as q (q)}
			<span class="qp__group">
				{#each PARTS.slice(q * 3, q * 3 + 3) as p (p)}<i class:on={quiz.done[p]}></i>{/each}
			</span>
		{/each}
	</div>
	<p class="qp__text" role="status">
		<b class="num">{done} of {PARTS.length}</b> parts done{all
			? ': all three questions finished.'
			: '.'}
		<span class="qp__note">Saved only in this browser.</span>
	</p>
	<button type="button" class="qp__reset" class:hidden={done === 0} onclick={resetQuiz}>
		Start again
	</button>
</div>

<style>
	.qp {
		display: grid;
		grid-template-columns: minmax(0, 1fr) auto;
		align-items: center;
		gap: 0.5rem 1.1rem;
		font-family: var(--f-sans);
		font-size: 0.86rem;
		color: var(--ink-2);
	}
	.qp__bar {
		display: flex;
		gap: 0.6rem;
	}
	.qp__group {
		display: flex;
		gap: 3px;
	}
	.qp__group i {
		position: relative;
		width: 1.6rem;
		height: 0.45rem;
		border-radius: 2px;
		background: var(--paper-2);
		box-shadow: inset 0 0 0 1px var(--rule);
		overflow: hidden;
	}
	/* each part fills from the left when it is done */
	.qp__group i::after {
		content: '';
		position: absolute;
		inset: 0;
		background: var(--ink);
		transform: scaleX(0);
		transform-origin: left;
		transition: transform var(--dur-state) var(--ease-out);
	}
	.qp__group i.on::after {
		transform: none;
	}
	.all .qp__group i::after {
		background: var(--ok);
	}
	.qp__text {
		grid-column: 1;
		margin: 0;
	}
	.qp__text b {
		color: var(--ink);
	}
	.qp__note {
		color: var(--ink-3);
		margin-left: 0.3rem;
	}
	.qp__reset {
		grid-column: 2;
		grid-row: 1 / 3;
		min-height: 2.1rem;
		padding: 0.3rem 0.85rem;
		font: inherit;
		font-weight: 650;
		color: var(--ink);
		background: transparent;
		border: 1.5px solid var(--rule-strong);
		border-radius: 999px;
		cursor: pointer;
		touch-action: manipulation;
		transition:
			transform var(--dur-press) var(--ease-out),
			border-color var(--dur-ui) var(--ease-out),
			opacity var(--dur-ui) var(--ease-out);
	}
	.qp__reset:active {
		transform: scale(0.96);
	}
	.qp__reset.hidden {
		visibility: hidden;
		opacity: 0;
	}
	@media (hover: hover) and (pointer: fine) {
		.qp__reset:hover {
			border-color: var(--ink);
		}
	}
</style>
