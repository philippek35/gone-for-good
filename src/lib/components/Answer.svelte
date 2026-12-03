<!-- A fold-out worked answer. Native <details>, so it works without JavaScript and with find-in-page. -->
<script lang="ts">
	import type { Snippet } from 'svelte';
	let { label = 'Show the answer', children }: { label?: string; children: Snippet } = $props();
</script>

<details class="ans">
	<summary><span class="ans__icon" aria-hidden="true"></span>{label}</summary>
	<div class="ans__body">{@render children()}</div>
</details>

<style>
	.ans {
		margin-top: 0.6rem;
		font-family: var(--f-sans);
	}
	.ans summary {
		display: inline-flex;
		align-items: center;
		gap: 0.5rem;
		cursor: pointer;
		list-style: none;
		font-size: 0.86rem;
		font-weight: 650;
		min-height: 2.15rem;
		padding: 0.3rem 0.8rem 0.3rem 0.6rem;
		border: 1.5px solid var(--ink);
		border-radius: 999px;
		transition: transform var(--dur-press) var(--ease-out);
		touch-action: manipulation;
	}
	.ans summary::-webkit-details-marker {
		display: none;
	}
	.ans summary:active {
		transform: scale(0.97);
	}
	.ans__icon {
		position: relative;
		width: 0.7rem;
		height: 0.7rem;
	}
	.ans__icon::before,
	.ans__icon::after {
		content: '';
		position: absolute;
		left: 0;
		top: calc(50% - 1px);
		width: 100%;
		height: 2px;
		background: currentColor;
		transition: transform var(--dur-state) var(--ease-out);
	}
	.ans__icon::after {
		transform: rotate(90deg);
	}
	.ans[open] .ans__icon::after {
		transform: rotate(0deg);
	}
	.ans::details-content {
		block-size: 0;
		overflow: clip;
		transition:
			block-size var(--dur-state) var(--ease-out),
			content-visibility var(--dur-state) allow-discrete;
	}
	.ans[open]::details-content {
		block-size: auto;
	}
	.ans__body {
		margin-top: 0.7rem;
		padding: 0.85rem 1rem;
		background: var(--paper-2);
		border-left: 3px solid var(--amber);
		border-radius: 0 6px 6px 0;
		font-size: 0.92rem;
		line-height: 1.55;
	}
	.ans__body :global(p + p) {
		margin-top: 0.6em;
	}
	@media print {
		.ans::details-content {
			block-size: auto;
		}
	}
</style>
