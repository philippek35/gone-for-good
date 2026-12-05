// Things the group decides. Change here, not in the page.

/** Shows a Draft badge in the top bar. Off for the final version. */
export const DRAFT = false;

/** Byline. Set USE_TEAM_NAME to true to show TEAM_NAME instead of the names. */
export const USE_TEAM_NAME = false;
export const TEAM_NAME = 'Empirical Methods replication team';
export const AUTHORS = [
	'William Giovanni Pigato',
	'Simon te Biesebeek',
	'Tjark Beier',
	'Philippe John Kucera'
];
/** Each author's LinkedIn page; the byline links the names to them. */
export const PROFILES: Record<string, string> = {
	'William Giovanni Pigato': 'https://www.linkedin.com/in/william-pigato/',
	'Simon te Biesebeek': 'https://www.linkedin.com/in/simon-te-biesebeek-b69918309/',
	'Tjark Beier': 'https://www.linkedin.com/in/tjarkbeier/',
	'Philippe John Kucera': 'https://www.linkedin.com/in/philippe-kucera/'
};

export const COURSE = 'Empirical Methods, University of Zurich, autumn 2026';
export const PUBLISHED = 'December 2026';

export const LINKS = {
	paper: 'https://doi.org/10.1017/S0003055421000022',
	paperPdf: 'https://www.stephenweymouth.com/files/Baccini_Weymouth_APSR_May2021.pdf',
	dataverse: 'https://doi.org/10.7910/DVN/UW8G4Y',
	groupRepo: 'https://github.com/GorillaTj/Empirical-Methods-Problem-Set-03',
	groupCommit:
		'https://github.com/GorillaTj/Empirical-Methods-Problem-Set-03/tree/2b601aa45014d21a8bc8ba6e5c69c0c1bbe5a33f',
	/** This website's own repository (public, created 3 Dec 2026). */
	siteRepo: 'https://github.com/philippek35/gone-for-good',
	/** The published site, with a trailing slash. Link previews need absolute addresses. */
	site: 'https://philippek35.github.io/gone-for-good/'
};
