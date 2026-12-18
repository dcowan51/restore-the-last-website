import { getCollection } from 'astro:content';

// Every published event, newest first, in the flat shape the pages expect.
// Drafts are dropped here, so a drafted event appears nowhere on the site.
export async function getEvents() {
  const entries = await getCollection('events');
  return entries
    .map((entry) => ({ slug: entry.id.replace(/\.json$/, ''), ...entry.data }))
    .filter((e) => !e.draft)
    .sort((a, b) => b.date.getTime() - a.date.getTime());
}

// Dates are stored as plain days, so format in UTC to keep them from slipping
// back a day in Arizona.
export const formatEventDate = (d) =>
  d.toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' });
