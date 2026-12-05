<!--
  The article. DRAFT TEXT written by Claude for the group to rewrite (see src/lib/config.ts: DRAFT).
  Every number is either a <N k="..."/> from src/lib/data/site.json or comes from a component that
  reads the same file. NUMBERS.md lists each one with its source and where it appears.
-->
<script lang="ts">
	import TopBar from '#lib/components/TopBar.svelte';
	import Section from '#lib/components/Section.svelte';
	import Figure from '#lib/components/Figure.svelte';
	import SourceTag from '#lib/components/SourceTag.svelte';
	import N from '#lib/components/N.svelte';
	import Note from '#lib/components/Note.svelte';
	import Question from '#lib/components/Question.svelte';
	import Part from '#lib/components/Part.svelte';
	import NumCheck from '#lib/components/NumCheck.svelte';
	import ChoiceCheck from '#lib/components/ChoiceCheck.svelte';
	import QuizProgress from '#lib/components/QuizProgress.svelte';
	import TileMap from '#lib/components/TileMap.svelte';
	import Verdict from '#lib/components/Verdict.svelte';
	import DecileChart from '#lib/components/DecileChart.svelte';
	import MethodDiagram from '#lib/components/MethodDiagram.svelte';
	import CountyTable from '#lib/components/CountyTable.svelte';
	import CoefChart from '#lib/components/CoefChart.svelte';
	import BallotStory from '#lib/components/BallotStory.svelte';
	import SurveyTable from '#lib/components/SurveyTable.svelte';
	import ExtensionChart from '#lib/components/ExtensionChart.svelte';
	import Listen from '#lib/components/Listen.svelte';
	import Dock from '#lib/components/Dock.svelte';
	import Transcript from '#lib/components/Transcript.svelte';
	import {
		AUTHORS,
		COURSE,
		DRAFT,
		LINKS,
		PUBLISHED,
		TEAM_NAME,
		USE_TEAM_NAME
	} from '#lib/config.ts';
	import { n, v, states } from '#lib/data.ts';
	import { drawIn } from '#lib/drawin.ts';

	const byline = USE_TEAM_NAME
		? TEAM_NAME
		: AUTHORS.slice(0, -1).join(', ') + ' and ' + AUTHORS[AUTHORS.length - 1];

	const top3 = [...states.years['2016'].states]
		.filter((s) => Number.isFinite(s.layoffs_all))
		.sort((a, b) => (b.layoffs_all as number) - (a.layoffs_all as number))
		.slice(0, 3)
		.map((s) => s.name);

	const SECTIONS = [
		{ id: 'in-brief', title: 'The paper in brief' },
		{ id: 'where', title: 'Where the layoffs were' },
		{ id: 'pattern', title: 'The raw pattern' },
		{ id: 'method', title: 'How the authors isolate layoffs' },
		{ id: 'counties', title: 'County results' },
		{ id: 'robustness', title: 'How stable the county result is' },
		{ id: 'who', title: 'Who changed their vote?' },
		{ id: 'survey', title: 'Survey results' },
		{ id: 'extension', title: 'Our extension' },
		{ id: 'limits', title: 'What the evidence can and cannot show' },
		{ id: 'test', title: 'Test yourself' },
		{ id: 'sources', title: 'Sources, data and credits' }
	];
</script>

<svelte:head>
	<title>Gone for Good: factory layoffs and the 2016 white vote, a replication</title>
	<meta
		name="description"
		content="A replication of Baccini and Weymouth (2021): what manufacturing layoffs did to the 2016 US presidential vote, re-run from the authors' files, with interactive charts and exam-style questions."
	/>
	<meta name="robots" content="noindex" />
</svelte:head>

<a class="skip" href="#main">Skip to the article</a>

{#if DRAFT}
	<p class="draftline">
		Draft for group review. Text written by Claude as a starting point; the group rewrites it before
		submission.
	</p>
{/if}

<TopBar sections={SECTIONS.map((s, i) => ({ id: s.id, title: s.title }))} />

<main id="main">
	<header class="mast" id="top">
		<div class="col-wide">
			<p class="mast__rail">
				<span class="mast__kicker">A replication</span>
				<span class="mast__topic">Political economy · Econometrics</span>
				<span class="mast__date">{PUBLISHED}</span>
			</p>
			<h1>Factory layoffs and the white vote, <span class="nobr">re-examined</span></h1>
			<div class="mast__grid">
				<div class="mast__main">
					<p class="mast__dek">
						In 2021 Leonardo Baccini and Stephen Weymouth reported that where factories shed jobs,
						white voters turned away from the Democrats. We re-ran their analysis from their own
						files. Our code reproduces every county estimate in the paper. The survey estimates
						match too, but their printed standard errors are smaller than the clustered ones the
						authors’ code specifies, and the main one shrinks towards zero once each state gets its
						own racial voting gap.
					</p>
					<Listen />
				</div>
				<div class="mast__side">
					<p class="mast__by">By {byline}</p>
					<p class="mast__meta">{COURSE}</p>
					<p class="mast__ref">
						Re-examining: Baccini, L. and Weymouth, S. (2021). Gone For Good: Deindustrialization,
						White Voter Backlash, and US Presidential Voting. <i>
							American Political Science Review
						</i>
						115(2), 550–567. <a href={LINKS.paper}>doi:10.1017/S0003055421000022</a>
					</p>
				</div>
			</div>
		</div>
	</header>

	<!-- 01 ------------------------------------------------------------------ -->
	<Section
		id="in-brief"
		n="01"
		kicker="The paper in brief"
		title="Lost factory jobs moved white and non-white voters in opposite directions"
	>
		<div class="col-wide brief">
			<div class="brief__paper">
				<p class="brief__src"><SourceTag kind="published" /></p>
				<p class="brief__label">The question</p>
				<p class="brief__q">
					Did the loss of manufacturing jobs in 2012–2015 change how Americans voted in 2016, and
					did it change white and non-white voters in different ways?
				</p>
				<p class="brief__label">How the authors answer it</p>
				<p>
					They compare the election results of <N k="t2c1_n" /> counties and the answers of <N
						k="t3c1_n"
					/> survey respondents across places with more and fewer factory layoffs. To separate layoffs
					from other differences between places, they predict each county’s layoffs from its 2011 factory
					jobs and national trends.
				</p>
				<p class="brief__label">What they find</p>
				<ul class="brief__list">
					<li>
						Where more <strong class="w">white workers</strong> lost factory jobs, counties swung
						further away from the Democrats in 2016. Where more
						<strong class="nw">non-white workers</strong> lost them, the swing went the other way.
					</li>
					<li>
						In the survey, white voters in hard-hit counties were less likely than their non-white
						neighbours to vote for Hillary Clinton. Black voters there leaned more towards her.
					</li>
					<li>The effect is smaller in 2012 and close to zero in 2008.</li>
					<li>
						The authors’ reading: losing factory work was felt by some white voters as a loss of
						status, and Donald Trump’s campaign spoke to it.
					</li>
				</ul>
			</div>
			<div class="brief__ours">
				<p class="brief__label">What we found when we re-ran it</p>
				<ol class="brief__checks">
					<li>
						<b>County results: confirmed.</b> Every coefficient and standard error in the paper’s
						county tables comes out the same.
						<span class="brief__src"><SourceTag kind="replication" /></span>
					</li>
					<li>
						<b>Survey results: same estimates, larger standard errors.</b> Clustered by county, as
						the paper’s note and the authors’ code specify, the standard errors come out larger than
						the printed ones, which match errors computed without clustering. The paper’s
						significance stars fit the clustered errors: the main survey estimate is significant at
						the 10% level, not at 5% (p = <N k="t3c3_p_cluster" />).
						<span class="brief__src">
							<SourceTag kind="replication" />
							<SourceTag kind="added" />
						</span>
					</li>
					<li>
						<b>Our extension:</b> when each state gets its own gap between white and non-white
						voters, the survey estimate falls from <N k="ext_base_b" /> to <N k="ext_sw_b" />.
						<span class="brief__src"><SourceTag kind="replication" /></span>
					</li>
				</ol>
				<p class="brief__score">
					For this website we compared all <N k="cmp_total" /> numbers in the paper’s seven tables with
					our group’s notebook: <N k="cmp_match" /> match exactly. Most of the rest are the survey standard
					errors discussed in section 08; the others are sample counts that differ slightly and test statistics
					that differ in the last digit.
					<span class="brief__src"><SourceTag kind="added" /></span>
				</p>
			</div>
		</div>
	</Section>

	<!-- 02 ------------------------------------------------------------------ -->
	<Section
		id="where"
		n="02"
		kicker="Where the layoffs were"
		title="Factory layoffs hit the industrial Midwest and the South hardest"
	>
		<div class="col prose">
			<p class="lede">
				The paper measures deindustrialization with a simple count: manufacturing layoffs in a
				county over the four years before an election, divided by the number of people working in
				the county in an earlier year. A value of 6 means six layoffs for every 100 workers. Census
				records also note the race of each laid-off worker, so layoffs can be split into those of
				white and of non-white workers.
			</p>
			<p>
				Before the 2016 election the average county lost <N k="desc_nat_layoffs_2016" /> manufacturing
				jobs per 100 workers. The highest state averages were in {top3[0]}, {top3[1]} and {top3[2]}.
				Select a tile to compare a state across elections, or switch to the change in the Democratic
				vote.
			</p>
		</div>
		<Figure
			id="fig-map"
			n={1}
			title="Manufacturing layoffs per 100 workers, by state (averages of county values)"
			tags={['added']}
		>
			<TileMap />
			{#snippet caption()}
				Each tile averages the counties with data, each county counting once. Washington, DC, is a
				single county. Layoffs are summed over the four years before the election and divided by
				employment in all sectors in an earlier year.
			{/snippet}
			{#snippet source()}
				the authors’ county file (Census Quarterly Workforce Indicators; Dave Leip’s Atlas of US
				Presidential Elections); state averages computed for this website.
			{/snippet}
		</Figure>
	</Section>

	<!-- 03 ------------------------------------------------------------------ -->
	<Section
		id="pattern"
		n="03"
		kicker="The raw pattern"
		title="The hardest-hit counties swung furthest from the Democrats, but they differ in other ways too"
	>
		<div class="col prose">
			<p>
				Sort the counties by their layoffs and cut them into ten equal groups. In 2016 the
				Democratic share fell almost everywhere, but it fell further where layoffs were high: by <N
					k="desc_dec_low_y"
					link
				/> points in the least-hit tenth and <N k="desc_dec_high_y" link /> points in the most-hit tenth.
			</p>
			<p>
				Sorting by white workers’ layoffs makes the slope steeper. Sorting by non-white workers’
				layoffs turns it around.
			</p>
			<p>
				This compares places; it does not show cause and effect. Counties with many factory jobs may
				differ from others in the age, education or racial make-up of their residents, and any of
				these could move the vote on its own.
			</p>
		</div>
		<Figure
			id="fig-deciles"
			n={2}
			title="Change in the Democratic share of the two-party vote, 2012 to 2016, by tenth of counties"
			tags={['added']}
		>
			<DecileChart />
			{#snippet caption()}
				Each bar is one tenth of counties (about 307 each), sorted by layoffs per 100 workers in
				2012–2015. Bar height is the plain average change in the Democratic share, in percentage
				points. No controls.
			{/snippet}
			{#snippet source()}the authors’ county file; our calculation for this website.{/snippet}
		</Figure>
	</Section>

	<!-- 04 ------------------------------------------------------------------ -->
	<Section
		id="method"
		n="04"
		kicker="How the authors isolate layoffs"
		title="To separate layoffs from everything else, the authors predict them from 2011 factory jobs"
	>
		<div class="col prose">
			<p>
				If the places that lost factory jobs were already drifting away from the Democrats, a simple
				comparison would mix up the two. So the authors use an <Note term="instrumental variable">
					A variable that moves the explanatory variable (here, layoffs) but is assumed to affect
					the outcome only through it. The estimate then uses only the part of layoffs that the
					instrument predicts. The authors estimate it by two-stage least squares (2SLS).
				</Note>: each county’s predicted layoffs.
			</p>
			<p>
				The prediction multiplies two numbers (Figure 3): the share of the county’s jobs that were
				in manufacturing in 2011, and how fast manufacturing shed workers in the rest of the country
				in 2012–2015. A county that relied heavily on factories is predicted to lose more jobs when
				factories nationwide cut back, whatever happens locally. This is a <Note
					term="shift-share instrument"
				>
					Also called a Bartik instrument, after Bartik (1991): a local share (here the 2011
					manufacturing share) times a national shift (layoffs elsewhere). Goldsmith-Pinkham, Sorkin
					and Swift (2020) show that its validity rests on the local shares being unrelated to other
					causes of the outcome.
				</Note>. The authors compute it for all workers, and for white workers alone when they split
				layoffs by race.
			</p>
			<p>
				That the prediction is strong can be checked. That 2011 factory jobs affect the vote only
				through later layoffs cannot; it has to be argued.
			</p>
		</div>
		<Figure
			id="fig-method"
			n={3}
			title="The chain of reasoning behind the county estimates"
			tags={['illustration', 'published']}
		>
			<MethodDiagram />
			{#snippet source()}our drawing of equations 2–4 in Baccini and Weymouth (2021);
				weak-identification statistic from their Table 2.{/snippet}
		</Figure>
		<Figure
			id="tab-assumptions"
			kind="Table"
			n={1}
			title="What the method needs, and what can be checked"
			tags={['published', 'added']}
			width="text"
		>
			<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
			<div class="scroll-x" tabindex="0" role="region" aria-label="Table 1, scrollable">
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

	<!-- 05 ------------------------------------------------------------------ -->
	<Section
		id="counties"
		n="05"
		kicker="County results"
		title="Where white workers lost factory jobs, the Democrats lost ground; where non-white workers did, they held up better"
	>
		<div class="col prose">
			<p>
				In the paper’s main county model for 2016, one more layoff of a white worker per 100 workers
				goes with a change in the Democratic share of <N k="t2c4_white_b" link /> percentage points. One
				more layoff of a non-white worker goes with a change of +<N k="t2c4_nonwhite_b" link /> points.
				Only the first number rests on the instrument: in the authors’ code, non-white layoffs enter as
				an ordinary control, so the second is not protected against the confounding described in section
				04. The model compares counties within the same state, using <Note
					term="state fixed effects"
				>
					Each state gets its own intercept, so a county is compared only with other counties in the
					same state.
				</Note>.
			</p>
			<p>
				Use the buttons to move between the paper’s specifications. In every one, our group’s code
				gives the same coefficients and standard errors as the printed table.
			</p>
		</div>
		<Figure
			id="tab-county"
			kind="Table"
			n={2}
			title="Change in the Democratic share (percentage points) for one more manufacturing layoff per 100 workers"
			tags={['published', 'replication']}
		>
			<CountyTable />
			{#snippet caption()}
				2SLS estimates; standard error in parentheses under each estimate; *** p &lt; 0.01, ** p
				&lt; 0.05, * p &lt; 0.1 (the paper’s own legend prints “*p &lt; 0.01” for one star, a typo).
				Dots: estimates; bars: 95% intervals, estimate ± 1.96 standard errors (our arithmetic). 2008
				and 2012 are single-election models from the paper’s Table 6.
			{/snippet}
			{#snippet source()}
				Baccini and Weymouth (2021), Tables 2 and 6; our replication: group notebook, <a
					href={LINKS.groupCommit}
				>
					commit 2b601aa
				</a>.
			{/snippet}
		</Figure>
	</Section>

	<!-- 06 ------------------------------------------------------------------ -->
	<Section
		id="robustness"
		n="06"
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

	<!-- 07 ------------------------------------------------------------------ -->
	<Section
		id="who"
		n="07"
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

	<!-- 08 ------------------------------------------------------------------ -->
	<Section
		id="survey"
		n="08"
		kicker="Survey results"
		title="In the survey, the gap between white and non-white Clinton voting was wider where layoffs were higher"
	>
		<div class="col prose">
			<p>
				The Cooperative Congressional Election Study asked about <N k="t3c1_n" /> Americans after the
				2016 election how they voted, and recorded their race and county. The authors compare white and
				non-white respondents <em>within</em> the same county, using <Note
					term="county fixed effects"
				>
					Each county gets its own intercept. Anything shared by everyone in a county, including its
					layoffs, drops out; what remains is the gap between white and non-white respondents and
					how that gap varies with layoffs.
				</Note>, and ask whether the gap between them is wider where layoffs were higher.
			</p>
			<p>
				It is. In the paper’s fullest model (column 3) the estimate is <N k="t3c3_int_b" link />:
				one more layoff per 100 workers goes with white respondents being about half a percentage
				point less likely than non-white respondents to vote for Clinton.
			</p>
			<!-- a pull quote repeats words from the page (section 01), so screen readers skip it -->
			<aside class="pull" aria-hidden="true" use:drawIn>
				<p>Same estimates, larger uncertainty.</p>
			</aside>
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
				The paper’s significance stars fit the clustered errors in all four columns (the stars in
				the table below). Column 3 carries one star, the usual mark for p &lt; 0.10, and the
				clustered error gives p = <N k="t3c3_p_cluster" link />; the printed error would put it
				under 5% (p = <N k="t3c3_p_printed" link />, our arithmetic). Columns 2 and 4 carry two
				stars: the printed errors would give three (p =
				<N k="t3c2_p_printed" link /> and <N k="t3c4_p_printed" link />), the clustered ones give
				two (p = <N k="t3c2_p_cluster" link /> and <N k="t3c4_p_cluster" link />). So the stars seem
				to come from clustered errors and the printed numbers from unclustered ones. The paper does
				not say why. Switch between the two below.
			</p>
		</div>
		<Figure
			id="tab-survey"
			kind="Table"
			n={3}
			title="White respondents × layoffs: printed and clustered standard errors"
			tags={['published', 'replication', 'added']}
		>
			<SurveyTable />
			{#snippet caption()}
				2SLS with county fixed effects; individual and county controls interacted with being white.
				Estimates are identical in the paper and our replication. Stars on the estimates are the
				paper’s; under each standard error, the stars it would give (red where they differ from the
				paper’s): *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1. The paper’s own legend prints “*p
				&lt; 0.01” for one star, a typo. p-values here use the normal distribution; Figure 6 and the
				three checks at the end of section 09 (steps 2 and 3) use the t distribution with counties −
				1 degrees of freedom, which changes them only in the fourth decimal. *The paper prints 2,232
				counties for column 4; our replication has 2,233.
			{/snippet}
			{#snippet source()}
				Baccini and Weymouth (2021), Table 3; clustered errors: group notebook (<a
					href={LINKS.groupCommit}
				>
					commit 2b601aa
				</a>) and our own re-estimate; the authors’ code: <code>individual_level.do</code> in their replication
				package.
			{/snippet}
		</Figure>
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

	<!-- 09 ------------------------------------------------------------------ -->
	<Section
		id="extension"
		n="09"
		kicker="Our extension"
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
				48 states on the map (Figure 1) but not its 49th tile, Washington, DC: DC has no senators, and
				the model controls for approval of the respondent’s senator, so its respondents drop out of the
				paper’s models as well. Now only counties within the same state are compared. On the same <N
					k="ext_n"
				/> respondents in <N k="ext_counties" /> counties, the estimate falls from <N
					k="ext_base_b"
					link
				/> to <N k="ext_sw_b" link />, with a 95% interval from <N k="ext_sw_lo" /> to <N
					k="ext_sw_hi"
				/>.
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
		<div class="col prose">
			<p>
				Put together, the survey result goes through three checks: the paper’s printed standard
				error, the clustered one, and the comparison within states.
			</p>
		</div>
		<div class="recap col-wide">
			<Verdict />
		</div>
	</Section>

	<!-- 10 ------------------------------------------------------------------ -->
	<Section
		id="limits"
		n="10"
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

	<!-- 11 ------------------------------------------------------------------ -->
	<Section
		id="test"
		n="11"
		kicker="Test yourself"
		title="Three exam-style questions, from warm-up to stretch"
	>
		<div class="col qs">
			<QuizProgress />

			<Question
				n={1}
				level="Warm-up"
				title="Reading the county estimate"
				parts={['1a', '1b', '1c']}
			>
				{#snippet stem()}
					<p>
						Table 2, column 4 of the paper reports a coefficient of <N k="t2c4_white_b" /> (standard error
						<N k="t2c4_white_se" />) on white workers’ manufacturing layoffs and +<N
							k="t2c4_nonwhite_b"
						/> on non-white workers’ layoffs. Layoffs and the outcome, the change in the Democratic two-party
						vote share from 2012 to 2016, are both measured as shares between 0 and 1. The model has <N
							k="t2c4_n"
						/> counties and state fixed effects.
					</p>
				{/snippet}
				<Part id="1a" letter="a">
					Interpret <N k="t2c4_white_b" /> in one sentence, with units. Write your sentence down, then
					compare it with ours.
					{#snippet answer()}
						<p>
							A county with one more white-worker manufacturing layoff per 100 workers (0.01) in
							2012–2015 is estimated to have a change in the Democratic vote share 0.234 × 0.01 =
							0.00234 lower, that is, 0.23 percentage points, comparing counties in the same state
							with the same controls. It is a 2SLS estimate, so it uses only the variation in
							layoffs predicted by the instrument.
						</p>
					{/snippet}
				</Part>
				<Part id="1b" letter="b">
					Build a 95% confidence interval for this coefficient. Is it significant at 5%?
					{#snippet task()}
						<NumCheck
							id="1b"
							interval
							fields={[
								{ label: 'Lower bound', answer: v('q_t2c4_lo'), tol: 0.002 },
								{ label: 'Upper bound', answer: v('q_t2c4_hi'), tol: 0.002 }
							]}
							hint="Estimate ± 1.96 × standard error."
							success="The interval excludes zero, so the coefficient is significant at 5%."
						/>
					{/snippet}
					{#snippet answer()}
						<p>
							<N k="t2c4_white_b" /> ± 1.96 × <N k="t2c4_white_se" /> = [<N k="q_t2c4_lo" />, <N
								k="q_t2c4_hi"
							/>]. The interval excludes zero (t ≈ <N k="q_t2c4_t" />), so the coefficient is
							significant at 5%, and at 1%.
						</p>
					{/snippet}
				</Part>
				<Part id="1c" letter="c">
					In Figure 2 the most-hit tenth of counties averaged <N k="desc_dec_high_x" /> layoffs per 100
					workers and the least-hit tenth <N k="desc_dec_low_x" />. A classmate multiplies 0.234 by
					the difference, <N k="q_dec_gap" />, and concludes that layoffs explain a <N
						k="q_naive"
					/>-point swing. Give two reasons why this reading is not valid.
					{#snippet answer()}
						<p>
							Any two of: (1) Figure 2 sorts counties by <em>all</em> workers’ layoffs, but 0.234 is
							the coefficient on <em>white</em> workers’ layoffs, a different variable. (2) The estimate
							is a linear approximation from 2SLS; the top tenth contains extreme values (up to about
							94 layoffs per 100 workers), far from where most counties are, so extrapolating is risky.
							(3) 2SLS weights counties by how strongly their layoffs respond to the instrument; it is
							not the effect for every county. (4) The causal reading still rests on the exclusion restriction,
							which the data cannot confirm (question 2).
						</p>
					{/snippet}
				</Part>
			</Question>

			<Question
				n={2}
				level="Core"
				title="Why an instrument, and what could go wrong"
				parts={['2a', '2b', '2c']}
			>
				{#snippet stem()}
					<p>
						The paper instruments each county’s layoffs <i>L</i><sub>c</sub> with a shift-share
						prediction <i>Z</i><sub>c</sub>: the county’s 2011 manufacturing share of employment
						times national manufacturing layoffs per worker in 2012–2015, leaving the county out.
					</p>
				{/snippet}
				<Part id="2a" letter="a">
					Write down the first and the second stage for a model with one endogenous regressor,
					controls <i>X</i><sub>c</sub> and state fixed effects.
					{#snippet answer()}
						<p>
							First stage: <i>L</i><sub>c</sub> = π<sub>0</sub> + π<sub>1</sub><i>Z</i><sub>c</sub>
							+ <i>X</i><sub>c</sub>′γ + δ<sub>s</sub> + <i>u</i><sub>c</sub>.
						</p>
						<p>
							Second stage: ΔDem<sub>c</sub> = β<sub>0</sub> + β<sub>1</sub><i>L̂</i><sub>c</sub> +
							<i>X</i><sub>c</sub>′ζ + δ<sub>s</sub> + ε<sub>c</sub>, where <i>L̂</i><sub>c</sub> is
							the fitted value from the first stage. (In column 4, the authors’ code instruments
							only white layoffs, with the white-worker version of the instrument; non-white layoffs
							sit in
							<i>X</i><sub>c</sub> as a control.)
						</p>
					{/snippet}
				</Part>
				<Part id="2b" letter="b">
					Suppose counties with many factory jobs in 2011 were already drifting away from the
					Democrats for reasons unrelated to later layoffs. Which assumption fails, and in which
					direction is the 2SLS estimate biased?
					{#snippet task()}
						<ChoiceCheck
							id="2b"
							legend="In which direction is the estimate biased?"
							options={[
								{
									label: 'Towards zero: it understates how much layoffs hurt the Democrats',
									why: 'That would need the instrument to go with a more pro-Democratic trend. Here a higher factory share goes with a more negative one.'
								},
								{
									label:
										'Downwards: more negative, so it overstates how much layoffs hurt the Democrats',
									correct: true,
									why: 'plim β̂ = β + Cov(Z, ε) / Cov(Z, L). Cov(Z, ε) is negative and the first stage is positive, so the bias is negative.'
								},
								{
									label: 'Not biased: the instrument is strong, so the estimate is fine',
									why: 'Strength and validity are separate. A strong instrument that is correlated with ε still gives a biased estimate.'
								}
							]}
						/>
					{/snippet}
					{#snippet answer()}
						<p>
							The exclusion restriction (the instrument must be uncorrelated with ε). Here Cov(<i>
								Z
							</i>, ε) &lt; 0: a higher factory share goes with a more negative Democratic trend.
							The first stage is positive, Cov(<i>Z</i>, <i>L</i>) &gt; 0. Since plim β̂<sub>IV</sub>
							= β + Cov(<i>Z</i>, ε) / Cov(<i>Z</i>, <i>L</i>), the estimate is biased downwards:
							too negative, so it overstates how much layoffs hurt the Democrats.
						</p>
					{/snippet}
				</Part>
				<Part id="2c" letter="c">
					For column 4, where only white layoffs are instrumented, the paper reports a
					weak-identification test (a Kleibergen–Paap F statistic) of about <N k="t2c4_kpf" />. What
					does this rule out, and what does it not?
					{#snippet task()}
						<ChoiceCheck
							id="2c"
							legend="An F statistic of about {n('t2c4_kpf')} rules out:"
							options={[
								{
									label: 'A weak instrument',
									correct: true,
									why: 'Predicted layoffs track actual layoffs closely, so weak-instrument bias and unreliable inference are not a concern. It says nothing about whether the instrument is valid.'
								},
								{
									label: 'A violation of the exclusion restriction',
									why: 'The first stage measures relevance only. No first-stage statistic can show that the instrument is unrelated to ε.'
								},
								{
									label: 'Both: a weak instrument and a violation of the exclusion restriction',
									why: 'Only the first half. No first-stage statistic speaks to the exclusion restriction, and with exactly one instrument for the one instrumented variable there is no over-identification test either. Indirect checks (section 10) can only make it more plausible.'
								}
							]}
						/>
					{/snippet}
					{#snippet answer()}
						<p>
							It rules out a weak instrument: predicted layoffs strongly track actual layoffs, so
							weak-instrument bias and unreliable inference are not a concern (relevance holds). It
							says nothing about exogeneity. A strong but invalid instrument still gives a biased
							estimate. The bias in (b), Cov(<i>Z</i>, ε) / Cov(<i>Z</i>, <i>L</i>), depends on how
							strongly <i>Z</i> is tied to ε and how strongly it moves <i>L</i>, not on F itself: F
							also grows with the number of counties, while the bias stays the same however much
							data there is. So a large F does not mean a small bias.
						</p>
					{/snippet}
				</Part>
			</Question>

			<Question
				n={3}
				level="Stretch"
				title="Survey design, clustering and our extension"
				parts={['3a', '3b', '3c']}
			>
				{#snippet stem()}
					<p>
						Table 3, column 3 estimates Pr(vote Clinton)<sub>ic</sub> = β<sub>1</sub>White<sub>
							i
						</sub>
						+ β<sub>2</sub>(Layoffs<sub>c</sub> × White<sub>i</sub>) + controls + δ<sub>c</sub> + ε<sub>
							ic
						</sub>
						for <N k="t3c3_n" /> respondents in <N k="t3c3_counties" /> counties, with county fixed effects
						δ<sub>c</sub>. The estimate of β<sub>2</sub> is <N k="t3c3_b_full" />.
					</p>
				{/snippet}
				<Part id="3a" letter="a">
					Why is there no coefficient on Layoffs<sub>c</sub> by itself, and what exactly does β<sub>
						2
					</sub>
					compare?
					{#snippet task()}
						<ChoiceCheck
							id="3a"
							legend="β₂ compares:"
							options={[
								{
									label: 'Respondents in hard-hit counties with respondents in other counties',
									why: 'That comparison is absorbed by the county fixed effects: everyone in a county has the same layoffs.'
								},
								{
									label: 'White with non-white respondents in the same county',
									why: 'That average gap is β₁. β₂ asks how the gap changes with county layoffs.'
								},
								{
									label:
										'The white–non-white gap in hard-hit counties with the same gap in other counties',
									correct: true,
									why: 'The county fixed effects remove everything respondents in a county share. What is left is the white–non-white gap within each county, and β₂ measures how it changes with layoffs.'
								}
							]}
						/>
					{/snippet}
					{#snippet answer()}
						<p>
							Layoffs are the same for everyone in a county, so the county fixed effects absorb
							them. β<sub>2</sub> is identified from the gap between white and non-white respondents within
							each county, and measures how that gap changes with county layoffs: a difference in differences
							across groups and counties.
						</p>
					{/snippet}
				</Part>
				<Part id="3b" letter="b">
					The printed standard error of β<sub>2</sub> is <N k="t3c3_int_se_pub" />; with errors
					clustered by county it is <N k="t3c3_int_se_grp" />. Compute z and the two-sided p-value
					with the clustered error. Then explain why clustering matters here and what happens to a
					5% test.
					{#snippet task()}
						<NumCheck
							id="3b"
							fields={[
								{ label: 'z (clustered)', answer: v('t3c3_z_cluster'), tol: 0.015 },
								{ label: 'p-value', answer: v('t3c3_p_cluster'), tol: 0.003 }
							]}
							hint="z = estimate ÷ standard error; p = 2 × Φ(−|z|)."
							success="Above 0.05: with clustered errors the estimate is not significant at 5%."
						/>
					{/snippet}
					{#snippet answer()}
						<p>
							Respondents in one county share the same layoffs and county-level shocks, so their
							errors are correlated. Ignoring that treats them as independent pieces of information
							and understates the uncertainty. With the printed error, z ≈ <N k="t3c3_z_printed" /> and
							p ≈ <N k="t3c3_p_printed" />: significant at 5%, although the paper itself prints only
							one star. With the clustered error, z ≈ <N k="t3c3_z_cluster" /> and p ≈ <N
								k="t3c3_p_cluster"
							/>: not significant at 5%, only at 10%.
						</p>
					{/snippet}
				</Part>
				<Part id="3c" letter="c">
					Our extension adds a White × state term for every state except one. β<sub>2</sub> falls to
					<N k="ext_sw_b" /> (95% interval <N k="ext_sw_lo" /> to <N k="ext_sw_hi" />). Interpret
					this, and give one reason why it does not prove the effect is zero.
					{#snippet task()}
						<ChoiceCheck
							id="3c"
							legend="The fall from {n('ext_base_b')} to {n('ext_sw_b')} suggests:"
							options={[
								{
									label: 'Layoffs had no effect on how white people voted',
									why: 'The interval is wide and still contains the original estimate. Failing to reject zero is not evidence that the effect is zero.'
								},
								{
									label: 'The paper’s estimate came mostly from differences between states',
									correct: true,
									why: 'Within a state, hard-hit counties show about the same white–non-white gap as the others. But if layoffs widened the gap across a whole state, the state terms absorb part of the effect.'
								},
								{
									label: 'The extension uses fewer respondents, so it is noisier',
									why: `It uses the same ${n('ext_n')} respondents in the same counties. Only the comparison changes.`
								}
							]}
						/>
					{/snippet}
					{#snippet answer()}
						<p>
							With White × state terms, β<sub>2</sub> is identified only from differences between counties
							in the same state. The drop means the original estimate came mostly from states with more
							layoffs also having wider white–non-white voting gaps for other reasons.
						</p>
						<p>
							Not proof of zero: (1) the interval is wide and contains the original <N
								k="ext_base_b"
							/>; (2) if layoffs widened racial gaps statewide, the state terms absorb part of the
							effect (they would be “bad controls”); (3) failing to reject zero is not evidence that
							the effect is zero.
						</p>
					{/snippet}
				</Part>
			</Question>
		</div>
	</Section>

	<!-- 12 ------------------------------------------------------------------ -->
	<Section id="sources" n="12" kicker="Sources, data and credits" title="Sources, data and credits">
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
				site uses for the 2008 and 2012 elections and for the second survey in section 08. This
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
					the authors’ county file (sections 02 and 03), arithmetic on reported numbers (intervals, p-values,
					percentages), our cell-by-cell comparison with the paper and the check of the printed survey
					standard errors.
				</li>
				<li><SourceTag kind="illustration" /> made-up numbers or drawings that explain an idea.</li>
			</ul>

			<h3>Credits</h3>
			<p class="small">
				{byline}. {COURSE}. Problem sets 3 and 4.
			</p>
			<p class="small">
				<b>Use of AI.</b> The website code, the data checks and a first draft of the text were prepared
				with an AI assistant (Claude, by Anthropic). The group reviewed, rewrote and checked the content,
				and is responsible for it.
			</p>
			<p class="small">
				Built with SvelteKit and D3. Typefaces: Newsreader, Public Sans and Big Shoulders Display
				(SIL Open Font Licence).
			</p>
		</div>
	</Section>
</main>

<Dock sections={SECTIONS} />
<Transcript sections={SECTIONS} />

<footer class="foot">
	<div class="col">
		<p>Gone for Good · a replication · {PUBLISHED}</p>
		<p><a href="#top">Back to top</a></p>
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
	.draftline {
		margin: 0;
		padding: 0.45rem var(--gutter);
		background: var(--amber-soft);
		color: var(--amber-deep);
		font-family: var(--f-sans);
		font-size: 0.78rem;
		font-weight: 600;
		text-align: center;
	}

	/* masthead */
	.mast {
		padding: clamp(1.6rem, 4.5vw, 3.6rem) 0 0;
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
		line-height: 0.95;
		letter-spacing: -0.032em;
		font-variation-settings: 'opsz' 72;
		max-width: 15ch;
		text-wrap: balance;
	}
	.nobr {
		white-space: nowrap;
	}
	.mast__grid {
		display: grid;
		gap: 1.6rem;
		margin-top: clamp(1.6rem, 4vw, 2.6rem);
		padding-top: 1.2rem;
		border-top: 1px solid var(--rule-strong);
	}
	@media (min-width: 900px) {
		.mast__grid {
			grid-template-columns: minmax(0, 1.7fr) minmax(0, 1fr);
			gap: 3rem;
		}
		.mast__side {
			padding-left: 1.4rem;
			border-left: 1px solid var(--rule);
		}
	}
	.mast__main {
		min-width: 0;
		max-width: 40rem;
	}
	.mast__dek {
		font-size: clamp(1.15rem, 1.02rem + 0.55vw, 1.42rem);
		line-height: 1.45;
		color: var(--ink-2);
		max-width: 40rem;
	}
	.mast__by {
		font-family: var(--f-sans);
		font-size: 0.92rem;
		font-weight: 650;
		line-height: 1.45;
	}
	.mast__meta {
		margin-top: 0.35rem;
		font-family: var(--f-sans);
		font-size: 0.86rem;
		color: var(--ink-3);
	}
	.mast__ref {
		margin-top: 0.9rem;
		font-family: var(--f-sans);
		font-size: 0.8rem;
		line-height: 1.5;
		color: var(--ink-3);
	}
	/* the three checks close the extension section, set off by a rule */
	.recap {
		margin-top: clamp(2rem, 5vw, 3.2rem);
		padding-top: 1.1rem;
		border-top: 2px solid var(--ink);
	}

	/* summary box */
	.brief {
		display: grid;
		gap: 1.2rem;
		font-family: var(--f-sans);
	}
	@media (min-width: 900px) {
		.brief {
			grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr);
		}
	}
	.brief__paper,
	.brief__ours {
		padding: clamp(1.2rem, 3vw, 2rem);
		border-radius: 10px;
		font-size: 0.97rem;
		line-height: 1.55;
	}
	.brief__paper {
		background: var(--paper-2);
		border: 1px solid var(--rule);
	}
	.brief__ours {
		background: var(--card);
		border: 1.5px solid var(--ink);
		box-shadow: var(--shadow-card);
	}
	.brief__label {
		font-size: var(--fs-label);
		font-weight: 700;
		color: var(--amber-deep);
		margin: 1.1rem 0 0.35rem;
	}
	.brief__label:first-child,
	.brief__src + .brief__label {
		margin-top: 0;
	}
	/* where each finding comes from: the paper, our PS3 replication or added for this website */
	.brief__src {
		display: flex;
		flex-wrap: wrap;
		gap: 0.35rem;
		margin-top: 0.5rem;
	}
	p.brief__src {
		margin: 0 0 0.9rem;
	}
	.brief__q {
		font-family: var(--f-serif);
		font-size: 1.28rem;
		line-height: 1.35;
	}
	.brief__list,
	.brief__checks {
		margin: 0;
		padding-left: 1.1rem;
	}
	.brief__list li + li,
	.brief__checks li + li {
		margin-top: 0.5rem;
	}
	.w {
		color: var(--c-white-ink);
	}
	.nw {
		color: var(--c-nonwhite-ink);
	}
	.brief__checks {
		list-style: none;
		padding: 0;
		counter-reset: chk;
	}
	.brief__checks li {
		counter-increment: chk;
		position: relative;
		padding-left: 2.1rem;
	}
	.brief__checks li::before {
		content: counter(chk);
		position: absolute;
		left: 0;
		top: 0.05rem;
		display: grid;
		place-items: center;
		width: 1.45rem;
		height: 1.45rem;
		border-radius: 50%;
		background: var(--ink);
		color: var(--paper);
		font: 800 0.85rem/1 var(--f-display);
	}
	.brief__score {
		margin-top: 1.3rem;
		padding-top: 0.9rem;
		border-top: 1px solid var(--rule);
		font-size: 0.84rem;
		line-height: 1.5;
		color: var(--ink-2);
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
	.limits h3,
	.sources h3 {
		font-family: var(--f-sans);
		font-size: 1.05rem;
		font-weight: 700;
		margin-bottom: 0.35rem;
	}
	.settle {
		margin-top: 0.5rem;
		font-family: var(--f-sans);
		font-size: 0.9rem;
		color: var(--ink-2);
	}

	/* questions */
	/* the question cards are wider than the reading column but share its left edge */
	.qs {
		display: grid;
		gap: 2.2rem;
		width: min(44rem, 100% - 2 * var(--gutter));
	}
	@media (min-width: 1180px) {
		.qs {
			transform: translateX(-3rem);
		}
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
	.assume td,
	.assume thead th {
		text-align: left;
	}
	/* words, not figures: ordinary (proportional) digits read better */
	.assume td {
		font-variant-numeric: lining-nums proportional-nums;
	}

	/* the article body opens with a drop cap, three lines deep */
	.lede::first-letter {
		float: left;
		margin: 0.07em 0.04em -0.05em -0.02em;
		font-family: var(--f-serif);
		font-size: 3.55em;
		font-weight: 600;
		line-height: 0.83;
		font-variation-settings: 'opsz' 72;
		color: var(--ink);
	}
	/* where the browser can size a drop cap to the lines itself, let it */
	@supports (initial-letter: 2) or (-webkit-initial-letter: 2) {
		.lede::first-letter {
			float: none;
			margin: 0 0.06em 0 0;
			font-size: 1em;
			line-height: 1;
			-webkit-initial-letter: 2;
			initial-letter: 2;
		}
	}

	/* pull quote: large serif between two rules; the top rule draws in on first view */
	.pull {
		position: relative;
		margin-block: 2.4rem;
		padding: 1.1rem 0 1.2rem;
		border-bottom: 1px solid var(--rule-strong);
	}
	.pull::before {
		content: '';
		position: absolute;
		left: 0;
		right: 0;
		top: 0;
		height: 3px;
		background: var(--amber);
		transform-origin: left;
	}
	.pull:global(.pre)::before {
		transform: scaleX(0);
	}
	.pull:global(.drawing)::before {
		transition: transform 900ms var(--ease-out);
	}
	.pull p {
		font-family: var(--f-serif);
		font-size: clamp(1.75rem, 1.2rem + 2vw, 2.6rem);
		font-weight: 500;
		line-height: 1.12;
		letter-spacing: -0.01em;
		font-variation-settings: 'opsz' 72;
		text-wrap: balance;
	}
	.assume th,
	.assume td {
		min-width: 9rem;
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
		justify-content: space-between;
		gap: 1rem;
	}
</style>
