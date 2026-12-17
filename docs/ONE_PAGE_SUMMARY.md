# Global Dealership Finder: One-Page Summary

**What it is:** a Python data pipeline that reads 19 equipment manufacturers' public "Find a Dealer" websites, collects every dealership they list across the US, Canada and Mexico, cleans and links the records, and publishes them as one Excel workbook, interactive HTML dashboards and an editable Power BI report.

## Where it stands (data refreshed 11 December 2026)

| | |
|---|---|
| Manufacturers covered | **19** |
| Dealer listings | **22,446** |
| Physical locations after merging shared stores | **17,874** |
| Locations selling 2 or more tracked brands | **3,395** (19.0%) |
| Counties filled in | all but 21 rows (the manufacturers' own coordinates are wrong) |
| Automated tests | **116**, all passing |

## What is done

- **Collection:** one collector per manufacturer group. `refresh.py` refreshes a group with one command, backs up first and restores the workbook if a site blocks or fails.
- **Cleaning and linking:** offline county lookup from coordinates, state and province names standardized, and the same store listed by different brands matched into one location.
- **HTML dashboards** (`dashboards/index.html`): Channel Location Overview, Manufacturer Overlap and Channel History, in one self-contained page.
- **Power BI report** (`powerbi/DealerDashboards/DealerDashboards.pbip`): Channel Location Overview and Manufacturer Overlap pages, with 13 DAX measures. The Channel History page is empty until more snapshots exist.
- **Setup:** clone from GitHub and run `setup.bat`. `docs/HANDBOOK.md` covers every step.

## Key findings

- 35.6% of Bobcat's 2,574 locations also sell another tracked brand. Toro is the most common, at 276 locations.
- Texas has the most dealer locations (1,215), followed by Ontario (866) and Quebec (717).

## What is not done

1. **Products.** 10 manufacturers return product labels, each in its own wording. 9 return none. Mapping them to one standard list is the next big step.
2. **History.** Only two snapshots exist, one day apart. Saving a snapshot after each monthly refresh builds the trend.
3. **Missing brands.** Forklift brands (Doosan, Toyota, Crown and others) have no collector yet.
4. **Caterpillar, Kubota and John Deere** have no refresh collector. They come from the first collection.

## Next steps

1. Standardize products for the 10 brands that have labels, then find them for the other 9.
2. Refresh monthly and save a snapshot each time (`build_dashboards.py --save-snapshot`).
3. Build the Channel History page in Power BI once several snapshots exist.
4. Add collectors for the missing brands.

**Contact:** Anton Motiashov (GitHub [@motbottt](https://github.com/motbottt)), antonmotiashov@gmail.com
