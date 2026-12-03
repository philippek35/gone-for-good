<!-- Where a figure's numbers come from. Four kinds, kept from the earlier builds. -->
<script lang="ts" module>
	export type Kind = 'data' | 'published' | 'ours' | 'illustration';
	export const LABELS: Record<Kind, string> = {
		data: 'Descriptive data',
		published: 'Published estimates',
		ours: 'Recalculated by us',
		illustration: 'Illustration'
	};
</script>

<script lang="ts">
	let { kind }: { kind: Kind } = $props();
</script>

<span class="tag tag--{kind}"><i aria-hidden="true"></i>{LABELS[kind]}</span>

<style>
	.tag {
		display: inline-flex;
		align-items: center;
		gap: 0.4em;
		font-family: var(--f-sans);
		font-size: 0.75rem;
		font-weight: 650;
		letter-spacing: 0.01em;
		line-height: 1;
		padding: 0.32rem 0.55rem 0.3rem;
		border: 1px solid var(--rule-strong);
		border-radius: 999px;
		color: var(--ink-2);
		white-space: nowrap;
	}
	i {
		display: inline-block;
		width: 0.6rem;
		height: 0.6rem;
		flex: none;
	}
	.tag--data i {
		border: 1.5px solid currentColor;
	}
	.tag--published i {
		background: currentColor;
	}
	.tag--ours {
		color: var(--ink);
		border-color: var(--ink);
	}
	.tag--ours i {
		width: 0.7rem;
		height: 0.4rem;
		border-left: 2px solid currentColor;
		border-bottom: 2px solid currentColor;
		transform: translateY(-0.12rem) rotate(-45deg);
	}
	.tag--illustration i {
		border: 1.5px dashed currentColor;
		border-radius: 50%;
	}
</style>
