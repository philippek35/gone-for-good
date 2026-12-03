<!-- An exam question card: number, difficulty, title, how many parts are done, then the stem and
     its parts. -->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import { quiz } from '#lib/quiz.svelte.ts';

	let {
		n,
		level,
		title,
		parts,
		stem,
		children
	}: {
		n: 1 | 2 | 3;
		level: string;
		title: string;
		parts: string[];
		stem: Snippet;
		children: Snippet;
	} = $props();
	const done = $derived(parts.filter((p) => quiz.done[p]).length);
	const complete = $derived(done === parts.length);
</script>

<article class="q" class:complete aria-labelledby="q{n}-title" style="--fill:{done / parts.length}">
	<header class="q__head">
		<span class="q__n" aria-hidden="true">{String(n).padStart(2, '0')}</span>
		<div class="q__titles">
			<p class="q__level">
				<span class="meter" aria-hidden="true">
					{#each [1, 2, 3] as k (k)}<i class:on={k <= n}></i>{/each}
				</span>
				Question {n} · {level}
			</p>
			<h3 id="q{n}-title">{title}</h3>
		</div>
		<p class="q__count num">
			<span class="q__ring" style="--p:{done / parts.length}" aria-hidden="true"></span>
			<span>{done}/{parts.length}<span class="visually-hidden"> parts done</span></span>
		</p>
	</header>
	<div class="q__stem">{@render stem()}</div>
	<ol class="q__parts">
		{@render children()}
	</ol>
</article>

<style>
	.q {
		position: relative;
		padding: clamp(1.1rem, 3vw, 1.9rem) clamp(1rem, 3vw, 2rem) clamp(0.4rem, 1.4vw, 0.9rem);
		background: var(--card);
		border: 1px solid var(--rule);
		border-radius: 14px;
		box-shadow: var(--shadow-card);
		transition: border-color var(--dur-state) var(--ease-out);
	}
	.q::before {
		content: '';
		position: absolute;
		left: -1px;
		right: -1px;
		top: -1px;
		height: 4px;
		border-radius: 14px 14px 0 0;
		background: var(--amber);
		transform-origin: left;
		transform: scaleX(var(--fill, 0));
		transition: transform var(--dur-explain) var(--ease-out);
	}
	.q.complete {
		border-color: var(--ok);
	}
	.q.complete::before {
		background: var(--ok);
	}
	.q__head {
		display: grid;
		grid-template-columns: auto minmax(0, 1fr) auto;
		align-items: start;
		gap: 0.2rem 1rem;
	}
	.q__n {
		font: 800 clamp(2.6rem, 2rem + 2vw, 3.6rem) / 0.85 var(--f-display);
		color: var(--amber-deep);
	}
	.q__level {
		display: flex;
		align-items: center;
		gap: 0.55rem;
		font-family: var(--f-sans);
		font-size: var(--fs-label);
		font-weight: 700;
		color: var(--ink-2);
	}
	.meter {
		display: inline-flex;
		align-items: flex-end;
		gap: 2px;
	}
	.meter i {
		width: 4px;
		border-radius: 1px;
		background: var(--rule);
	}
	.meter i:nth-child(1) {
		height: 6px;
	}
	.meter i:nth-child(2) {
		height: 9px;
	}
	.meter i:nth-child(3) {
		height: 12px;
	}
	.meter i.on {
		background: var(--ink);
	}
	h3 {
		margin-top: 0.25rem;
		font-family: var(--f-serif);
		font-size: clamp(1.25rem, 1.1rem + 0.6vw, 1.55rem);
		font-weight: 560;
		line-height: 1.2;
	}
	.q__count {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		font-family: var(--f-sans);
		font-size: 0.82rem;
		font-weight: 700;
		color: var(--ink-2);
	}
	/* a small ring that fills as parts are done */
	.q__ring {
		width: 1.25rem;
		height: 1.25rem;
		border-radius: 50%;
		background:
			radial-gradient(closest-side, var(--card) 62%, transparent 64%),
			conic-gradient(var(--ok) calc(var(--p) * 360deg), var(--rule) 0);
	}
	.q__stem {
		margin-top: 1rem;
		padding-bottom: 1.1rem;
		font-size: 1rem;
		line-height: 1.6;
	}
	.q__parts {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	@media (max-width: 520px) {
		.q__head {
			grid-template-columns: auto minmax(0, 1fr);
		}
		.q__count {
			grid-column: 2;
			grid-row: 1;
			justify-self: end;
		}
		.q__titles {
			grid-column: 1 / -1;
		}
	}
</style>
