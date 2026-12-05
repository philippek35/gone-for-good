<!-- One "Share" button for the page. On a phone it opens the system's share sheet; elsewhere it
     copies the published address and says so. The address is always the published one, so the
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
		<path d="M8 10.5V2M4.8 5 8 1.8 11.2 5" />
		<path d="M5 7.5H3.5v6.5h9V7.5H11" />
	</svg>
	<span aria-live="polite">{copied ? 'Link copied' : 'Share'}</span>
</button>

<style>
	.share {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		min-height: 2.25rem;
		padding: 0.35rem 0.85rem 0.35rem 0.7rem;
		border: 1px solid var(--rule-strong);
		border-radius: 999px;
		background: var(--card);
		color: var(--ink);
		font: 650 0.84rem/1 var(--f-sans);
		cursor: pointer;
		transition:
			border-color var(--dur-ui) var(--ease-out),
			transform var(--dur-ui) var(--ease-out);
	}
	.share:hover {
		border-color: var(--ink);
	}
	.share:active {
		transform: scale(0.97);
	}
	.share:focus-visible {
		outline: 2px solid var(--focus);
		outline-offset: 2px;
	}
	svg {
		width: 0.95rem;
		height: 0.95rem;
		fill: none;
		stroke: currentColor;
		stroke-width: 1.6;
		stroke-linecap: round;
		stroke-linejoin: round;
	}
</style>
