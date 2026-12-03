<!-- Section opening: number, claim headline, standfirst. -->
<script lang="ts">
	import type { Snippet } from 'svelte';

	let {
		id,
		n,
		kicker,
		title,
		children
	}: { id: string; n: string; kicker: string; title: string; children: Snippet } = $props();
</script>

<section {id} class="sec" aria-labelledby="{id}-h" data-title={kicker}>
	<header class="sec__head col">
		<p class="sec__kicker"><span class="sec__n">{n}</span>{kicker}</p>
		<h2 id="{id}-h">{title}</h2>
	</header>
	{@render children()}
</section>

<style>
	.sec {
		clear: both;
		padding-top: var(--section-gap);
	}
	.sec__head {
		margin-bottom: 1.6rem;
	}
	.sec__kicker {
		display: flex;
		align-items: baseline;
		gap: 0.7rem;
		font-family: var(--f-sans);
		font-size: var(--fs-label);
		font-weight: 650;
		color: var(--amber-deep);
		margin-bottom: 0.7rem;
		padding-top: 0.6rem;
		border-top: 1px solid var(--rule-strong);
	}
	.sec__n {
		font: 800 1.5rem/1 var(--f-display);
		color: var(--ink);
	}
	h2 {
		font-family: var(--f-serif);
		font-size: var(--fs-h2);
		font-weight: 560;
		line-height: 1.1;
		letter-spacing: -0.012em;
		font-variation-settings: 'opsz' 60;
	}
</style>
