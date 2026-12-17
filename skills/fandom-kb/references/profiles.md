# Profiles: clean typed columns

Raw infobox values are strings like `40 / 46 / 52` or `1,200 Gold`. A profile maps them to clean typed columns:

1. `kb profile-init <wiki>` writes a draft `profile.yaml` into the wiki's KB folder (`$FANDOM_KB_DIR/<wiki>/`, default `~/.fandom-kb/<wiki>/`). It detects numeric fields and per-rank values like `40 / 46 / 52` or `70; 85; 105`.
2. Edit it: `table` names, `rename`, `type: int|number|text|list`, `split: "/"` or `";"` (→ `hp_1 … hp_6`), `drop`. Listing a template also forces a table for one used on a single page. `<this-skill-dir>/profiles/_example.yaml` shows the keys.
3. `kb build-db <wiki>`, then check the columns with `kb schema <wiki>`.
4. A good profile is reusable by everyone: suggest the user contribute it upstream as `profiles/<wiki>.yaml`. Shipped profiles in `<this-skill-dir>/profiles/` apply automatically.
