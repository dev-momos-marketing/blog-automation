# Momos 500-article content plan: review management

500 blog article ideas built around Momos's core feature: review management. They cover every vertical except restaurants. Each idea follows one of the article formats on folk.app (1,412 articles in `https://www.folk.app/sitemap.xml`, pulled 2026-11-30).

- `momos-500-article-plan.csv`: the full list (easy to diff and import)
- `momos-500-article-plan.xlsx`: the same list with filters, plus a Summary tab

## Rules for this list

- Every article is about reviews: getting them, replying to them, flagging fake ones, and learning from them.
- No pricing articles.
- No social media articles.
- No restaurant topics.
- Topics Momos already covers are left out: the existing compare pages, Birdeye alternatives, and the glossary terms.

## Columns

Title, URL slug, format, vertical, target keyword, Momos review feature, funnel stage, priority, and the Folk article each idea is modeled on.

## Mix

| Format | Count |
| --- | --- |
| Best review tool for [vertical] (26 verticals) | 130 |
| How-to guides (Google, Yelp, Tripadvisor, Healthgrades, DealerRater, HIPAA) | 60 |
| Review response and request templates | 50 |
| Competitor vs competitor | 75 |
| AI review responses and analysis | 30 |
| Alternatives lists | 25 |
| What-is explainers | 25 |
| Strategy, metrics and benchmarks | 22 |
| Best review tools for [platform] users | 20 |
| Review statistics and trends | 20 |
| Momos vs competitor (`/compare/`) | 15 |
| Competitor product reviews | 15 |
| General best review tools lists | 13 |

To draft a post from this list, write it in `posts/` and run `npm run draft -- posts/<slug>.md --dry-run` first (see the main README).
