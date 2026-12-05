<!-- The authors' names, each linked to its LinkedIn page (in a new tab), or the team name (src/lib/config.ts). -->
<script lang="ts">
	import { AUTHORS, PROFILES, TEAM_NAME, USE_TEAM_NAME } from '#lib/config.ts';

	const sep = (i: number) => (i === 0 ? '' : i === AUTHORS.length - 1 ? ' and ' : ', ');
</script>

<!-- kept on one line: a line break inside the link would underline a space -->
<!-- prettier-ignore -->
{#if USE_TEAM_NAME}{TEAM_NAME}{:else}{#each AUTHORS as name, i (name)}{sep(i)}{#if PROFILES[name]}<a href={PROFILES[name]} rel="author noopener noreferrer" target="_blank">{name}<span class="visually-hidden"> (opens in a new tab)</span></a>{:else}{name}{/if}{/each}{/if}
