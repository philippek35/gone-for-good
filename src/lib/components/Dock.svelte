<!--
  A small player docked at the bottom of the screen once the audio has been started and the
  masthead player has scrolled away: pause, the chapter being heard, a link to the part of the
  page it talks about, and a close button.
-->
<script lang="ts">
	import { fly } from 'svelte/transition';
	import { pod, duration, player, chapterAt, clock, toggle, stop } from '#lib/podcast.svelte.ts';
	import { dur } from '#lib/motion.ts';

	let { sections }: { sections: { id: string; title: string }[] } = $props();

	const show = $derived(player.started && !player.closed && !player.inView);
	const ch = $derived(chapterAt(player.t));
	const anchor = $derived(pod.chapters[ch].anchor);
	const label = $derived.by(() => {
		const i = sections.findIndex((s) => s.id === anchor);
		return i < 0 ? '' : String(i + 1).padStart(2, '0');
	});
</script>

{#if show}
	<div
		class="dock"
		role="region"
		aria-label="Audio companion"
		transition:fly={{ y: 28, duration: dur(320), opacity: 0 }}
	>
		<span class="dock__bar" style="transform: scaleX({duration ? player.t / duration : 0})"></span>
		<button
			type="button"
			class="dock__pp"
			aria-label={player.playing ? 'Pause' : 'Play'}
			onclick={toggle}
		>
			<svg viewBox="0 0 24 24" aria-hidden="true">
				{#if player.playing}
					<rect x="7" y="6" width="3.6" height="12" rx="0.8" />
					<rect x="13.4" y="6" width="3.6" height="12" rx="0.8" />
				{:else}
					<path
						d="M9 6.6v10.8a.7.7 0 0 0 1.07.6l8.4-5.4a.7.7 0 0 0 0-1.2l-8.4-5.4A.7.7 0 0 0 9 6.6z"
					/>
				{/if}
			</svg>
		</button>
		<p class="dock__txt">
			<span class="dock__ch">
				<span class="dock__n num">{String(ch + 1).padStart(2, '0')}</span>{pod.chapters[ch].title}
			</span>
			<span class="dock__tm num">{clock(player.t)} / {clock(duration)}</span>
		</p>
		{#if anchor}
			<a class="dock__go" href="#{anchor}">
				On the page<span class="visually-hidden">: section {label}</span>
				<span class="dock__go-n num" aria-hidden="true">§{label}</span>
			</a>
		{/if}
		<button type="button" class="dock__x" aria-label="Stop and close the player" onclick={stop}>
			<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" /></svg>
		</button>
	</div>
{/if}

<style>
	.dock {
		position: fixed;
		z-index: 30;
		left: 50%;
		bottom: calc(0.75rem + env(safe-area-inset-bottom, 0px));
		translate: -50% 0;
		width: min(34rem, 100% - 1.5rem);
		display: flex;
		align-items: center;
		gap: 0.7rem;
		padding: 0.5rem 0.55rem 0.5rem 0.5rem;
		overflow: hidden;
		border-radius: 14px;
		background: var(--card);
		box-shadow:
			0 1px 2px rgba(22, 34, 43, 0.08),
			0 16px 40px -14px rgba(22, 34, 43, 0.45);
		font-family: var(--f-sans);
	}
	.dock__bar {
		position: absolute;
		left: 0;
		right: 0;
		top: 0;
		height: 2px;
		background: var(--ink);
		transform-origin: 0 50%;
	}
	.dock__pp {
		flex: none;
		display: grid;
		place-items: center;
		width: 2.4rem;
		height: 2.4rem;
		padding: 0;
		border: 1px solid var(--rule-strong);
		border-radius: 50%;
		background: transparent;
		color: var(--ink);
		cursor: pointer;
		touch-action: manipulation;
		transition: transform var(--dur-press) var(--ease-out);
	}
	.dock__pp:active {
		transform: scale(0.93);
	}
	.dock__pp svg {
		width: 1.15rem;
		height: 1.15rem;
		fill: currentColor;
	}
	.dock__txt {
		flex: 1;
		min-width: 0;
		display: grid;
		line-height: 1.3;
	}
	.dock__ch {
		overflow: hidden;
		white-space: nowrap;
		text-overflow: ellipsis;
		font-size: 0.85rem;
		font-weight: 650;
	}
	.dock__n {
		margin-right: 0.35rem;
		color: var(--amber-deep);
	}
	.dock__tm {
		font-size: 0.75rem;
		color: var(--ink-3);
	}
	.dock__go {
		flex: none;
		display: inline-flex;
		align-items: center;
		gap: 0.3rem;
		min-height: 2.2rem;
		padding: 0.25rem 0.65rem;
		border: 1px solid var(--rule-strong);
		border-radius: 999px;
		font-size: 0.78rem;
		font-weight: 650;
		text-decoration: none;
		white-space: nowrap;
		transition:
			transform var(--dur-press) var(--ease-out),
			background-color var(--dur-ui) var(--ease-out);
	}
	.dock__go:active {
		transform: scale(0.96);
	}
	.dock__go-n {
		color: var(--ink-3);
	}
	@media (max-width: 399px) {
		.dock__go-n {
			display: none;
		}
	}
	.dock__x {
		flex: none;
		display: grid;
		place-items: center;
		width: 2.2rem;
		height: 2.2rem;
		padding: 0;
		border: 0;
		border-radius: 50%;
		background: transparent;
		color: var(--ink-2);
		cursor: pointer;
	}
	.dock__x svg {
		width: 0.9rem;
		height: 0.9rem;
		stroke: currentColor;
		stroke-width: 1.8;
		stroke-linecap: round;
	}
	@media (hover: hover) and (pointer: fine) {
		.dock__go:hover,
		.dock__x:hover {
			background: var(--paper-2);
		}
	}
</style>
