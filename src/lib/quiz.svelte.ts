// Which exam-question parts the reader has finished. Kept only in this browser
// (localStorage); nothing is sent anywhere.
const KEY = 'gone-for-good:questions:v1';

export const PARTS = ['1a', '1b', '1c', '2a', '2b', '2c', '3a', '3b', '3c'] as const;

export const quiz = $state<{ done: Record<string, boolean>; round: number }>({
	done: {},
	round: 0
});

function save() {
	try {
		localStorage.setItem(KEY, JSON.stringify(quiz.done));
	} catch {
		// private mode or storage disabled: progress simply is not kept
	}
}

export function loadQuiz() {
	try {
		const raw = localStorage.getItem(KEY);
		if (raw) quiz.done = JSON.parse(raw);
	} catch {
		quiz.done = {};
	}
}

export function setDone(id: string, on: boolean) {
	quiz.done[id] = on;
	save();
}

/** Clears progress and tells the answer widgets to empty themselves. */
export function resetQuiz() {
	quiz.done = {};
	quiz.round += 1;
	save();
}

/** Reads a typed number: accepts −, –, a comma as decimal mark and spaces. */
export function parseNumber(text: string): number | null {
	const t = text.trim().replace(/[−–—]/g, '-').replace(/\s/g, '').replace(',', '.');
	if (!/^[-+]?(\d+\.?\d*|\.\d+)$/.test(t)) return null;
	return Number(t);
}
