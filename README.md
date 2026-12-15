# Cat Global Dealers: North American Dealer Data

**In one paragraph:** this project is a set of web-scraping tools. Each tool reads
a manufacturer's public "Find a Dealer" website, collects every dealership that
manufacturer lists in the United States, Canada and Mexico, and saves its
location. All the results go into one Excel workbook,
`Dealer_Locations_core_oems_NA_expanded.xlsx`. The end goal is to power three
dashboards that show where each manufacturer's dealers are, which dealers sell
several brands, and how each dealer network changes over time. The location
data is done. The **products each dealer sells are not finished yet**. That is
the next big step.

**Data last refreshed:** 11 December 2026. The workbook has **22,446** dealer
locations across 19 manufacturers.

**If you are new to the project, read sections 1 to 5 first.** They take about
15 minutes. Section 5 walks you through your first day, step by step, starting
from the zip file you just downloaded.

---

## 1. What this project is

Manufacturers publish their dealers on "Find a Dealer" pages. These pages only
show a few dealers at a time, around a ZIP code or a point on a map. To build a
full picture of a dealer network, you would have to search thousands of times
by hand.

This project automates that. For each manufacturer there is a **collector**, a
Python script that:

1. searches the manufacturer's dealer locator over a grid of points that
   covers North America, or reads the locator's full list where one exists;
2. keeps every dealership it finds, removing duplicates;
3. saves the dealer's name, address, city, state or province, country, ZIP or
   postal code, latitude and longitude, and the products, where the locator
   shows them.

After collecting, two clean-up steps run automatically:

- **Counties** are filled in from each dealer's latitude and longitude.
- **Co-location** finds dealers listed by more than one manufacturer at the same
  address, for example a store that sells both Kubota and Bad Boy. This fills
  the "Other Manufacturers" column and the overlap sheets.

**Manufacturers collected so far (19):**

| Group | Manufacturers |
|---|---|
| Core | Caterpillar, Kubota, John Deere, Bobcat |
| Construction | Wacker Neuson, Kobelco, Hitachi, Hyundai Construction Equipment, DEVELON |
| Compact equipment | Yanmar, CASE |
| Ground maintenance | Kioti, TYM, LS Tractor, Toro, Bad Boy, Polaris, Ariens, Gravely |

Linde forklifts were collected as a separate pilot and are kept out of the main
workbook on purpose.

---

## 2. The end goal: three dashboards

The data is meant to feed three Power BI dashboards. If you have screenshots of
the examples, keep them in `docs\dashboard_examples\`.

**Power BI data and guide:** `build_powerbi_data.py` turns the main workbook
into `powerbi\Dealer_Dashboard_Data.xlsx`, a file shaped for Power BI.
`refresh.py` rebuilds it automatically. `powerbi\POWER_BI_GUIDE.md` (and
`POWER_BI_GUIDE.pdf`) walks through building Dashboard 1 step by step, with
numbers to check your result against.

### Dashboard 1: Channel Location Overview

**What it shows:** a map of dealer locations, a dealer count, and a table of
dealers with name, address and every manufacturer each one carries.

**Filters:** Location (state or province), Manufacturers, Overlap With (show
only dealers that also carry a second brand, for example Kubota dealers that
also sell Bad Boy), and Products.

| Needs | Status |
|---|---|
| Dealer name, address, latitude and longitude | Ready |
| Manufacturer and "Overlap With" | Ready: `Manufacturer` and `Other Manufacturers` columns |
| Location filter | Ready: state/province names are cleaned in the Power BI data |
| Dealer count | Ready: each physical location counted once (17,874 locations) |
| Products filter | **Partly ready:** shows each manufacturer's own product labels until products are standardized (see section 4) |
| Power BI build guide | Ready: `powerbi\POWER_BI_GUIDE.md` |

### Dashboard 2: Manufacturer Overlap

**What it shows:** a map coloured by dealership type (our brand, for example
Bobcat, against competitors), a bar chart of how many dealers each other
manufacturer shares, a "Products Available" chart, and a dealer count.

**Filters:** Manufacturers, Overlap With, Products.

| Needs | Status |
|---|---|
| Map and dealer count | Ready |
| Dealership type (our brand or competitor) | Ready to derive: one manufacturer is "ours", the rest are competitors |
| Overlap counts per manufacturer | Ready: `Other Manufacturers` column and the `Co-location Matches` sheet |
| Products Available chart and Products filter | **Not ready** |
| The example uses forklift brands (Doosan, Toyota, Crown, Raymond and others) | **Not collected yet.** Only Linde was piloted. These need new collectors. |

### Dashboard 3: Channel History

**What it shows:** a manufacturer's dealer count over time, and which states
gained or lost the most locations.

**Filters:** Manufacturer, Location.

| Needs | Status |
|---|---|
| Dealer count by manufacturer and state at one date | Ready |
| The same counts at several dates (history) | **Not started.** There are only two points so far: the first collection (9 to 10 December 2026) and the refresh (11 December 2026), saved in `archive\previous_workbooks\`. History builds up only by refreshing regularly and keeping a dated copy each time (see section 4). |

---

## 3. Where the project is now

### Done

- **Collectors for 19 manufacturers**, all writing to one main workbook.
- **A live refresh of every brand** on 11 December 2026, checked against the
  previous data. Caterpillar, Kubota and John Deere have no refresh collector
  yet and are from the first collection.
- **Counties** filled in for all but 21 rows. Those 21 have wrong coordinates
  or countries in the manufacturer's own data.
- **Co-location:** 7,967 rows list the other manufacturers sold at the same
  location. The 22,446 listings make up 17,874 physical locations, and 3,395 of
  those sell more than one of our 19 brands.
- **Power BI data** (`build_powerbi_data.py`) and a step-by-step guide for
  Dashboard 1 (`powerbi\POWER_BI_GUIDE.md`).
- **One-command refresh** (`refresh.py`). It backs up the workbook first, and
  if anything fails it puts the workbook back.
- **Easy setup** (`setup.bat`) and **108 automated tests**.

### Rows and product data per manufacturer

| Manufacturer | Dealer locations | Rows with products |
|---|---|---|
| Wacker Neuson | 3,800 | none |
| Caterpillar | 2,881 | 99% |
| Bobcat | 2,627 | 99% |
| Ariens | 2,177 | 100% |
| Toro | 1,771 | 100% |
| John Deere | 1,515 | 100% |
| Bad Boy | 1,376 | 100% |
| Polaris | 1,332 | 100% |
| Gravely | 1,229 | 100% |
| Kubota | 1,155 | 88% |
| Kioti | 546 | 100% |
| CASE | 353 | none |
| TYM | 352 | none |
| LS Tractor | 325 | none |
| Yanmar | 255 | none |
| Hyundai Construction Equipment | 216 | none |
| Hitachi | 196 | none |
| DEVELON | 186 | none |
| Kobelco | 154 | none |

### Not done yet

- **Products** (section 4, step 1). This is the main gap.
- **History** for the Channel History dashboard.
- **The dashboards themselves.** The data and guide for Dashboard 1 are ready.
  The report still has to be built in Power BI Desktop.

---

## 4. Next steps, in order

### Step 1: Products (the main open problem)

**Goal:** for every dealer and manufacturer, a list of product types that can
be compared across brands, for example *Compact Track Loader*, *Mini
Excavator*, *Zero-Turn Mower*, *UTV*, *Forklift*.

**What exists today:**

- 10 manufacturers already have a `Products` value, but it is **each
  manufacturer's own wording**. Caterpillar says "Machines; Power Generator",
  Ariens says "Lawn Mowers; Service", Bad Boy just says "Mowers". These cannot
  be compared yet.
- 9 manufacturers have **no product data**, because their locators do not
  return it: Wacker Neuson, CASE, TYM, LS Tractor, Yanmar, Hyundai CE, Hitachi,
  DEVELON and Kobelco.
- There is a start on standardizing: `config\equipment_taxonomy.json` defines
  19 standard equipment categories with aliases, and
  `normalize_dealer_products.py` maps product labels onto them. It currently
  reads an **older** workbook, `Dealer_Locations_brand_research_complete.xlsx`,
  not the main one.

**Suggested approach:**

1. Point `normalize_dealer_products.py` at the main workbook, so the 10 brands
   that have labels get standard categories. Review the `Unmatched Products`
   output and add aliases to the taxonomy.
2. For the 9 brands without products, check whether their locator has a
   product filter. Searching once per product type, then recording which
   product each dealer appears under, is the usual way to get products from a
   locator.
3. Where a locator has no product filter, use the brand's product line as a
   fallback. Kobelco and Hitachi, for example, sell excavators. Record that the
   value is inferred, not listed.
4. A label like "Machines" is too broad to map to one product. Leave those
   blank rather than guessing (see section 7).

### Step 2: Start building history

Each time you refresh, keep a dated copy of the workbook, for example in a
`history\` folder as `2027-01_Dealer_Locations.xlsx`. Monthly or quarterly is
enough. The Channel History dashboard compares those copies by manufacturer
and state. Without regular snapshots, this dashboard cannot be built.

### Step 3: Clean up state and province names

**Partly done.** The main workbook's `State/Province` column has 125 distinct
values. There should be about 96: 50 states plus DC, 13 provinces and
territories, and 32 Mexican states. The extras are spelling and abbreviation
differences between manufacturers, such as "Chambly, Qc", "Yk" and "Québec".
`build_powerbi_data.py` already cleans these for Power BI, which leaves 99
values, including Puerto Rico and "(unknown)". The main workbook still has
the raw values. Moving the same clean-up into the collectors is a possible
later improvement.

### Step 4: Add the missing manufacturers

The Manufacturer Overlap example uses forklift brands that are not collected
yet: Doosan, Mitsubishi, Cat Lift, Jungheinrich, UniCarriers, Toyota, Manitou,
Komatsu, Crown and Raymond. Each needs a new collector. The existing collectors
are good templates: `collect_na_ce_locations.py` for locators that return a
full list or a radius search, and `collect_ground_maintenance.py` for grid
searches.

### Step 5: Build the three dashboards

Use `powerbi\Dealer_Dashboard_Data.xlsx` as the Power BI data source, not the
main workbook. It already has one row per physical location plus the filter
tables. Start with `powerbi\POWER_BI_GUIDE.md` for Dashboard 1. The same tables
support Dashboard 2. Dashboard 3 needs history first (step 2).

---

## 5. Your first day (starting from the zip file)

You need a **Windows computer**, **Excel** and an **internet connection**. You
do **not** need Git or GitHub.

1. **Install Python 3.15** from https://www.python.org/downloads/. On the first
   installer screen, tick **"Add python.exe to PATH"**.
2. **Unzip the project** to a normal folder on your computer, for example
   `C:\Users\<you>\cat-global-dealers`. Do not work inside the zip, in OneDrive
   or in a synced SharePoint folder, because Excel file locks cause errors there.
3. **Double-click `setup.bat`** in that folder. It takes a few minutes and
   should end with **"Setup complete."** If it says Python was not found,
   repeat step 1 and make sure the PATH box is ticked.
4. **Open the workbook** `Dealer_Locations_core_oems_NA_expanded.xlsx` and look
   around. Section 6 explains each sheet. Close it again before running any
   script.
5. **Open PowerShell in the project folder.** In File Explorer, click the
   address bar, type `powershell` and press Enter.
6. **Try a dry run.** It changes nothing and makes no web requests:

        .\.venv\Scripts\python.exe refresh.py bobcat --dry-run

    It prints the current Bobcat row count and the steps a real refresh would take.

7. **Optional: do a real refresh** of the quickest group, about 7 minutes:

        .\.venv\Scripts\python.exe refresh.py bobcat

    Wait until it says **"Done"**. It prints the Bobcat count before and after.
    A backup of the workbook is saved in `archive\previous_workbooks\` first.

8. **Read section 4** and start on products.

If anything goes wrong, see section 10 (troubleshooting) or ask the contact in
section 11.

---

## 6. What is in the workbook

`Dealer_Locations_core_oems_NA_expanded.xlsx`:

| Sheet | What it holds |
|---|---|
| `All Dealers` | **The main table.** One row per manufacturer per dealer location. Use this for the dashboards. |
| One sheet per manufacturer, for example `Bobcat` or `Toro` | The same rows as `All Dealers`, for that manufacturer only |
| `Co-location Matches` | Pairs of listings from different manufacturers that are the same physical location |
| `Co-location Review` | Possible matches that were **not** used, kept for a person to check |
| `Co-location Method` | How co-location matching works |
| `Locator Overlap` | Nearby dealer pairs (up to 5 km apart) found while collecting. These are candidates only. |
| `County Method` | How counties were filled in |
| `NA CE Collection Notes`, `Ground Maint Collection Notes` | How each brand was collected and its known limitations |
| `Additional Manufacturer Summary`, `Additional Manufacturer Issues` | Summary and skipped records from the last Bobcat collection |

**Columns on `All Dealers`:** Manufacturer, Other Manufacturers, Dealer Name,
Address, City, County, State/Province, Country, ZIP/Postal Code, Latitude,
Longitude, Products, Match Basis. "Other Manufacturers" lists the other brands
at the same location. "Match Basis" explains why each one was matched.

---

## 7. Rules for reading the data

- A dealer listing proves that brand at that address. It does not prove other
  brands are sold there.
- Two brands at the same address means "co-located". It does not mean the same
  owner.
- A claim on a branch's web page applies to that branch. A claim by a dealer
  group applies to the group, not automatically to every branch.
- Used or rental inventory alone does not prove a dealer is authorized.
- Treat Hyundai CE, DEVELON and CASE results as best-effort. Their locators
  only return nearby dealers per search.
- This is not a verified list of every dealer. Many locators return only the
  nearest few dealers per search, so the results are the best coverage we
  could get, not a census. "Missing" means unknown, not "does not exist".

---

## 8. Setup details and other ways to get the project

### Manual setup

`setup.bat` does the same as these commands, run from PowerShell in the project
folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

The last command should print `OK`. Use `.\.venv\Scripts\python.exe` for every
command in this README. It makes sure the right packages are used.

### What the zip contains

The zip has **everything**: the code, the main workbook, the extra files that
are not on GitHub (listed below), the `archive\` backups and the full Git
history. It does not include `.venv` (`setup.bat` rebuilds it) or
`boundaries_cache\` (`fill_counties.py` downloads it again on its first run).

**Keep your own backups.** Without Git, the only history is the automatic
backup each script saves in `archive\previous_workbooks\` before it edits the
workbook. Zip up the folder now and then if you share it with others.

### GitHub (optional)

GitHub is **not needed**. It is only useful if you want to track changes or
share the project online.

- **Put the project on GitHub again:** install Git from git-scm.com, create an
  empty private repository with no README, then run from the project folder:

        git remote set-url origin https://github.com/<account>/<repo>.git
        git push -u origin main

    Only the code, docs and main workbook go up. `.gitignore` keeps the other
    files local.

- **The original repository** is `https://github.com/BCTAnton/cat-global-dealers.git`.
  It is private and may stop working after the original author leaves.
- **With GitHub, before running collectors,** run `git pull` to get the latest
  workbook. After a successful run, commit and push it:

        git add Dealer_Locations_core_oems_NA_expanded.xlsx
        git commit -m "Refresh <brand> dealers"
        git push


**Only one person should run collectors at a time.** Two people's edits to an
Excel file cannot be combined, so one version would have to be thrown away.

### Files that are in the zip but not on GitHub

| File | What it is |
|---|---|
| `Dealer_Brand_Research_Normalized.xlsx` | Product categories from the earlier product pilot |
| `Dealer_Locations_brand_research_complete.xlsx` | Brand-research evidence. Read by the product and database scripts. |
| `Cat_North_America_Locations.xls` | Cat source export. Read by `dealer_intelligence.py`. |
| `additional_manufacturer_pilot_output\Additional_Manufacturer_Locator_Pilot.xlsx` | Linde/Toro pilot results |
| `dealer_intelligence_pilot_final\` | Pilot dealer database (`dealer_intelligence.sqlite`, tables in `schema.sql`) and its data-quality report |

### Folders

| Folder | Contents |
|---|---|
| `config\` | Settings in JSON: equipment categories, manufacturer list, locator notes |
| `tests\` | Automated tests (108 at the time of writing) |
| `docs\` | `REFERENCE.md`, the detailed notes on every script |
| `powerbi\` | The Power BI data file, the Power BI guide, and your `.pbix` report once you build it |
| `*_output\` | Results from each collector run (CSV files, logs) |
| `boundaries_cache\` | Map boundary files for the county lookup, downloaded on the first `fill_counties.py` run |
| `archive\previous_workbooks\` | The backup each script saves before it edits the workbook, and older workbooks |

---

## 9. Common tasks

**Before any command that edits a workbook, close that workbook in Excel.**
The scripts stop with an error if Excel has it open.

**How to run a command:** open the project folder in File Explorer, click the
address bar, type `powershell` and press Enter. Paste the command and press Enter.

### How the pieces fit together

```
 Step 1: Collect            Step 2: Fill gaps        Step 3: Link & clean          Step 4: Analyze
 -------------------        ----------------         --------------------          ---------------
 collect_*.py        -->    fill_counties.py   -->   match_colocated_dealers.py -->  dealer_intelligence.py
 (one per brand group)      (blank counties)         normalize_dealer_products.py   (database + CSVs)
        |                                                    |
        v                                                    v
 Dealer_Locations_core_oems_NA_expanded.xlsx         Dealer_Brand_Research_Normalized.xlsx
```

`refresh.py` runs a group's collector and then steps 2 and 3 for you.

### Update the dealer data (refresh a group of brands)

| Brands | Command |
|---|---|
| Kioti, TYM, LS Tractor, Toro, Bad Boy, Polaris, Ariens, Gravely | `.\.venv\Scripts\python.exe refresh.py ground-maintenance` |
| Wacker Neuson, Kobelco, Hitachi, Hyundai CE, DEVELON | `.\.venv\Scripts\python.exe refresh.py construction` |
| Yanmar and CASE | `.\.venv\Scripts\python.exe refresh.py yanmar-case` |
| Bobcat | `.\.venv\Scripts\python.exe refresh.py bobcat` |

What `refresh.py` does:

1. Saves a backup of the workbook in `archive\previous_workbooks\`.
2. Collects the group's dealers from the manufacturers' websites.
3. Replaces the group's old rows and sheets with the new ones. Other brands are
   not touched.
4. Fills in counties and redoes the co-location columns.
5. Rebuilds the Power BI data file, `powerbi\Dealer_Dashboard_Data.xlsx`.
6. Prints the row count for each brand, before and after.

If collection fails part-way, or a brand comes back with less than half its
previous dealers (usually a blocked website, not real closures), the workbook is
put back exactly as it was.

Tips:

- **Try `--dry-run` first.** It shows the steps and current row counts, and
  changes nothing.
- **Leave the window open until it says "Done".** On 11 December 2026 the
  groups took about 4 minutes (construction), 5 minutes (yanmar-case),
  7 minutes (bobcat) and 35 minutes (ground-maintenance).
- **After a refresh,** update the "Data last refreshed" line at the top of this
  README, and save a dated copy of the workbook for history (section 4, step 2).
- Ground maintenance only: `--brands Toro Kioti` re-collects just those brands.
  The others are re-added from their last saved results.
- `yanmar-case` briefly opens a **Microsoft Edge** window for Yanmar. Leave it
  alone and it closes by itself. If Edge can't be used, the collector reuses the
  saved Yanmar data and says so. Add `--no-live-yanmar` to skip the browser on
  purpose.
- Caterpillar, Kubota and John Deere have no refresh collector yet.
- **Linde** is kept out of the main workbook. For a separate Linde file, run
  `.\.venv\Scripts\python.exe .\collect_linde_toro_locations.py --skip-toro --output-dir .\my_linde_run`.

### Fill in missing counties

```powershell
.\.venv\Scripts\python.exe .\fill_counties.py --dry-run   # preview, writes nothing
.\.venv\Scripts\python.exe .\fill_counties.py             # back up, then write
```

Counties are worked out offline from each dealer's latitude and longitude.
Existing counties are never overwritten.

### Find dealers that sell more than one brand

```powershell
.\.venv\Scripts\python.exe .\match_colocated_dealers.py --dry-run   # report only
.\.venv\Scripts\python.exe .\match_colocated_dealers.py             # back up and write
```

### Standardize product names

```powershell
.\.venv\Scripts\python.exe .\normalize_dealer_products.py              # first run
.\.venv\Scripts\python.exe .\normalize_dealer_products.py --overwrite   # rebuild
```

Labels it cannot map with confidence stay blank and are listed in the
`Unmatched Products` sheet for a person to review. It currently reads the older
brand-research workbook (section 4, step 1).

### Rebuild the Power BI data file

```powershell
.\.venv\Scripts\python.exe .\build_powerbi_data.py
```

It writes `powerbi\Dealer_Dashboard_Data.xlsx` from the main workbook.
`refresh.py` does this automatically. Afterwards, click **Refresh** in Power BI.
See `powerbi\POWER_BI_GUIDE.md`.

### Rebuild the pilot dealer database

```powershell
.\.venv\Scripts\python.exe .\dealer_intelligence.py --output-dir .\my_new_output
```

---

## 10. Troubleshooting

| Problem | Likely cause and fix |
|---|---|
| `setup.bat` says Python was not found | Install Python 3.15 from python.org with "Add python.exe to PATH" ticked, then run `setup.bat` again. |
| Script says the workbook is open, or "Cannot write ... Close it in Excel" | Excel has the file open. Close it and re-run. |
| `ModuleNotFoundError` | You used plain `python`. Use `.\.venv\Scripts\python.exe`, or run `setup.bat` again. |
| Searches fail with "certificate verify failed" or "unable to get local issuer certificate" | The company network inspects HTTPS traffic with its own certificate. The collectors download through Windows' `curl.exe`, which trusts the Windows certificate store, so this should not happen. If it does, run the refresh from a different network. Do not turn certificate checks off. |
| A locator returns HTTP 403 or times out | The manufacturer or the network may block it. Check `*_output\collection_issues.csv` and the relevant `*_log.txt`. Re-run later or from another network. |
| `refresh.py` says "Too few dealers came back" | The website blocked or failed the searches. The workbook was restored. Try again later or from another network. |
| Yanmar says "live refresh failed" and uses saved data | The collector drives Microsoft Edge. Check that Edge opens normally, and do not close the Edge window it opens. |
| `git pull` or `git push` reports a conflict on the workbook | Someone else changed it at the same time. Agree which version to keep. Do not force-push. |
| A file name starts with `~$` | Excel's temporary lock file. Ignore it. It disappears when Excel closes. |

**If you break the workbook:** close Excel, then copy the newest backup from
`archive\previous_workbooks\` over `Dealer_Locations_core_oems_NA_expanded.xlsx`.
With Git, `git restore Dealer_Locations_core_oems_NA_expanded.xlsx` also works.

---

## 11. Questions and contact

Anton Motiashov: antonmotiashov@gmail.com

---

## 12. Known gaps

- Products are incomplete and not standardized (section 4, step 1).
- No history yet for the Channel History dashboard (section 4, step 2).
- State/province names are cleaned only in the Power BI data, not in the main workbook (section 4, step 3).
- Forklift brands in the Manufacturer Overlap example are not collected (section 4, step 4).
- Caterpillar, Kubota and John Deere have no refresh collector yet.
- Independent accuracy of the dealer data has not been measured. Review a
  sample of dealers before quoting coverage numbers.
- Older, unused workbooks (`data.xlsx`, `Dealer_Data_Normalized*.xlsx`, the
  pre-merge locator workbooks and a copy of the main workbook with Linde) are
  in `archive\previous_workbooks\` in the zip.
- Follow each manufacturer's website terms and keep request rates low.
