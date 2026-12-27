import { getCollection } from 'astro:content';

/** Newest first; undated entries last, by title. */
export async function getResources() {
	const resources = await getCollection('resources');
	return resources.sort(
		(a, b) =>
			(b.data.date ?? '').localeCompare(a.data.date ?? '') ||
			a.data.title.localeCompare(b.data.title),
	);
}

/** Formats `2026` as is and `2026-12` as `Dec 2026`. */
export function formatDate(date: string) {
	if (date.length === 4) return date;
	return new Date(`${date}-01T00:00:00Z`).toLocaleDateString('en-US', {
		month: 'short',
		year: 'numeric',
		timeZone: 'UTC',
	});
}
