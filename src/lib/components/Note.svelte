<!-- A term with a short explanation. Wide screens: the note sits in the margin.
     Narrow screens: tap the term to open the note under the line. -->
<script lang="ts">
	import type { Snippet } from 'svelte';

	let { term, children }: { term: string; children: Snippet } = $props();
	let open = $state(false);
	const uid = $props.id();
	const id = `note-${uid}`;
</script>

<span class="wrap">
	<button
		type="button"
		class="term"
		aria-expanded={open}
		aria-controls={id}
		onclick={() => (open = !open)}
	>
		{term}<span class="mark" aria-hidden="true"></span>
	</button><span class="note" class:open {id} role="note">
		<span class="note__term">{term}.</span>
		{@render children()}
	</span>
</span>

<style>
	.wrap {
		counter-increment: note;
	}
	.term {
		all: unset;
		cursor: pointer;
		text-decoration-line: underline;
		text-decoration-style: dotted;
		text-decoration-thickness: 1.5px;
		text-decoration-color: var(--amber-deep);
		text-underline-offset: 0.2em;
	}
	.term:focus-visible {
		outline: 2.5px solid var(--focus);
		outline-offset: 2px;
		border-radius: 2px;
	}
	.mark::after {
		content: counter(note);
		font-family: var(--f-sans);
		font-size: 0.62em;
		font-weight: 700;
		color: var(--amber-deep);
		vertical-align: super;
		line-height: 0;
		margin-left: 0.1em;
	}
	.note {
		display: none;
		font-family: var(--f-sans);
		font-size: 0.86rem;
		line-height: 1.5;
		color: var(--ink-2);
		font-weight: 400;
	}
	.note::before {
		content: counter(note) '  ';
		font-weight: 700;
		color: var(--amber-deep);
	}
	.note__term {
		font-weight: 700;
		color: var(--ink);
	}
	.note.open {
		display: block;
		margin: 0.6rem 0 0.8rem;
		padding: 0.7rem 0.85rem;
		background: var(--paper-2);
		border-left: 3px solid var(--amber);
		animation: note-in var(--dur-state) var(--ease-out);
	}
	@keyframes note-in {
		from {
			opacity: 0;
			transform: translateY(-4px);
		}
	}
	@media (min-width: 1180px) {
		.term {
			cursor: default;
		}
		.note,
		.note.open {
			display: block;
			float: right;
			clear: right;
			width: 14.5rem;
			margin: 0.25rem -17.5rem 0.9rem 0;
			padding: 0 0 0 0.7rem;
			background: none;
			border-left: 2px solid var(--amber);
			animation: none;
		}
	}
</style>
