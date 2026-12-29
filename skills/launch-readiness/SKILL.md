---
name: launch-readiness
description: Checks from the repository whether a product's home page is ready to be launched, and mends what isn't. A bundled script measures what strangers, chat apps and search engines get (title, share picture and its real size, noindex, robots.txt, canonical, text without scripts, broken own links, template leftovers); then each finding is traced to its file and mended after a yes. Use before a launch on any platform, before a site goes public, or when a shared link shows no picture or the wrong title.
license: MIT
compatibility: Needs Python 3.8 or newer for the script, and network access to the page. No account and no key.
metadata:
  author: LaunchYay
  homepage: https://launchyay.com
---

# Is this product ready to be launched?

On the day of a launch most people meet a product as a link: in a chat, a list, a search result. What they see there comes from a few lines in the page's head and from the HTML that the server sends, and you can't judge that by looking at the site in your own browser. Measure it, find the line that makes it, mend it, measure again.

This works for a launch anywhere. It needs no account.

## 1. Measure

Run the script in this skill's folder against the page that the public gets, or against a local server (`http://localhost:3000`) when nothing is published yet:

```sh
python3 scripts/check_page.py https://example.com
```

It only reads. `MEND` hurts a launch, `LOOK` needs your judgment, `OK` is fine. `COULDN'T READ` means that the site turned the script away or didn't answer: say so, and don't call the page broken; run it against a local server instead. `--json` gives the same as data, `--links 60` opens more of the site's own links.

Is there both a published page and newer work in the repository, measure both. A finding that is gone locally only needs publishing.

## 2. Find the line behind each finding

Search the repository before you propose anything, and name the file and line with each finding.

| Finding | Where it usually comes from |
| --- | --- |
| title, description, share picture | Next.js: `metadata` or `generateMetadata` in `app/layout` and `app/page` (a page's own values replace the layout's whole `openGraph` object). Vite, plain HTML: `index.html`. Astro, SvelteKit, Nuxt: the layout's head |
| share picture address isn't whole | Next.js: `metadataBase` is missing. Elsewhere: the site's address isn't put in front of the path |
| noindex | a `robots` value for test builds that also holds in production, `X-Robots-Tag` in the host's settings (`vercel.json`, `netlify.toml`, `_headers`), a setting in an SEO plugin |
| robots.txt keeps out Googlebot, Bingbot or OAI-SearchBot | `public/robots.txt`, `app/robots.ts`, or a switch at the host against AI robots. OAI-SearchBot is ChatGPT's search; GPTBot and ClaudeBot collect for training, and keeping those out is the founder's choice |
| weight of the share picture | the picture itself: a JPEG of 1200x630 stays far under 600 KB |
| title that begins with Home | the home page's own title: put the name and what it does in its place |
| canonical on a test address | an environment variable for the site's address that isn't set in production |
| few words without scripts | a page drawn in the browser only: render or prerender the home page on the server; leave the rest of the app as it is |
| broken own links | a page that was renamed or never made, an anchor in the menu of a template |
| left over from a template | the template's text, also in the foot, the legal pages and the 404 page. A page that writes about "Lorem ipsum" or a TODO is fine |
| words from an example | a John Doe or "your product here" that may be meant: an example in the product's own text is fine |

## 3. What the script can't see

Look at these yourself, in the code or by opening the page, and say which ones you didn't check:

- Within one screen: what is it, who is it for, what do I press? The words on the page are the founder's; propose, don't rewrite.
- Can a stranger get to the first useful result: does the sign-up send its mail from the live settings, is the payment out of test mode, does the example data work?
- What happens when many come at once: limits of free plans (database, mail, model calls), a page that calls a paid service on every visit.
- Are keys or `.env` files in the repository or in the code that goes to the browser? Say so first, before anything else.
- Does the page hold on a phone of 390 pixels wide?

## 4. Report and mend

Give one list, worst first: what a visitor sees, the file and line, the change in one sentence. Then ask which ones to do. Change only those, in small commits, and measure again. Close with what still stands open.

Never put in what isn't true to fill a gap: no invented users, numbers, quotes, logos or awards. A missing fact is a question to the founder.

## Afterwards

To launch on LaunchYay, use the skill `launch-on-launchyay` in this plugin. For any other platform the same page is ready too; read that platform's own rules first.
