<!-- A small "Share" button for the page footer. On a phone it opens the system's share
     sheet; elsewhere it copies the published address and says so. The address is always the published one, so the
     link preview (ShareTags.svelte) matches. -->
<script lang="ts">
	import { LINKS } from '#lib/config.ts';

	let { title, path = '' }: { title: string; path?: string } = $props();

	let copied = $state(false);
	let timer: ReturnType<typeof setTimeout> | undefined;

	async function share() {
		const url = LINKS.site + path;
		if (navigator.share && matchMedia('(pointer: coarse)').matches) {
			try {
				await navigator.share({ title, url });
			} catch {
				// the sheet was closed: nothing to do
			}
			return;
		}
		try {
			await navigator.clipboard.writeText(url);
		} catch {
			window.prompt('Copy this link:', url);
			return;
		}
		copied = true;
		clearTimeout(timer);
		timer = setTimeout(() => (copied = false), 2200);
	}
</script>

<button type="button" class="share" onclick={share}>
	<svg viewBox="0 0 16 16" aria-hidden="true">
		<path d="M8 10V2.2M5 5.2l3-3 3 3" />
		<path d="M5.2 7.2H4v6.6h8V7.2h-1.2" />
	</svg>
	<span aria-live="polite">{copied ? 'Link copied' : 'Share'}</span>
</button>

<style>
	/* the same outline button as Transcript (Listen.svelte) */
	.share {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		flex: none;
		min-height: 2.25rem;
		padding: 0.3rem 0.9rem 0.3rem 0.75rem;
		border: 1px solid var(--rule-strong);
		border-radius: 999px;
		background: transparent;
		color: var(--ink-2);
		font: inherit;
		font-size: 0.85rem;
		white-space: nowrap;
		cursor: pointer;
		touch-action: manipulation;
		transition:
			transform var(--dur-press) var(--ease-out),
			border-color var(--dur-ui) var(--ease-out),
			color var(--dur-ui) var(--ease-out);
	}
	.share:active {
		transform: scale(0.96);
	}
	@media (hover: hover) {
		.share:hover {
			border-color: var(--ink);
			color: var(--ink);
		}
	}
	svg {
		width: 0.95rem;
		height: 0.95rem;
		fill: none;
		stroke: currentColor;
		stroke-width: 1.5;
		stroke-linecap: round;
		stroke-linejoin: round;
	}
</style>
