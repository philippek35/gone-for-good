<!-- An inline number from the registry (src/lib/data/site.json). Hover shows where it comes from
     (the paper, our PS3 replication or added for this website) and its exact source.
     With `link`, pointing at it (or tapping it) lights up the same number in the figure below. -->
<script lang="ts">
	import { numbers } from '#lib/data.ts';
	import { kindOf } from '#lib/provenance.ts';
	import { prefersReducedMotion } from 'svelte/motion';
	import { hl, point, unpoint, pin, installUnpin } from '#lib/link.svelte.ts';
	import { hover, unsettle } from '#lib/sound.svelte.ts';

	let { k, link = false }: { k: string; link?: boolean } = $props();
	const e = $derived(numbers[k]);
	// the tooltip says first whether the number is the paper's, our PS3 replication's or added
	// for this website, then where exactly it comes from
	const why = $derived(e ? `${kindOf(e.source).text}. ${e.locator}` : '');
	$effect.pre(() => {
		if (!e) throw new Error(`Unknown number key: ${k}`);
	});
	$effect(() => {
		if (link) installUnpin();
	});

	// A click or tap holds the number. If the figure it belongs to is still below the screen,
	// bring the figure up, so the reader sees what lit up.
	function hold(ev: MouseEvent & { currentTarget: HTMLElement }) {
		const section = ev.currentTarget.closest('section');
		pin(k, section?.id ?? null);
		if (!hl.pinned) return;
		const fig = section?.querySelector('figure');
		if (!fig) return;
		const top = fig.getBoundingClientRect().top;
		if (top > window.innerHeight * 0.8) {
			window.scrollBy({
				top: top - window.innerHeight * 0.28,
				behavior: prefersReducedMotion.current ? 'auto' : 'smooth'
			});
		}
	}
</script>

{#if link}
	<!-- A visual aid only: the figure's own marks stay reachable by keyboard. -->
	<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
	<span
		class="n n--link"
		class:on={hl.key === k}
		class:pinned={hl.pinned && hl.key === k}
		title={why}
		data-k={k}
		onpointerenter={(ev) => {
			if (ev.pointerType === 'touch') return;
			point(k);
			hover('tick', 1.25);
		}}
		onpointerleave={(ev) => {
			unsettle();
			if (ev.pointerType !== 'touch') unpoint(k);
		}}
		onclick={hold}
	>
		{e.display}
	</span>
{:else}
	<span class="n" title={why} data-k={k}>{e.display}</span>
{/if}

<style>
	.n {
		font-variant-numeric: lining-nums tabular-nums;
		white-space: nowrap;
	}
	/* underlined in amber; pointing at it sweeps a highlighter up behind it */
	.n--link {
		cursor: pointer;
		padding: 0 0.1em;
		margin: 0 -0.1em;
		border-radius: 2px;
		text-decoration: underline 2px var(--amber);
		text-underline-offset: 0.22em;
		background: linear-gradient(var(--amber-soft), var(--amber-soft)) 0 100% / 100% 0 no-repeat;
		-webkit-tap-highlight-color: transparent;
		transition: background-size var(--dur-ui) var(--ease-out);
	}
	.n--link.on {
		background-size: 100% 100%;
	}
	/* held: the underline turns ink so it reads as "selected", not just "hovered" */
	.n--link.pinned {
		text-decoration-color: var(--ink);
	}
	.n--link:active {
		background-size: 100% 100%;
	}
	@media (hover: hover) and (pointer: fine) {
		.n--link:hover {
			background-size: 100% 100%;
		}
	}
</style>
