<!-- The card a chat or social app shows when someone shares a link to the page (Open Graph tags).
     The image, static/share.png (1200 x 630), is the masthead set as a card. -->
<script lang="ts">
	import { LINKS } from '#lib/config.ts';

	let {
		title,
		description,
		path = ''
	}: { title: string; description: string; path?: string } = $props();
</script>

<svelte:head>
	<meta property="og:type" content="article" />
	<meta property="og:site_name" content="Gone for Good" />
	<meta property="og:title" content={title} />
	<meta property="og:description" content={description} />
	<meta property="og:url" content={LINKS.site + path} />
	<meta property="og:image" content={LINKS.site + 'share.png'} />
	<meta property="og:image:width" content="1200" />
	<meta property="og:image:height" content="630" />
	<meta
		property="og:image:alt"
		content="Gone for Good: factory layoffs and the white vote, re-examined. The county results hold up; the evidence about individual voters is fragile."
	/>
	<meta name="twitter:card" content="summary_large_image" />
</svelte:head>
