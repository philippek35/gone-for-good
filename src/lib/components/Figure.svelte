<!-- Numbered figure or table: label, title, source tag, body, caption, source line. -->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import SourceTag from './SourceTag.svelte';
	import type { Kind } from '#lib/provenance.ts';

	let {
		id,
		kind = 'Figure',
		n,
		title,
		tags = [],
		width = 'wide',
		children,
		caption,
		source
	}: {
		id: string;
		kind?: 'Figure' | 'Table';
		n: number;
		title: string;
		tags?: Kind[];
		width?: 'wide' | 'text';
		children: Snippet;
		caption?: Snippet;
		source?: Snippet;
	} = $props();
</script>

<figure class="fig {width === 'wide' ? 'col-wide' : 'col'}" {id} aria-labelledby="{id}-title">
	<header class="fig__head">
		<p class="fig__n">{kind} {n}</p>
		<h3 class="fig__title" id="{id}-title">{title}</h3>
		{#if tags.length}
			<p class="fig__tags">
				{#each tags as t (t)}<SourceTag kind={t} />{/each}
			</p>
		{/if}
	</header>
	<div class="fig__body">
		{@render children()}
	</div>
	{#if caption || source}
		<figcaption class="fig__cap">
			{#if caption}<p class="fig__caption">{@render caption()}</p>{/if}
			{#if source}<p class="fig__source"><span>Source:</span> {@render source()}</p>{/if}
		</figcaption>
	{/if}
</figure>

<style>
	.fig {
		clear: both;
		margin-block: clamp(2.2rem, 5vw, 3.5rem);
		padding-top: 0.9rem;
		border-top: 2px solid var(--ink);
	}
	.fig__head {
		display: grid;
		grid-template-columns: 1fr auto;
		align-items: start;
		gap: 0.15rem 1rem;
		margin-bottom: 1.1rem;
	}
	.fig__n {
		grid-column: 1 / -1;
		font-family: var(--f-sans);
		font-size: var(--fs-label);
		font-weight: 700;
		color: var(--amber-deep);
		letter-spacing: 0.02em;
	}
	.fig__title {
		font-family: var(--f-sans);
		font-size: clamp(1.02rem, 0.95rem + 0.35vw, 1.2rem);
		font-weight: 700;
		line-height: 1.3;
		max-width: 46rem;
	}
	.fig__tags {
		display: flex;
		flex-wrap: wrap;
		gap: 0.35rem;
		justify-content: flex-end;
	}
	@media (max-width: 640px) {
		.fig__head {
			grid-template-columns: 1fr;
		}
		.fig__tags {
			justify-content: flex-start;
			margin-top: 0.4rem;
		}
	}
	.fig__cap {
		margin-top: 1rem;
		padding-top: 0.7rem;
		border-top: 1px solid var(--rule);
		font-family: var(--f-sans);
		font-size: var(--fs-small);
		line-height: 1.5;
		color: var(--ink-2);
		max-width: 48rem;
	}
	.fig__caption + .fig__source {
		margin-top: 0.45rem;
	}
	.fig__source span {
		font-weight: 700;
		color: var(--ink);
	}
</style>
