<!-- "Share this page", set like a link in the page footer. On a phone it opens the system's share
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
	<span aria-live="polite">{copied ? 'Link copied' : 'Share this page'}</span>
</button>

<style>
	/* looks like the footer links next to it (base.css, a) */
	.share {
		all: unset;
		cursor: pointer;
		color: inherit;
		text-decoration-line: underline;
		text-decoration-thickness: 1px;
		text-decoration-color: var(--rule-strong);
		text-underline-offset: 0.18em;
		transition: text-decoration-color var(--dur-ui) var(--ease-out);
		white-space: nowrap;
		touch-action: manipulation;
	}
	@media (hover: hover) {
		.share:hover {
			text-decoration-color: var(--ink);
		}
	}
	.share:focus-visible {
		outline: 2.5px solid var(--focus);
		outline-offset: 2px;
		border-radius: 2px;
	}
</style>
