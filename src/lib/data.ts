// Typed access to the generated data. Every number on the page comes from here.
// site.json is written by pipeline/build_site_data.py; do not edit it by hand.
import site from './data/site.json';
import statesJson from './data/states.json';
import { kindOf } from './provenance.ts';

export interface Estimate {
	b: number;
	se: number;
	stars: string;
}

export interface CountySpec {
	id: string;
	table: 'T2' | 'T6';
	column: string;
	election: '2008' | '2012' | '2016';
	whose: 'all' | 'split';
	label: string;
	controls: Record<string, string>;
	nobs: { published: number; group: number };
	rows: { term: 'all' | 'white' | 'nonwhite'; published: Estimate; group: Estimate }[];
	source: { paper: string; group: string };
}

export interface FullEstimate {
	b: number;
	se: number;
	p: number;
	ci_lo: number;
	ci_hi: number;
}

export interface SurveyTerm {
	b: number;
	b_published: number;
	se_published: number;
	se_clustered: number;
	stars_published: string;
	stars_group: string;
	/** Full precision from the local rebuild: cluster = our replication, robust_dof = reproduces the printed SEs. */
	full: { cluster: FullEstimate; robust_dof: FullEstimate };
}

export interface SurveyColumn {
	column: string;
	outcome: string;
	controls: Record<string, string>;
	nobs: { published: number; group: number };
	counties: { published: number; group: number };
	interaction: SurveyTerm;
	white: SurveyTerm;
}

export interface ExtensionModel {
	model: string;
	b: number;
	se: number;
	p: number;
	lo: number;
	hi: number;
	nobs: number;
	counties: number;
}

export interface Bin {
	x: number;
	y: number;
	n: number;
	x_min: number;
	x_max: number;
}

export interface NumberEntry {
	value: number;
	display: string;
	source: string;
	locator: string;
	status: string;
	note: string;
}

export interface StateRow {
	fips: number;
	postal: string;
	name: string;
	n_counties: number;
	layoffs_all: number | null;
	layoffs_white: number | null;
	layoffs_nonwhite: number | null;
	dem_change: number | null;
	n_valid: Record<string, number>;
}

export interface StatesData {
	note: string;
	years: Record<
		string,
		{ states: StateRow[]; national: Omit<StateRow, 'fips' | 'postal' | 'name'> & { name?: string } }
	>;
}

export const county = site.county as unknown as CountySpec[];
export const survey = site.survey as unknown as SurveyColumn[];
export const extension = site.extension as unknown as ExtensionModel[];
export const deciles = site.deciles as unknown as Record<
	'all' | 'white' | 'nonwhite',
	{ n: number; bins: Bin[] }
>;
export const numbers = site.numbers as unknown as Record<string, NumberEntry>;
// every number must carry a source that src/lib/provenance.ts can label (paper, PS3 replication,
// added for this website); an unlabelled one stops the build here
for (const e of Object.values(numbers)) kindOf(e.source);

/** One printed table cell next to our replication's value (pipeline/comparison.csv). */
export interface Cell {
	t: string;
	col: string;
	row: string;
	pub: string;
	grp: string;
	same: boolean;
	detail: string;
}
export const comparison = site.comparison as unknown as Cell[];
export const states = statesJson as unknown as StatesData;

/** Display string for a registry key. Fails the build on an unknown key. */
export function n(key: string): string {
	const e = numbers[key];
	if (!e) throw new Error(`Unknown number key: ${key}`);
	return e.display;
}

export function v(key: string): number {
	const e = numbers[key];
	if (!e) throw new Error(`Unknown number key: ${key}`);
	return e.value;
}
