<!-- How the shift-share (Bartik) instrument works, drawn as a chain. Illustration; one published number. -->
<script lang="ts">
	import N from './N.svelte';
</script>

<div class="md">
	<ol class="chain">
		<li class="box box--in">
			<span class="step">A</span>
			<strong>Factory share, 2011</strong>
			<span>Share of a county’s jobs that were in manufacturing, before the layoffs</span>
		</li>
		<li class="op" aria-hidden="true">×</li>
		<li class="box box--in">
			<span class="step">B</span>
			<strong>Layoffs everywhere else, 2012–15</strong>
			<span>National manufacturing layoffs per worker, leaving the county itself out</span>
		</li>
		<li class="op" aria-hidden="true">=</li>
		<li class="box box--pred">
			<span class="step">C</span>
			<strong>Predicted layoffs</strong>
			<span>What the county would have lost if it followed the national trend</span>
		</li>
		<li class="arrow" aria-hidden="true"><i></i><em>first stage</em></li>
		<li class="box">
			<span class="step">D</span>
			<strong>Actual layoffs, 2012–15</strong>
			<span>Only the part that C predicts is used</span>
		</li>
		<li class="arrow" aria-hidden="true"><i></i><em>second stage</em></li>
		<li class="box box--out">
			<span class="step">E</span>
			<strong>Change in the Democratic share, 2012 → 2016</strong>
			<span>County election returns</span>
		</li>
	</ol>
	<p class="ban">
		<span class="ban__x" aria-hidden="true">✕</span>
		<span>
			<strong>The assumption that cannot be tested:</strong> the 2011 factory share (A) may move the vote
			(E) only through later layoffs (D), not through any other road, such as factory towns already drifting
			away from the Democrats.
		</span>
	</p>
	<p class="f">
		How well C predicts D in the main county model: the paper’s weak-identification test, a
		Kleibergen–Paap F statistic, is about <N k="t2c4_kpf" /> (Table 2, column 4). With one instrumented
		variable, as here, a common rule of thumb asks for more than 10.
	</p>
</div>

<style>
	.md {
		font-family: var(--f-sans);
	}
	.chain {
		list-style: none;
		padding: 0;
		margin: 0;
		display: grid;
		grid-template-columns: 1fr auto 1fr auto 1fr auto 1fr auto 1fr;
		align-items: stretch;
		gap: 0.5rem;
	}
	.box {
		display: flex;
		flex-direction: column;
		gap: 0.35rem;
		padding: 0.85rem 0.85rem 0.95rem;
		background: var(--paper);
		border: 1.5px solid var(--ink);
		border-radius: 6px;
		font-size: 0.84rem;
		line-height: 1.4;
		color: var(--ink-2);
		min-width: 0;
	}
	.box strong {
		font-size: 0.95rem;
		line-height: 1.25;
		color: var(--ink);
	}
	.box--in {
		background: var(--paper-2);
	}
	.box--pred {
		background: var(--amber-soft);
		border-color: var(--amber-deep);
	}
	.box--out {
		border-width: 2.5px;
	}
	.step {
		font: 800 1.35rem/1 var(--f-display);
		color: var(--amber-deep);
	}
	.op {
		align-self: center;
		font: 700 1.6rem/1 var(--f-display);
		color: var(--ink-2);
	}
	.arrow {
		align-self: center;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.25rem;
		width: 3.4rem;
	}
	.arrow i {
		display: block;
		width: 100%;
		height: 2px;
		background: var(--ink);
		position: relative;
	}
	.arrow i::after {
		content: '';
		position: absolute;
		right: -1px;
		top: -4px;
		border: 5px solid transparent;
		border-left: 8px solid var(--ink);
		border-right: 0;
	}
	.arrow em {
		font-style: normal;
		font-size: 0.68rem;
		font-weight: 650;
		color: var(--ink-3);
		text-align: center;
		line-height: 1.1;
	}
	@media (max-width: 980px) {
		.chain {
			grid-template-columns: 1fr;
			max-width: 26rem;
		}
		.op {
			justify-self: center;
		}
		.arrow {
			justify-self: center;
			width: auto;
			flex-direction: row;
			height: 2.6rem;
		}
		.arrow i {
			width: 2px;
			height: 100%;
		}
		.arrow i::after {
			right: -4px;
			top: auto;
			bottom: -1px;
			border: 5px solid transparent;
			border-top: 8px solid var(--ink);
			border-bottom: 0;
		}
	}
	.ban {
		display: flex;
		gap: 0.7rem;
		align-items: flex-start;
		margin-top: 1.2rem;
		padding: 0.8rem 0.9rem;
		border: 1.5px dashed var(--c-rep);
		border-radius: 6px;
		font-size: 0.9rem;
		line-height: 1.5;
		max-width: 48rem;
	}
	.ban__x {
		flex: none;
		font-weight: 800;
		color: var(--c-rep-ink);
	}
	.f {
		margin-top: 0.9rem;
		font-size: 0.86rem;
		color: var(--ink-2);
		max-width: 48rem;
	}
</style>
