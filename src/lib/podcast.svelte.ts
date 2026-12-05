// The audio companion: one shared player for the masthead band, the docked bar and the
// "hear this part" buttons in the sections. Data from podcast/build_audio.py (podcast.json).
import { asset } from '$app/paths';
import raw from '#lib/data/podcast.json';
import { sound } from '#lib/sound.svelte.ts';
import { AUTHORS } from '#lib/config.ts';

export type Chapter = { title: string; anchor: string | null; start: number | null };
export type Turn = { who: 'Host' | 'Analyst'; chapter: number; start: number | null; text: string };
export type Podcast = {
	test: boolean;
	voices: { host: string; analyst: string };
	parts: { recorded: number; total: number };
	planned_minutes: number;
	audio: { src: string; duration: number; bytes: number } | null;
	peaks: number[];
	chapters: Chapter[];
	turns: Turn[];
};

// Short version: two chapters talk about parts that moved to the replication notes page.
// "How stable the county result is" points to the county results, which sum it up;
// "From places to people" has no section on the main page.
const MOVED: Record<string, string | null> = { robustness: 'counties', who: null };
const data = raw as Podcast;
export const pod: Podcast = {
	...data,
	chapters: data.chapters.map((c) =>
		c.anchor !== null && c.anchor in MOVED ? { ...c, anchor: MOVED[c.anchor] } : c
	)
};
export const duration = pod.audio?.duration ?? 0;
export const RATES = [1, 1.25, 1.5, 0.75];

export const player = $state({
	playing: false,
	started: false, // has been played at least once: the docked bar may show
	closed: false, // the reader closed the docked bar
	open: false, // chapters and transcript shown
	inView: true, // the masthead player is on screen (the docked bar is not needed)
	t: 0,
	rate: 1,
	waiting: false
});

let el: HTMLAudioElement | null = null;
let frame = 0;

/** End of chapter i (start of the next recorded chapter, or the end of the audio). */
export function chapterEnd(i: number): number {
	for (let j = i + 1; j < pod.chapters.length; j++) {
		const s = pod.chapters[j].start;
		if (s !== null) return s;
	}
	return duration;
}

export function chapterAt(t: number): number {
	let k = 0;
	pod.chapters.forEach((c, i) => {
		if (c.start !== null && c.start <= t + 0.05) k = i;
	});
	return k;
}

export function turnAt(t: number): number {
	let k = 0;
	pod.turns.forEach((u, i) => {
		if (u.start !== null && u.start <= t + 0.05) k = i;
	});
	return k;
}

export function clock(s: number): string {
	const v = Math.max(0, Math.round(s));
	return `${Math.floor(v / 60)}:${String(v % 60).padStart(2, '0')}`;
}

/** Where the audio is, at most the file's measured length: browsers count the MP3 encoder's
 * padding too, which would show 10:04 played of 10:03. */
function at(a: HTMLAudioElement): number {
	return Math.min(a.currentTime, duration);
}

function loop() {
	frame = 0;
	if (!el) return;
	player.t = at(el);
	if (!el.paused) frame = requestAnimationFrame(loop);
}

function media() {
	if (!el) return null;
	return el;
}

function audio(): HTMLAudioElement | null {
	if (!pod.audio || typeof window === 'undefined') return null;
	if (el) return el;
	el = new Audio();
	el.preload = 'none';
	// the file exists only once a part is recorded, so the static-file type cannot list it
	el.src = asset(pod.audio.src as Parameters<typeof asset>[0]);
	el.playbackRate = player.rate;
	el.addEventListener('play', () => {
		player.playing = true;
		player.started = true;
		sound.hush = true;
		if (!frame) frame = requestAnimationFrame(loop);
	});
	el.addEventListener('pause', () => {
		player.playing = false;
		sound.hush = false;
		player.t = at(el!);
	});
	el.addEventListener('waiting', () => (player.waiting = true));
	el.addEventListener('playing', () => (player.waiting = false));
	el.addEventListener('canplay', () => (player.waiting = false));
	el.addEventListener('seeked', () => (player.t = at(el!)));
	// a few times a second even when animation frames stop (tab in the background, screen off)
	el.addEventListener('timeupdate', () => {
		if (!frame) player.t = at(el!);
	});
	el.addEventListener('ended', () => {
		player.playing = false;
		sound.hush = false;
		player.t = duration;
	});
	session();
	return el;
}

/** Lock-screen and headset controls on phones and desktops that offer them. */
function session() {
	if (!('mediaSession' in navigator)) return;
	const ms = navigator.mediaSession;
	try {
		ms.metadata = new MediaMetadata({
			title: 'Factory layoffs and the white vote, re-examined: audio companion',
			artist: AUTHORS.join(', ')
		});
		ms.setActionHandler('play', () => void media()?.play());
		ms.setActionHandler('pause', () => media()?.pause());
		ms.setActionHandler('seekbackward', () => seek(player.t - 10));
		ms.setActionHandler('seekforward', () => seek(player.t + 10));
		ms.setActionHandler('seekto', (d) => seek(d.seekTime ?? player.t));
		ms.setActionHandler('previoustrack', () => step(-1));
		ms.setActionHandler('nexttrack', () => step(1));
	} catch {
		// an action this browser does not know: the others still work
	}
}

export function toggle() {
	const a = audio();
	if (!a) return;
	if (a.paused) {
		if (a.ended || player.t >= duration - 0.2) a.currentTime = 0;
		player.closed = false;
		void a.play().catch(() => (player.playing = false));
	} else a.pause();
}

export function pause() {
	el?.pause();
}

export function seek(t: number, andPlay = false) {
	const a = audio();
	if (!a) return;
	const v = Math.min(Math.max(0, t), duration);
	a.currentTime = v;
	player.t = v;
	if (andPlay && a.paused) {
		player.closed = false;
		void a.play().catch(() => (player.playing = false));
	}
}

/** Jump to the previous or next recorded chapter. */
export function step(dir: -1 | 1) {
	const now = chapterAt(player.t);
	const starts = pod.chapters.map((c) => c.start).filter((s): s is number => s !== null);
	if (dir < 0) {
		const here = pod.chapters[now].start ?? 0;
		// a few seconds into a chapter, "back" means its start, as on a CD player
		const prev = player.t - here > 3 ? here : [...starts].reverse().find((s) => s < here - 0.05);
		seek(prev ?? 0);
	} else {
		const next = starts.find((s) => s > player.t + 0.05);
		if (next !== undefined) seek(next);
	}
}

export function playChapter(i: number) {
	const s = pod.chapters[i]?.start;
	if (s === null || s === undefined) return;
	seek(s, true);
}

export function setRate(r: number) {
	player.rate = r;
	if (el) el.playbackRate = r;
}

export function stop() {
	el?.pause();
	player.closed = true;
}
