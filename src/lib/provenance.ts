// Where a number or figure comes from, in four kinds a reader can tell apart at a glance:
//   published    printed in Baccini and Weymouth (2021)
//   replication  our group's PS3 replication (the report and its notebook, commit 2b601aa)
//   added        worked out for this website on top of the PS3 work: averages from the authors'
//                county file, arithmetic on reported numbers (intervals, p-values, percentages)
//                and our cell-by-cell comparison with the paper
//   illustration made-up numbers or drawings that explain an idea
export type Kind = 'published' | 'replication' | 'added' | 'illustration';

export const LABELS: Record<Kind, string> = {
	published: 'From the paper',
	replication: 'Our replication (PS3)',
	added: 'Added for this website',
	illustration: 'Illustration'
};

// The registry (site.json, written by pipeline/build_site_data.py) records each number's source
// in its own words; this maps every wording used there to a kind. An unknown wording fails the
// build (see `kindOf`), so a new number cannot reach the page without a label.
const BY_SOURCE: Record<string, { kind: Kind; text: string }> = {
	'published + our replication': {
		kind: 'published',
		text: 'From the paper; our replication (PS3) gives the same number'
	},
	published: { kind: 'published', text: 'From the paper' },
	group: { kind: 'replication', text: 'Our replication (PS3 notebook)' },
	'our replication': { kind: 'replication', text: 'Our replication (PS3 notebook)' },
	'our replication: county-clustered SE': {
		kind: 'replication',
		text: 'Our replication (PS3 notebook), county-clustered standard error'
	},
	'our replication (group + local check)': {
		kind: 'replication',
		text: 'Our replication (PS3 notebook), re-estimated for this website with the same result'
	},
	'descriptive (our script)': {
		kind: 'added',
		text: 'Added for this website: our average from the authors’ county file'
	},
	'our arithmetic on published values': {
		kind: 'added',
		text: 'Added for this website: our arithmetic on the paper’s numbers'
	},
	'our arithmetic on descriptive values': {
		kind: 'added',
		text: 'Added for this website: our arithmetic on the averages above'
	},
	'our arithmetic': { kind: 'added', text: 'Added for this website: our arithmetic' },
	'our arithmetic: printed SE (= non-clustered robust)': {
		kind: 'added',
		text: 'Added for this website: our arithmetic with the paper’s printed standard error'
	},
	'our arithmetic (the classmate’s, deliberately wrong)': {
		kind: 'added',
		text: 'Added for this website: the deliberately wrong calculation in question 1c'
	},
	"our arithmetic (the classmate's, deliberately wrong)": {
		kind: 'added',
		text: 'Added for this website: the deliberately wrong calculation in question 1c'
	},
	'our check': {
		kind: 'added',
		text: 'Added for this website: our cell-by-cell comparison of the PS3 notebook with the paper'
	}
};

/** The kind and a plain description of a registry source; throws on a wording not listed above. */
export function kindOf(source: string): { kind: Kind; text: string } {
	const k = BY_SOURCE[source];
	if (!k) throw new Error(`No provenance label for the source "${source}" (src/lib/provenance.ts)`);
	return k;
}
