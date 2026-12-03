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

	// The section number is a link to the section; clicking it also copies that address.
	let copied = $state(false);
	let timer = 0;
	async function copy() {
		try {
			await navigator.clipboard.writeText(`${location.origin}${location.pathname}#${id}`);
			copied = true;
			clearTimeout(timer);
			timer = window.setTimeout(() => (copied = false), 1800);
		} catch {
			// no clipboard (old browser or insecure page): the link still jumps to the section
		}
	}
</script>

<section {id} class="sec" aria-labelledby="{id}-h" data-title={kicker}>
	<header class="sec__head col">
		<p class="sec__kicker">
			<a class="sec__n" href="#{id}" onclick={copy} title="Copy a link to this section">
				{n}<span class="visually-hidden">: link to this section</span>
			</a>{kicker}
			<span class="sec__copied" class:on={copied} role="status">
				{copied ? 'Link copied' : ''}
			</span>
		</p>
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
	.sec__kicker {
		position: relative;
	}
	.sec__n {
		position: relative;
		font: 800 1.5rem/1 var(--f-display);
		color: var(--ink);
		text-decoration: none;
		border-radius: 3px;
		-webkit-tap-highlight-color: transparent;
		transition: color var(--dur-ui) var(--ease-out);
	}
	/* a hash slides in beside the number when the pointer finds it */
	.sec__n::after {
		content: '#';
		position: absolute;
		left: calc(100% + 0.15rem);
		top: 0;
		color: var(--amber-deep);
		opacity: 0;
		transform: translateX(-4px);
		transition:
			opacity var(--dur-ui) var(--ease-out),
			transform var(--dur-ui) var(--ease-out);
	}
	@media (hover: hover) and (pointer: fine) {
		.sec__n:hover {
			color: var(--amber-deep);
		}
		.sec__n:hover::after {
			opacity: 1;
			transform: none;
		}
	}
	.sec__copied {
		position: absolute;
		right: 0;
		bottom: 0.05rem;
		font-size: 0.75rem;
		font-weight: 650;
		color: var(--ink-2);
		opacity: 0;
		transform: translateY(4px);
		transition:
			opacity var(--dur-ui) var(--ease-out),
			transform var(--dur-ui) var(--ease-out);
	}
	.sec__copied.on {
		opacity: 1;
		transform: none;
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
