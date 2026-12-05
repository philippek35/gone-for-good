<!-- Section opening: number, claim headline, standfirst. -->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import {
		pod,
		player,
		chapterAt,
		chapterEnd,
		clock,
		toggle,
		playChapter
	} from '#lib/podcast.svelte.ts';

	let {
		id,
		n,
		kicker,
		title,
		listen = true,
		children
	}: {
		id: string;
		n: string;
		kicker: string;
		title: string;
		listen?: boolean; // false on the notes page, which has no player
		children: Snippet;
	} = $props();

	// the podcast chapter that talks about this section, if it is recorded
	const chap = $derived(
		listen ? pod.chapters.findIndex((c) => c.anchor === id && c.start !== null) : -1
	);
	const len = $derived(chap < 0 ? 0 : chapterEnd(chap) - (pod.chapters[chap].start ?? 0));
	const here = $derived(chap >= 0 && player.started && chapterAt(player.t) === chap);
	function hear() {
		if (here) toggle();
		else playChapter(chap);
	}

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
			{#if chap >= 0}
				<button
					type="button"
					class="sec__listen"
					class:hide={copied}
					class:on={here && player.playing}
					onclick={hear}
				>
					{#if here && player.playing}
						<span class="eq" aria-hidden="true"><i></i><i></i><i></i></span>Playing<span
							class="visually-hidden"
						>
							, press to pause
						</span>
					{:else}
						<svg viewBox="0 0 24 24" aria-hidden="true">
							<path
								d="M8 5.2v13.6a.8.8 0 0 0 1.2.7l10.6-6.8a.8.8 0 0 0 0-1.4L9.2 4.5A.8.8 0 0 0 8 5.2z"
							/>
						</svg>Listen <span class="num">{clock(len)}</span><span class="visually-hidden">
							, the audio about this section
						</span>
					{/if}
				</button>
			{/if}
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
	/* "Listen" to the podcast chapter about this section */
	.sec__listen {
		margin-left: auto;
		align-self: center;
		display: inline-flex;
		align-items: center;
		gap: 0.35rem;
		min-height: 1.9rem;
		padding: 0.2rem 0.4rem;
		margin-right: -0.4rem;
		border: 0;
		border-radius: 4px;
		background: transparent;
		color: var(--ink-2);
		font-size: 0.78rem;
		font-weight: 600;
		cursor: pointer;
		touch-action: manipulation;
		transition:
			opacity var(--dur-ui) var(--ease-out),
			transform var(--dur-press) var(--ease-out),
			background-color var(--dur-ui) var(--ease-out);
	}
	.sec__listen:active {
		transform: scale(0.96);
	}
	.sec__listen.hide {
		opacity: 0;
	}
	.sec__listen svg {
		width: 0.8rem;
		height: 0.8rem;
		fill: currentColor;
	}
	.sec__listen .num {
		color: var(--ink-3);
		font-weight: 550;
	}
	.sec__listen.on {
		color: var(--ink);
	}
	@media (hover: hover) and (pointer: fine) {
		.sec__listen:hover {
			color: var(--ink);
			background: var(--paper-2);
		}
	}
	/* three small bars that move while this part is playing */
	.eq {
		display: inline-flex;
		align-items: flex-end;
		gap: 2px;
		height: 0.75rem;
	}
	.eq i {
		width: 2.5px;
		height: 100%;
		background: currentColor;
		transform-origin: 50% 100%;
		animation: eq 0.9s var(--ease-in-out) infinite alternate;
	}
	.eq i:nth-child(2) {
		animation-delay: -0.3s;
	}
	.eq i:nth-child(3) {
		animation-delay: -0.6s;
	}
	@keyframes eq {
		from {
			transform: scaleY(0.3);
		}
		to {
			transform: scaleY(1);
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.eq i {
			animation: none;
			transform: scaleY(0.7);
		}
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
