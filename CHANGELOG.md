# Changelog

## 2026-12-21: Computational Multiphysics Laboratory site

Started from the unfinished MCF group site in CFD-GO/sites (branch `mcf-redesign`, ae03f70) as a standalone site with a fresh history.

- **Separate site**: one Hugo config (`hugo.yaml`) and Congo as the only theme. The TCLB and Warsaw (ZA) sites, their themes and content, and the cross-site redirects are gone.
- **Content**: the 12 group members, the 149 publications that have at least one of them as an author (78 listed on the Publications page), and six news posts.
- **Rename**: Modelling Complex Fluids (MCF) → Computational Multiphysics Laboratory (CML). The front-matter key `mcf:` is now `cml:`.
- **URLs**: `/people/`, `/publications/` and `/news/` (previously `/mcf/...`). Posts moved from `/posts/` to `/news/`.
- **People**: Ł. Łaniewski-Wołłk is listed as alumni. T. Mitchell and C. Leonardi are group leaders.
- **Citations**: group citation totals are no longer shown on the homepage or the Publications page. Per-paper counts remain.
- **Logo**: generated from the group's lattice Boltzmann simulation of a rising bubble (`tools/logo/`) instead of the AI-generated droplet.
- **Hugo**: builds on current Hugo (0.169), with Congo updated to v2.14.0.
- **Deployment**: GitHub Pages via `.github/workflows/deploy.yml`. The weekly Scopus update uses the repository's own token.
