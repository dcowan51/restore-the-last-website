// Where donations are processed. Crowded is both the giving platform and the
// bank account behind it — swap this one value if the collection link changes.
export const DONATE_URL = 'https://collect.crowded.me/collection/441fe615-80d6-49c2-a091-a2d1a9e9e4a1';

export const CONTACT_EMAIL = 'dallas@restorethelast.org';

// IRS-recognized 501(c)(3) (confirmed by Dallas, 2026-10-05). The tax line shows
// on /projects and the privacy page; the EIN joins it wherever it appears once
// it's filled in here. Leave EIN empty and the line simply omits it.
export const TAX_LINE = 'Restore the Last is a 501(c)(3) nonprofit. Gifts are tax-deductible to the extent allowed by law.';
export const EIN = '42-3445245';

// Physical mailing address. Required in the footer of every marketing email under
// CAN-SPAM, and shown on the privacy page so people have a postal route for data
// requests. Fill this in from the 501(c)(3) filing — while it's empty, the privacy
// page simply omits the postal line rather than showing a placeholder.
export const MAILING_ADDRESS = '';

// Last substantive revision to the privacy policy. Update whenever the policy changes.
export const PRIVACY_UPDATED = 'August 12, 2026';

// Kit (formerly ConvertKit) form ID for the Field Notes newsletter. Find it in Kit
// under Grow → Landing Pages & Forms → your form → Embed → HTML: the number in
// `action="https://app.kit.com/forms/1234567/subscriptions"`.
//
// Use the Restore the Last Kit account (dallas@restorethelast.org), NOT the CalmWaves
// one — Kit keeps a single subscriber list per account, so sharing would commingle
// donor data with a for-profit list and let a CalmWaves unsubscribe silently kill
// someone's donor updates.
//
// While this is empty, the signup forms fall back to Netlify Forms, so signups are
// still captured (Netlify dashboard → Forms → "newsletter") — they just won't get a
// welcome email until Kit is connected.
export const NEWSLETTER_FORM_ID = '9802535';

// Kit form ID for the El Salvador case-study download gate. Create a second Kit
// form (same account) whose incentive email delivers the PDF link, then paste its
// ID here. While this is empty, the gate falls back to Netlify Forms (dashboard →
// Forms → "case-study-download"): the visitor still gets an instant browser
// download, and every email is captured — Kit just isn't emailing them a copy yet.
export const CASE_STUDY_FORM_ID = '';

// Pickleball fundraiser (Dec 5, 2026). Players register on /pickleball, then the
// thank-you page sends them to Crowded to pay. Create the Crowded collection(s) and
// paste the links here — one link for both is fine if the collection offers both
// prices. While a link is empty, the thank-you page tells players we'll email it.
export const PICKLEBALL_TEAM_PAY_URL = 'https://collect.crowded.me/collection/da8df732-c403-4f30-9ee7-e28ee2cf68b4';
export const PICKLEBALL_SOLO_PAY_URL = 'https://collect.crowded.me/collection/da8df732-c403-4f30-9ee7-e28ee2cf68b4';

// Instagram profile. Shown in the homepage "Stay connected" band, the pickleball
// page, and the footer. Handle confirmed by Dallas 2026-12-04.
export const INSTAGRAM_HANDLE = 'restorethelast';
export const INSTAGRAM_URL = `https://www.instagram.com/${INSTAGRAM_HANDLE}/`;
