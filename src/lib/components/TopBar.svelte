<!-- Thin top bar: site name, the section being read, and the contents menu. -->
<script lang="ts">
	import { onMount } from 'svelte';
	import { DRAFT } from '#lib/config.ts';

	let { sections }: { sections: { id: string; title: string }[] } = $props();
	let current = $state('');
	let scrolled = $state(false);
	let open = $state(false);

	onMount(() => {
		const io = new IntersectionObserver(
			(entries) => {
				for (const e of entries) {
					if (e.isIntersecting) current = (e.target as HTMLElement).dataset.title ?? '';
				}
			},
			{ rootMargin: '-20% 0px -75% 0px' }
		);
		document.querySelectorAll<HTMLElement>('section[data-title]').forEach((s) => io.observe(s));
		const onScroll = () => (scrolled = window.scrollY > 40);
		onScroll();
		window.addEventListener('scroll', onScroll, { passive: true });
		const onKey = (e: KeyboardEvent) => {
			if (e.key === 'Escape') open = false;
		};
		window.addEventListener('keydown', onKey);
		const onDoc = (e: PointerEvent) => {
			if (open && !(e.target as Element).closest('.bar__nav')) open = false;
		};
		document.addEventListener('pointerdown', onDoc);
		return () => {
			io.disconnect();
			window.removeEventListener('scroll', onScroll);
			window.removeEventListener('keydown', onKey);
			document.removeEventListener('pointerdown', onDoc);
		};
	});
</script>

<header class="bar" class:scrolled>
	<a class="bar__home" href="#top">Gone for Good, re-checked</a>
	<span class="bar__now" aria-hidden="true">
		{#key current}<span class="bar__now-in">{current}</span>{/key}
	</span>
	{#if DRAFT}<span class="bar__draft">Draft</span>{/if}
	<nav class="bar__nav" aria-label="Contents">
		<button
			type="button"
			class="bar__btn"
			aria-expanded={open}
			aria-controls="toc"
			onclick={() => (open = !open)}
		>
			Contents
		</button>
		<ol id="toc" class="toc" class:open>
			{#each sections as s, i (s.id)}
				<li>
					<a href="#{s.id}" onclick={() => (open = false)}>
						<span>{String(i + 1).padStart(2, '0')}</span>{s.title}
					</a>
				</li>
			{/each}
		</ol>
	</nav>
</header>

<style>
	.bar {
		position: sticky;
		top: 0;
		z-index: 20;
		display: flex;
		align-items: center;
		gap: 1rem;
		height: 3.1rem;
		padding-inline: var(--gutter);
		font-family: var(--f-sans);
		font-size: 0.85rem;
		background: color-mix(in srgb, var(--paper) 92%, transparent);
		backdrop-filter: blur(8px);
		-webkit-backdrop-filter: blur(8px);
		border-bottom: 1px solid transparent;
		transition: border-color var(--dur-ui) var(--ease-out);
	}
	.bar.scrolled {
		border-bottom-color: var(--rule);
	}
	.bar__home {
		font: 800 1.12rem/1 var(--f-display);
		letter-spacing: 0.01em;
		text-decoration: none;
		white-space: nowrap;
	}
	.bar__now {
		flex: 1;
		min-width: 0;
		overflow: hidden;
		color: var(--ink-3);
		white-space: nowrap;
		text-overflow: ellipsis;
	}
	.bar__now-in {
		display: inline-block;
		animation: now-in var(--dur-state) var(--ease-out);
	}
	@keyframes now-in {
		from {
			opacity: 0;
			transform: translateY(6px);
		}
	}
	@media (max-width: 640px) {
		.bar__now {
			visibility: hidden;
		}
	}
	@media (max-width: 420px) {
		.bar {
			gap: 0.6rem;
		}
		.bar__home {
			min-width: 0;
			overflow: hidden;
			text-overflow: ellipsis;
			font-size: 1rem;
		}
		.bar__now,
		.bar__draft {
			display: none;
		}
		.bar__nav {
			margin-left: auto;
		}
	}
	.bar__draft {
		font-size: 0.72rem;
		font-weight: 700;
		padding: 0.2rem 0.5rem;
		border-radius: 999px;
		background: var(--amber-soft);
		color: var(--amber-deep);
	}
	.bar__nav {
		position: relative;
	}
	.bar__btn {
		border: 1.5px solid var(--ink);
		border-radius: 999px;
		background: transparent;
		padding: 0.35rem 0.8rem;
		font-size: 0.82rem;
		font-weight: 650;
		cursor: pointer;
		transition: transform var(--dur-press) var(--ease-out);
	}
	.bar__btn:active {
		transform: scale(0.97);
	}
	.toc {
		position: absolute;
		right: 0;
		top: calc(100% + 0.5rem);
		width: min(22rem, calc(100vw - 2 * var(--gutter)));
		margin: 0;
		padding: 0.5rem;
		list-style: none;
		background: var(--paper);
		border: 1px solid var(--rule-strong);
		border-radius: 8px;
		box-shadow: 0 18px 40px -24px rgba(22, 34, 43, 0.5);
		transform-origin: top right;
		opacity: 0;
		transform: scale(0.97) translateY(-4px);
		visibility: hidden;
		transition:
			opacity var(--dur-ui) var(--ease-out),
			transform var(--dur-ui) var(--ease-out),
			visibility 0s linear var(--dur-ui);
	}
	.toc.open {
		opacity: 1;
		transform: none;
		visibility: visible;
		transition:
			opacity var(--dur-ui) var(--ease-out),
			transform var(--dur-ui) var(--ease-out);
	}
	.toc a {
		display: flex;
		gap: 0.7rem;
		padding: 0.45rem 0.55rem;
		border-radius: 5px;
		text-decoration: none;
		line-height: 1.3;
	}
	.toc a span {
		font: 800 0.95rem/1.3 var(--f-display);
		color: var(--amber-deep);
		min-width: 1.4rem;
	}
	@media (hover: hover) and (pointer: fine) {
		.toc a:hover {
			background: var(--paper-2);
		}
	}
</style>
