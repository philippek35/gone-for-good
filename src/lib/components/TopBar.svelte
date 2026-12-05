<!-- Thin top bar: site name, the section being read, reading progress and the contents menu. -->
<script lang="ts">
	import { onMount } from 'svelte';
	import { DRAFT } from '#lib/config.ts';
	import { sound, loadSound, setSound } from '#lib/sound.svelte.ts';

	let {
		sections,
		other
	}: {
		sections: { id: string; title: string; n?: string }[];
		/** the site's other page: a link in the bar (wide screens) and at the end of the contents */
		other?: { href: string; label: string };
	} = $props();
	let current = $state('');
	let scrolled = $state(false);
	let open = $state(false);
	let barEl: HTMLElement | undefined = $state();
	let progEl: HTMLSpanElement | undefined = $state();

	onMount(() => {
		loadSound();
		const io = new IntersectionObserver(
			(entries) => {
				for (const e of entries) {
					if (e.isIntersecting) current = (e.target as HTMLElement).dataset.title ?? '';
				}
			},
			{ rootMargin: '-20% 0px -75% 0px' }
		);
		document.querySelectorAll<HTMLElement>('section[data-title]').forEach((s) => io.observe(s));
		let frame = 0;
		const update = () => {
			frame = 0;
			const y = window.scrollY;
			const max = document.documentElement.scrollHeight - window.innerHeight;
			scrolled = y > 40;
			// Written straight to the element: no re-render on every scroll event.
			if (progEl) progEl.style.transform = `scaleX(${max > 0 ? Math.min(1, y / max) : 0})`;
		};
		const onScroll = () => {
			if (!frame) frame = requestAnimationFrame(update);
		};
		update();
		window.addEventListener('scroll', onScroll, { passive: true });
		window.addEventListener('resize', onScroll, { passive: true });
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
			cancelAnimationFrame(frame);
			window.removeEventListener('scroll', onScroll);
			window.removeEventListener('resize', onScroll);
			window.removeEventListener('keydown', onKey);
			document.removeEventListener('pointerdown', onDoc);
		};
	});
</script>

<header class="bar" class:scrolled bind:this={barEl}>
	<a class="bar__home" href="#top">Gone for Good</a>
	<span class="bar__now" aria-hidden="true">
		{#key current}<span class="bar__now-in">{current}</span>{/key}
	</span>
	{#if DRAFT}<span class="bar__draft">Draft</span>{/if}
	{#if other}<a class="bar__other" href={other.href}>{other.label}</a>{/if}
	<button
		type="button"
		class="bar__btn bar__snd"
		aria-pressed={sound.on}
		onclick={() => setSound(!sound.on)}
	>
		<svg viewBox="0 0 20 20" aria-hidden="true">
			<path class="spk" d="M3 7.5h3l4.2-3.4v11.8L6 12.5H3z" />
			{#if sound.on}
				<path class="wav" d="M13 7.3a3.8 3.8 0 0 1 0 5.4M15.4 5.2a6.8 6.8 0 0 1 0 9.6" />
			{:else}
				<path class="wav" d="M13.2 7.8l4.4 4.4M17.6 7.8l-4.4 4.4" />
			{/if}
		</svg>
		<span class="bar__snd-lab">Sound</span><span class="visually-hidden">effects</span>
	</button>
	<nav class="bar__nav" aria-label="Contents">
		<button
			type="button"
			class="bar__btn"
			aria-expanded={open}
			aria-controls="toc"
			onclick={() => (open = !open)}
		>
			<span class="bar__burger" aria-hidden="true"><i></i><i></i></span>Contents
		</button>
		<ol id="toc" class="toc" class:open>
			{#each sections as s, i (s.id)}
				<li>
					<a href="#{s.id}" class:is-now={s.title === current} onclick={() => (open = false)}>
						<span>{s.n ?? String(i + 1).padStart(2, '0')}</span>{s.title}
					</a>
				</li>
			{/each}
			{#if other}
				<li class="toc__other">
					<a href={other.href}><span aria-hidden="true">→</span>{other.label}</a>
				</li>
			{/if}
		</ol>
	</nav>
	<span class="bar__prog" bind:this={progEl} aria-hidden="true"></span>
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
		color: var(--ink);
		background: color-mix(in srgb, var(--paper) 92%, transparent);
		backdrop-filter: blur(8px);
		-webkit-backdrop-filter: blur(8px);
		border-bottom: 1px solid transparent;
		transition:
			border-color var(--dur-ui) var(--ease-out),
			background-color var(--dur-state) var(--ease-out),
			color var(--dur-state) var(--ease-out);
	}
	.bar.scrolled {
		border-bottom-color: var(--rule);
	}
	.bar__home {
		font: 800 1.12rem/1 var(--f-display);
		letter-spacing: 0.02em;
		text-transform: uppercase;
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
		.bar__snd {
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
	/* the other page: plain text link, wide screens only (phones reach it from Contents) */
	.bar__other {
		font-weight: 650;
		white-space: nowrap;
		text-decoration-thickness: 1px;
		text-underline-offset: 0.2em;
	}
	@media (max-width: 760px) {
		.bar__other {
			display: none;
		}
	}
	.toc__other {
		margin-top: 0.35rem;
		padding-top: 0.35rem;
		border-top: 1px solid var(--rule);
	}
	.bar__snd {
		padding: 0.3rem 0.8rem 0.3rem 0.6rem;
		gap: 0.35rem;
	}
	.bar__snd svg {
		width: 1.15rem;
		height: 1.15rem;
		fill: none;
		stroke: currentColor;
		stroke-width: 1.6;
		stroke-linecap: round;
		stroke-linejoin: round;
	}
	.bar__snd .spk {
		fill: currentColor;
	}
	.bar__snd[aria-pressed='false'] {
		border-color: var(--rule-strong);
		color: var(--ink-2);
	}
	@media (max-width: 520px) {
		.bar__snd-lab {
			display: none;
		}
		.bar__snd {
			padding: 0.3rem 0.5rem;
		}
	}
	.bar__btn {
		display: inline-flex;
		align-items: center;
		gap: 0.5rem;
		min-height: 2.1rem;
		border: 1.5px solid currentColor;
		border-radius: 999px;
		background: transparent;
		padding: 0.3rem 0.85rem 0.3rem 0.7rem;
		font-size: 0.82rem;
		font-weight: 650;
		cursor: pointer;
		touch-action: manipulation;
		transition:
			transform var(--dur-press) var(--ease-out),
			background-color var(--dur-ui) var(--ease-out),
			color var(--dur-ui) var(--ease-out);
	}
	.bar__btn:active {
		transform: scale(0.96);
	}
	@media (hover: hover) and (pointer: fine) {
		.bar__btn:hover {
			background: var(--ink);
			color: var(--paper);
			border-color: var(--ink);
		}
	}
	/* two lines that close into an x */
	.bar__burger {
		position: relative;
		width: 0.85rem;
		height: 0.6rem;
	}
	.bar__burger i {
		position: absolute;
		left: 0;
		width: 100%;
		height: 1.5px;
		background: currentColor;
		transition: transform var(--dur-ui) var(--ease-out);
	}
	.bar__burger i:first-child {
		top: 0.08rem;
	}
	.bar__burger i:last-child {
		bottom: 0.08rem;
	}
	[aria-expanded='true'] .bar__burger i:first-child {
		transform: translateY(0.18rem) rotate(45deg);
	}
	[aria-expanded='true'] .bar__burger i:last-child {
		transform: translateY(-0.18rem) rotate(-45deg);
	}
	.bar__prog {
		position: absolute;
		left: 0;
		right: 0;
		bottom: -1px;
		height: 2px;
		background: var(--amber);
		transform: scaleX(0);
		transform-origin: left;
		pointer-events: none;
	}
	.toc {
		position: absolute;
		right: 0;
		top: calc(100% + 0.5rem);
		width: min(22rem, calc(100vw - 2 * var(--gutter)));
		margin: 0;
		padding: 0.5rem;
		list-style: none;
		color: var(--ink);
		background: var(--paper);
		border: 1px solid var(--rule-strong);
		border-radius: 10px;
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
		border-radius: 6px;
		text-decoration: none;
		line-height: 1.3;
	}
	.toc a span {
		font: 800 0.95rem/1.3 var(--f-display);
		color: var(--amber-deep);
		min-width: 1.4rem;
	}
	.toc a.is-now {
		background: var(--paper-2);
		font-weight: 650;
	}
	@media (hover: hover) and (pointer: fine) {
		.toc a:hover {
			background: var(--paper-2);
		}
	}
</style>
