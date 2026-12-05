<!--
  Replication notes: the technical detail behind the main page (short version, branch
  short-version). The blocks here were moved, not rewritten, from the long single page: the
  assumptions table, the robustness and ballot sections, the survey standard errors column by
  column, the extension in full, the four limits and all sources.
-->
<script lang="ts">
	import { resolve } from '$app/paths';
	import TopBar from '#lib/components/TopBar.svelte';
	import ShareTags from '#lib/components/ShareTags.svelte';
	import ShareButton from '#lib/components/ShareButton.svelte';
	import Byline from '#lib/components/Byline.svelte';
	import Section from '#lib/components/Section.svelte';
	import Figure from '#lib/components/Figure.svelte';
	import SourceTag from '#lib/components/SourceTag.svelte';
	import N from '#lib/components/N.svelte';
	import Note from '#lib/components/Note.svelte';
	import CoefChart from '#lib/components/CoefChart.svelte';
	import BallotStory from '#lib/components/BallotStory.svelte';
	import ExtensionChart from '#lib/components/ExtensionChart.svelte';
	import { COURSE, LINKS, PUBLISHED } from '#lib/config.ts';
	import { n } from '#lib/data.ts';

	const SECTIONS = [
		{ id: 'assumptions', title: 'What the method needs', n: 'A' },
		{ id: 'robustness', title: 'How stable the county result is', n: 'B' },
		{ id: 'who', title: 'Who changed their vote?', n: 'C' },
		{ id: 'standard-errors', title: 'Survey standard errors, column by column', n: 'D' },
		{ id: 'related', title: 'Related survey results', n: 'E' },
		{ id: 'extension-detail', title: 'Our extension in detail', n: 'F' },
		{ id: 'limits', title: 'Four limits, and how to check them', n: 'G' },
		{ id: 'sources', title: 'Sources, data and credits', n: 'H' }
	];
</script>

<svelte:head>
	<title>Replication notes · Gone for Good</title>
	<meta
		name="description"
		content="The technical detail behind the Gone for Good replication: assumptions, robustness, survey standard errors, the extension in full, limits and sources."
	/>
	<meta name="robots" content="noindex" />
</svelte:head>

<ShareTags
	title="Replication notes · Gone for Good"
	description="The technical detail behind the Gone for Good replication: assumptions, robustness, survey standard errors, the extension in full, limits and sources."
	path="notes/"
/>

<a class="skip" href="#main">Skip to the notes</a>

<TopBar sections={SECTIONS} other={{ href: resolve('/'), label: 'Main page' }} />

<main id="main">
	<header class="mast" id="top">
		<div class="col-wide">
			<p class="mast__rail">
				<span class="mast__kicker">Replication notes</span>
				<span class="mast__topic">Gone for Good · second page</span>
				<span class="mast__date">{PUBLISHED}</span>
			</p>
			<h1>Replication notes</h1>
			<p class="mast__dek">
				The detail behind the main page: what the method assumes, how stable the county result is,
				the survey standard errors column by column, our extension in full, the limits and all
				sources. <a href={resolve('/')}>Back to the main page</a>.
			</p>
		</div>
	</header>

	<!-- A ------------------------------------------------------------------- -->
	<Section
		listen={false}
		id="assumptions"
		n="A"
		kicker="What the method needs"
		title="Three assumptions behind the county estimates, and which of them can be checked"
	>
		<Figure
			id="tab-assumptions"
			kind="Table"
			n={3}
			title="What the method needs, and what can be checked"
			tags={['published', 'added']}
			width="text"
		>
			<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
			<div class="scroll-x" tabindex="0" role="region" aria-label="Table 3, scrollable">
				<table class="data-table assume">
					<thead>
						<tr>
							<th scope="col">Assumption</th><th scope="col">In plain words</th><th scope="col">
								Can it be checked?
							</th>
						</tr>
					</thead>
					<tbody>
						<tr>
							<th scope="row">Relevance</th>
							<td>Predicted layoffs track actual layoffs.</td>
							<td>
								Yes. The paper’s weak-identification test (Kleibergen–Paap F) is about <N
									k="t2c4_kpf"
								/>, far above the usual rule of thumb of 10 for one instrumented variable.
							</td>
						</tr>
						<tr>
							<th scope="row">Exclusion</th>
							<td>2011 factory share moves the vote only through 2012–15 layoffs.</td>
							<td>
								No. The authors add controls (unemployment, college-educated share, male share,
								white share) and state fixed effects.
							</td>
						</tr>
						<tr>
							<th scope="row">Shares as good as random</th>
							<td>2011 factory share is unrelated to other causes of the 2012–16 swing.</td>
							<td>
								Partly. One can check whether the 2011 factory share goes with other measured county
								traits; that cannot rule out traits nobody measured.
							</td>
						</tr>
					</tbody>
				</table>
			</div>
			{#snippet source()}assumptions, controls and weak-identification statistic: Baccini and
				Weymouth (2021), pp. 555–557 and Table 2; instrumented variable: their
				<code>county_level.do</code>. The last column is our assessment.{/snippet}
		</Figure>
	</Section>

	<!-- B ------------------------------------------------------------------ -->
	<Section
		listen={false}
		id="robustness"
		n="B"
		kicker="How stable the county result is"
		title="The county estimate shrinks by {n(
			't2_drop_pct'
		)} once population mix is held fixed, and it is near zero in 2008"
	>
		<div class="col prose">
			<p>
				Adding the white share of each county’s population moves the white-layoffs coefficient from <N
					k="t2c4_white_b"
					link
				/> to
				<N k="t2c5_white_b" link />, a drop of <N k="t2_drop_pct" /> (our arithmetic). The paper’s text
				describes the drop as roughly 25%; its own table gives the larger figure.
			</p>
			<p>
				The estimate is <N k="t6c4_white_b" link /> in 2012, less than half the 2016 size, and <N
					k="t6c3_white_b"
					link
				/> in 2008, when a Republican held the White House. The authors read this as voters punishing
				Democratic incumbents for layoffs, most of all in 2016; in 2012, they argue, the Republican challenger
				was less reactionary.
			</p>
		</div>
		<Figure
			id="fig-coef"
			n={4}
			title="White workers’ layoffs: estimate across specifications and elections"
			tags={['published', 'replication']}
		>
			<CoefChart />
			{#snippet caption()}
				Points are the paper’s estimates (percentage points for one more layoff per 100 workers).
				Bars are 95% intervals we computed for this website as estimate ± 1.96 standard errors. Our
				replication gives identical estimates and standard errors.
			{/snippet}
			{#snippet source()}Baccini and Weymouth (2021), Table 2 cols. 4–6 and Table 6 cols. 3–4; our
				replication: group notebook, cells 8 and 12 (<a href={LINKS.groupCommit}>
					commit 2b601aa
				</a>).{/snippet}
		</Figure>
	</Section>

	<!-- C ------------------------------------------------------------------ -->
	<Section
		listen={false}
		id="who"
		n="C"
		kicker="Who changed their vote?"
		title="County totals cannot show who changed their vote"
	>
		<div class="col prose">
			<p>
				Everything so far compares places. A county where white workers lost jobs and the Democrats
				lost votes does not show that white workers were the ones who switched. Reading individual
				behaviour off group totals is the <Note term="ecological fallacy">
					Drawing conclusions about individuals from data on groups. Different patterns of
					individual choices can produce the same group total.
				</Note>. Scroll through a made-up county to see why.
			</p>
		</div>
		<Figure
			id="fig-ballots"
			n={5}
			title="One county result, two different stories"
			tags={['illustration']}
		>
			<BallotStory />
			{#snippet caption()}Made-up numbers. Every voter turns out in both elections, so only vote
				switching changes the result.{/snippet}
		</Figure>
		<div class="col prose">
			<p>
				That is why the second half of the paper turns to a survey that records each voter’s race.
			</p>
		</div>
	</Section>

	<!-- D ------------------------------------------------------------------- -->
	<Section
		listen={false}
		id="standard-errors"
		n="D"
		kicker="Survey standard errors, column by column"
		title="The paper’s significance stars fit clustered standard errors in all four columns, the printed numbers do not"
	>
		<div class="col prose">
			<p>
				Our replication gives the same estimates. The standard errors are another matter. The table
				note and the authors’ code both <Note term="cluster">
					Clustered standard errors allow the unexplained part of people’s votes to be correlated
					within a county. People in one county share the same layoffs, so treating them as
					independent overstates how much information the data hold.
				</Note> standard errors by county. Computed that way, as our group’s code does, they are larger
				than the printed ones (column 3: <N k="t3c3_int_se_grp" /> against <N
					k="t3c3_int_se_pub"
				/>). The printed numbers match standard errors computed without clustering, which we checked
				for this website. Yet the same table note ends with “Robust standard errors in parentheses”,
				which fits the printed numbers: the note contradicts itself.
			</p>
			<p>
				The paper’s significance stars fit the clustered errors in all four columns (Table 2 on the
				main page shows them). Column 3 carries one star, the usual mark for p &lt; 0.10, and the
				clustered error gives p = <N k="t3c3_p_cluster" link />; the printed error would put it
				under 5% (p = <N k="t3c3_p_printed" link />, our arithmetic). Columns 2 and 4 carry two
				stars: the printed errors would give three (p =
				<N k="t3c2_p_printed" link /> and <N k="t3c4_p_printed" link />), the clustered ones give
				two (p = <N k="t3c2_p_cluster" link /> and <N k="t3c4_p_cluster" link />). So the stars seem
				to come from clustered errors and the printed numbers from unclustered ones. The paper does
				not say why.
			</p>
		</div>
	</Section>

	<!-- E ------------------------------------------------------------------- -->
	<Section
		listen={false}
		id="related"
		n="E"
		kicker="Related survey results"
		title="Two related survey results replicate exactly"
	>
		<div class="col prose">
			<p>
				Two related results replicate exactly. Compared with white respondents, Black respondents in
				hard-hit counties were more likely to vote for Clinton (paper’s Table 4: <N
					k="t4c1_black_int"
				/>). In a second survey, the American National Election Studies, white respondents in
				harder-hit districts were less likely to say the national economy had improved (<N
					k="t5c1_int"
				/>) or that there is opportunity to get ahead (<N k="t5c3_int" />), but no different about
				their own finances (<N k="t5c4_int" />, not significant).
			</p>
		</div>
	</Section>

	<!-- F ------------------------------------------------------------------- -->
	<Section
		listen={false}
		id="extension-detail"
		n="F"
		kicker="Our extension in detail"
		title="Give each state its own racial voting gap, and the survey estimate falls almost to zero"
	>
		<div class="col prose">
			<p>
				The survey model compares white and non-white voters within counties, but it compares
				counties across the whole country. The gap between white and non-white voters differs a lot
				from state to state, for reasons such as regional political history. If the hardest-hit
				states also had wide gaps, the estimate could be picking up a regional pattern rather than
				an effect of layoffs.
			</p>
			<p>
				So we added to the paper’s column 3 a separate white-voter term for every state in the
				sample except California, the reference (<N k="ext_state_terms" /> terms). The sample covers the
				48 states on the map (Figure 1 on the main page) but not its 49th tile, Washington, DC: DC has
				no senators, and the model controls for approval of the respondent’s senator, so its respondents
				drop out of the paper’s models as well. Now only counties within the same state are compared.
				On the same <N k="ext_n" /> respondents in <N k="ext_counties" /> counties, the estimate falls
				from <N k="ext_base_b" link /> to <N k="ext_sw_b" link />, with a 95% interval from <N
					k="ext_sw_lo"
				/> to <N k="ext_sw_hi" />.
			</p>
			<p>
				The paper’s survey result seems to come mostly from differences between states, not between
				counties of the same state. That does not show layoffs had no effect: the interval is wide
				and still contains the paper’s estimate. And if layoffs widened the racial gap across a
				whole state, the state terms would absorb part of the very effect we are looking for.
			</p>
		</div>
		<Figure
			id="fig-extension"
			n={6}
			title="White respondents × layoffs, with and without a separate gap for each state"
			tags={['replication']}
		>
			<ExtensionChart />
			{#snippet caption()}
				Point: estimate; bar: 95% interval with county-clustered standard errors (t distribution,
				counties − 1 degrees of freedom). Hollow point: the other model. Same sample in both models.
			{/snippet}
			{#snippet source()}
				our PS3 report (Table 5, Figure 1) and group notebook, cells 17–18 (<a
					href={LINKS.groupCommit}
				>
					commit 2b601aa
				</a>); re-estimated for this website with identical results.
			{/snippet}
		</Figure>
	</Section>

	<!-- G ------------------------------------------------------------------ -->
	<Section
		listen={false}
		id="limits"
		n="G"
		kicker="What the evidence can and cannot show"
		title="Four limits, and how each could be checked"
	>
		<div class="col">
			<ol class="limits">
				<li>
					<h3>Places, not people</h3>
					<p>
						Even the survey compares groups of different people; it never follows the same voter
						from one election to the next.
					</p>
					<p class="settle">
						<b>How to test it:</b> a panel of the same voters observed before and after a local plant
						closes, compared with similar voters elsewhere.
					</p>
				</li>
				<li>
					<h3>One unusual election</h3>
					<p>
						The effect is largest in 2016, smaller in 2012 and close to zero in 2008. With only
						three elections, the larger 2016 effect cannot be told apart from anything else
						particular to that year, such as Trump’s campaign.
					</p>
					<p class="settle">
						<b>How to test it:</b> the same analysis for later elections and for other countries.
					</p>
				</li>
				<li>
					<h3>An assumption that can be probed, not proven</h3>
					<p>
						The design needs 2011 factory jobs to affect the vote only through later layoffs. If
						factory towns were already drifting away from the Democrats, the estimate would
						overstate the effect.
					</p>
					<p class="settle">
						<b>How to probe it:</b> checking that predicted 2012–15 layoffs do not “predict” vote changes
						before 2012. Passing this check makes the assumption more plausible; it cannot prove it.
					</p>
				</li>
				<li>
					<h3>Fragile survey evidence</h3>
					<p>
						The survey result depends on how standard errors are computed and on whether states are
						compared with each other.
					</p>
					<p class="settle">
						<b>How to test it:</b> reporting clustered errors and the within-state comparison alongside
						the main estimate.
					</p>
				</li>
			</ol>
		</div>
	</Section>

	<!-- H ------------------------------------------------------------------ -->
	<Section
		listen={false}
		id="sources"
		n="H"
		kicker="Sources, data and credits"
		title="Sources, data and credits"
	>
		<div class="col sources">
			<h3>The paper and its data</h3>
			<ul class="refs">
				<li>
					Baccini, L. and Weymouth, S. (2021). Gone For Good: Deindustrialization, White Voter
					Backlash, and US Presidential Voting. <i>American Political Science Review</i> 115(2),
					550–567. <a href={LINKS.paper}>doi:10.1017/S0003055421000022</a>
				</li>
				<li>
					Baccini, L. and Weymouth, S. (2021). Replication data for: Gone For Good. Harvard
					Dataverse. <a href={LINKS.dataverse}>doi:10.7910/DVN/UW8G4Y</a>
				</li>
				<li>
					Bartik, T. J. (1991). <i>
						Who Benefits from State and Local Economic Development Policies?
					</i> W. E. Upjohn Institute for Employment Research.
				</li>
				<li>
					Goldsmith-Pinkham, P., Sorkin, I. and Swift, H. (2020). Bartik Instruments: What, When,
					Why, and How.
					<i>American Economic Review</i> 110(8), 2586–2624.
				</li>
			</ul>
			<p class="small">
				The underlying data come from the US Census Bureau’s Quarterly Workforce Indicators, Dave
				Leip’s Atlas of US Presidential Elections, the Local Area Unemployment Statistics, the
				Cooperative Congressional Election Study and the American National Election Studies, as
				assembled by the authors.
			</p>

			<h3>Our replication</h3>
			<p class="small">
				Our group re-implemented the authors’ Stata code in Python: <a href={LINKS.groupRepo}>
					PS3 replication repository
				</a>
				(<a href={LINKS.groupCommit}>commit 2b601aa</a>). Our PS3 report discusses the paper’s
				Tables 2–4 and our extension; the same notebook also replicates Tables 1 and 5–7, which this
				site uses for the 2008 and 2012 elections and for the second survey (section E). This
				website reads its numbers from that notebook and from the paper; every number on the page is
				listed with its source in the <a href={LINKS.siteRepo}>website repository</a>’s
				<a href="{LINKS.siteRepo}/blob/main/NUMBERS.md"><code>NUMBERS.md</code></a>, and every place
				where the paper and our replication disagree is in
				<a href="{LINKS.siteRepo}/blob/main/DISCREPANCIES.md"><code>DISCREPANCIES.md</code></a>.
				Pointing at a number shows where it comes from. The site shows only published estimates, our
				model results and averages of county values; it contains no individual survey responses.
			</p>

			<h3>How to read the labels</h3>
			<ul class="small labels">
				<li><SourceTag kind="published" /> numbers printed in Baccini and Weymouth (2021).</li>
				<li>
					<SourceTag kind="replication" /> results from our group’s PS3 replication: the report and its
					notebook, which re-run the authors’ models in Python.
				</li>
				<li>
					<SourceTag kind="added" /> worked out for this website on top of the PS3 work: averages from
					the authors’ county file (main page, sections 02 and 03), arithmetic on reported numbers (intervals,
					p-values, percentages), our cell-by-cell comparison with the paper and the check of the printed
					survey standard errors.
				</li>
				<li><SourceTag kind="illustration" /> made-up numbers or drawings that explain an idea.</li>
			</ul>

			<h3>Credits</h3>
			<p class="small">
				<Byline />. {COURSE}. Problem sets 3 and 4.
			</p>
			<p class="small">
				<b>Use of AI.</b> The website code, the data checks and a first draft of the text were prepared
				with an AI assistant (Claude, by Anthropic). The group reviewed, rewrote and checked the content,
				and is responsible for it. The podcast voices were made with ElevenLabs (elevenlabs.io).
			</p>
			<p class="small">
				Built with SvelteKit and D3. Typefaces: Newsreader, Public Sans and Big Shoulders Display
				(SIL Open Font Licence). Text and figures: CC BY 4.0; code: MIT; the podcast audio is not
				covered. Details in the <a href="{LINKS.siteRepo}#licence">repository</a>.
			</p>
		</div>
	</Section>
</main>

<footer class="foot">
	<div class="col">
		<p>Gone for Good · replication notes · {PUBLISHED}</p>
		<p>
			<span class="foot__item"><a href={resolve('/')}>Back to the main page</a>&nbsp;·</span>
			<span class="foot__item">
				<ShareButton title="Replication notes · Gone for Good" path="notes/" />&nbsp;·
			</span>
			<a href="#top">Back to top</a>
		</p>
	</div>
</footer>

<style>
	.skip {
		position: absolute;
		left: 1rem;
		top: -3rem;
		z-index: 50;
		padding: 0.5rem 0.8rem;
		background: var(--ink);
		color: var(--paper);
		font-family: var(--f-sans);
		font-size: 0.9rem;
		border-radius: 4px;
	}
	.skip:focus {
		top: 0.6rem;
	}
	.mast__rail {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: 0.3rem 1.2rem;
		padding: 0.55rem 0;
		border-top: 3px solid var(--ink);
		border-bottom: 1px solid var(--ink);
		font-family: var(--f-sans);
		font-size: var(--fs-label);
		font-weight: 700;
		margin-bottom: clamp(1.6rem, 4vw, 3rem);
	}
	.mast__kicker {
		color: var(--amber-deep);
		text-transform: uppercase;
		letter-spacing: 0.08em;
	}
	.mast__topic {
		font-weight: 550;
		color: var(--ink-2);
	}
	.mast__date {
		margin-left: auto;
		font-weight: 500;
		color: var(--ink-3);
	}
	h1 {
		font-family: var(--f-serif);
		font-size: clamp(2.75rem, 1.1rem + 6.1vw, 7rem);
		font-weight: 500;
		line-height: 1.02;
		letter-spacing: -0.032em;
		font-variation-settings: 'opsz' 72;
		max-width: 15ch;
		text-wrap: balance;
	}
	.mast__dek {
		margin-top: clamp(1rem, 2.4vw, 1.6rem);
		font-size: clamp(1.15rem, 1.02rem + 0.55vw, 1.42rem);
		line-height: 1.45;
		color: var(--ink-2);
		max-width: 40rem;
	}
	/* limits */
	.limits {
		list-style: none;
		padding: 0;
		margin: 0;
		counter-reset: lim;
		display: grid;
		gap: 1.6rem;
	}
	.limits li {
		counter-increment: lim;
		position: relative;
		padding-left: 2.6rem;
	}
	.limits li::before {
		content: counter(lim);
		position: absolute;
		left: 0;
		top: -0.1rem;
		font: 800 2rem/1 var(--f-display);
		color: var(--amber-deep);
	}
	.settle {
		margin-top: 0.5rem;
		font-family: var(--f-sans);
		font-size: 0.9rem;
		color: var(--ink-2);
	}
	/* sources */
	.sources h3 {
		margin-top: 2rem;
	}
	.sources h3:first-child {
		margin-top: 0;
	}
	.refs {
		padding-left: 1.1rem;
		font-size: 0.95rem;
		line-height: 1.5;
	}
	.refs li + li {
		margin-top: 0.5rem;
	}
	.refs a {
		word-break: break-word;
	}
	.small {
		font-family: var(--f-sans);
		font-size: 0.88rem;
		line-height: 1.55;
		color: var(--ink-2);
		margin-top: 0.6rem;
	}
	.labels {
		list-style: none;
		padding-left: 0;
	}
	.labels li + li {
		margin-top: 0.55rem;
	}
	.labels :global(.tag) {
		margin-right: 0.35rem;
	}
	code {
		font-size: 0.88em;
		background: var(--paper-2);
		padding: 0.05em 0.3em;
		border-radius: 3px;
	}
	/* words, not figures: ordinary (proportional) digits read better */
	.assume td {
		font-variant-numeric: lining-nums proportional-nums;
	}
	.mast {
		padding: clamp(1.6rem, 4.5vw, 3.6rem) 0 0.5rem;
	}
	.limits h3,
	.sources h3 {
		font-family: var(--f-sans);
		font-size: 1.05rem;
		font-weight: 700;
		margin-bottom: 0.35rem;
	}
	.assume td,
	.assume thead th {
		text-align: left;
	}
	.mast__dek a {
		color: var(--ink);
	}
	.foot {
		margin-top: var(--section-gap);
		padding: 2rem 0 3rem;
		border-top: 1px solid var(--rule-strong);
		font-family: var(--f-sans);
		font-size: 0.82rem;
		color: var(--ink-3);
	}
	.foot .col {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		gap: 0.4rem 1rem;
	}
	/* break between the links, never inside one or before its dot */
	.foot a,
	.foot__item {
		white-space: nowrap;
	}
</style>
