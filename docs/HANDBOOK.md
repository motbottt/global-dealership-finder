# Project Handbook: Global Dealership Finder

This is the operating manual: setup, the workbook, every script and
troubleshooting. For a short overview of the project, see the
[README](../README.md).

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
15 minutes. Section 5 walks you through your first day, step by step: getting
the project from GitHub, setting it up and running your first command.
Section 9 explains how to collect updated dealer data and share it.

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

**Power BI data and report:** `build_powerbi_data.py` turns the main workbook
into `powerbi\Dealer_Dashboard_Data.xlsx`, a file shaped for Power BI.
`refresh.py` rebuilds it automatically. The Power BI report in
`powerbi\DealerDashboards\` reads that file (section 9, "Open the Power BI
report"). The same three dashboards also exist as an HTML page,
`dashboards\index.html`.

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
| Power BI page | Done: in `powerbi\DealerDashboards\` |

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
| The same counts at several dates (history) | **Started.** `dashboards\data\snapshot_counts.csv` holds listings per manufacturer and state for two snapshots: the first collection (10 December 2026) and the refresh (11 December 2026). History builds up by saving a snapshot after each refresh (section 4, step 2). |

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
- **Power BI data** (`build_powerbi_data.py`) and an editable **Power BI
  report** (`powerbi\DealerDashboards\`) with the Channel Location Overview and
  Manufacturer Overlap pages.
- **One-command refresh** (`refresh.py`). It backs up the workbook first, and
  if anything fails it puts the workbook back.
- **Interactive HTML dashboards** (`build_dashboards.py`) for all three
  dashboards in `dashboards\index.html`, with screenshots in `docs\images\`.
- **Easy setup** (`setup.bat`) and **116 automated tests**.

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
- **History** for the Channel History dashboard. Two snapshots exist, one day
  apart, so the trend is not meaningful yet.
- **The Channel History page in Power BI.** The Power BI report
  (`powerbi\DealerDashboards\`) has the Channel Location Overview and
  Manufacturer Overlap pages. The Channel History page is empty on purpose
  until more snapshots exist. The model already loads the snapshot table and
  has its measures (First Snapshot Listings, Latest Snapshot Listings, Listing
  Change).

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

After each refresh, save a snapshot of the counts. Monthly or quarterly is
enough:

    .\.venv\Scripts\python.exe build_dashboards.py --save-snapshot 2027-01-15 --label "January refresh"

This adds the workbook's listings per manufacturer and state to
`dashboards\data\snapshot_counts.csv`, which is on GitHub, and rebuilds the
dashboards. Running it again for the same date replaces that date's counts.
The Channel History dashboard compares any two saved snapshots.

Every pushed version of the main workbook is also kept in the GitHub history,
so a full older workbook can be recovered from there if needed.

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

### Step 5: Finish the Power BI report

The Power BI report is in `powerbi\DealerDashboards\` (section 9, "Open the
Power BI report"). Channel Location Overview and Manufacturer Overlap are
built. Channel History is an empty page. Once monthly snapshots exist, build it
from the `SnapshotCounts` table and its measures, for example a bar chart of
`Listing Change` by `manufacturer` and another by `state`.

---

## 5. Your first day (getting the project from GitHub)

You need a **Windows computer**, **Excel**, an **internet connection** and a
**GitHub account** (free, at https://github.com/signup).

The project lives in the GitHub repository
`https://github.com/motbottt/global-dealership-finder`. GitHub keeps one
shared copy of the code and the main workbook. Everyone downloads it from
there and uploads their changes back to it, so nobody has to send zip files.

1. **Get access.** If the repository is private, send your GitHub username to
   the owner, `motbottt` (section 11).
   They add you under the repository's **Settings > Collaborators**. GitHub
   then emails you an invitation. Open it and click **Accept**. Until you
   accept, the repository looks like it does not exist.

2. **Install Python 3.15** from https://www.python.org/downloads/. On the first
   installer screen, tick **"Add python.exe to PATH"**.

3. **Install Git.** Open PowerShell (Start menu, type `powershell`) and run:

        winget install --id Git.Git -e

    Or download it from https://git-scm.com/download/win and accept the
    default options. **Close PowerShell and open it again** afterwards, then
    check it worked:

        git --version

    It should print a version number such as `git version 2.47.1`.

4. **Tell Git your name and email.** Git stamps them on every change you
   upload. Use the email of your GitHub account:

        git config --global user.name "Your Name"
        git config --global user.email "you@example.com"

5. **Download the project** into a normal folder on your computer. These
   commands put it in `C:\Users\<you>\global-dealership-finder`:

        cd $env:USERPROFILE
        git clone https://github.com/motbottt/global-dealership-finder.git
        cd global-dealership-finder

    The first time, a window asks you to sign in to GitHub. Choose **Sign in
    with your browser** and approve it. Do not clone into OneDrive or a synced
    SharePoint folder, because Excel file locks cause errors there.

6. **Run the setup.** In the same PowerShell window:

        .\setup.bat

    Or double-click `setup.bat` in File Explorer. It takes a few minutes and
    should end with **"Setup complete."** If it says Python was not found,
    repeat step 2 and make sure the PATH box is ticked.

7. **Open the workbook** `Dealer_Locations_core_oems_NA_expanded.xlsx` and look
   around. Section 6 explains each sheet. **Close it again** before running any
   script.

8. **Try a dry run.** It changes nothing and makes no web requests:

        .\.venv\Scripts\python.exe refresh.py bobcat --dry-run

    It prints the current Bobcat row count and the steps a real refresh would
    take.

9. **Read section 9** to learn how to collect updated dealer data, then
   **section 4** to start on products.

**Next time you open PowerShell,** go back to the project folder first:

    cd $env:USERPROFILE\global-dealership-finder

A shortcut: open the folder in File Explorer, click the address bar, type
`powershell` and press Enter.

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
command in this handbook. It makes sure the right packages are used.

**Run `setup.bat` again** whenever `git pull` changes `requirements.txt`. It
reuses the existing `.venv` and only installs what is new. If `.venv` seems
broken, delete it (`Remove-Item .venv -Recurse -Force`) and run `setup.bat`
again.

### What is on GitHub and what is not

**On GitHub:** all the code, `setup.bat`, `requirements.txt`, the tests, the
docs, the settings in `config\`, the main workbook
`Dealer_Locations_core_oems_NA_expanded.xlsx` and the Power BI data file
`powerbi\Dealer_Dashboard_Data.xlsx`.

**Not on GitHub,** on purpose (see `.gitignore`): `.venv\` (`setup.bat` builds
it), `boundaries_cache\` (`fill_counties.py` downloads it), every other
workbook, CSV files, logs, `*_output\` run folders, `archive\` backups and
checkpoint files. These stay on the computer that made them. You do not need
them to refresh dealers or build the dashboards.

**Git is your backup.** Every pushed change is kept on GitHub, so you can
always go back to an older version of the workbook. Each script also saves a
local backup in `archive\previous_workbooks\` before it edits the workbook.

**The repository** belongs to the GitHub account `motbottt`. Only the owner
can add collaborators. `git remote -v` shows which address your copy uses.

**To move the project to a new repository,** create an empty private
repository on GitHub with no README, then run from the project folder:

    git remote set-url origin https://github.com/<account>/<repo>.git
    git push -u origin main

### Files that are not on GitHub

These are on the original author's computer. Ask Anton Motiashov (section 11)
if you need them. They can be shared through SharePoint or Teams.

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
| `tests\` | Automated tests (116 at the time of writing) |
| `docs\` | This handbook, `REFERENCE.md` (the detailed notes on every script) and `images\` (dashboard screenshots) |
| `dashboards\` | `index.html` (the HTML dashboards), `template.html` (its layout and code) and `data\snapshot_counts.csv` (history snapshots) |
| `powerbi\` | The Power BI data file, the Power BI report (`DealerDashboards\`) and the Power BI guide |
| `*_output\` | Results from each collector run (CSV files, logs) |
| `boundaries_cache\` | Map boundary files for the county lookup, downloaded on the first `fill_counties.py` run |
| `archive\previous_workbooks\` | The backup each script saves before it edits the workbook, and older workbooks |

---

## 9. Common tasks

**Before any command that edits a workbook, close that workbook in Excel.**
The scripts stop with an error if Excel has it open.

**How to run a command:** open the project folder in File Explorer, click the
address bar, type `powershell` and press Enter. Paste the command and press Enter.

### The update routine: collect new dealers and share them

Follow these steps every time you update the dealer data. Each one is
explained below.

**Before you start:** tell the rest of the team you are about to run a
refresh, and make sure nobody else is. **Only one person should change the
workbook at a time.** Git cannot merge two people's edits to an Excel file,
so one person's work would have to be thrown away.

1. **Close the workbook in Excel.** The scripts stop with an error if it is
   open.

2. **Get the latest version from GitHub:**

        git pull

    It should say `Already up to date` or list the files it updated. If
    `requirements.txt` was among them, run `.\setup.bat` again.

3. **Preview the refresh.** This changes nothing:

        .\.venv\Scripts\python.exe refresh.py bobcat --dry-run

    Replace `bobcat` with the group you want: `bobcat`, `construction`,
    `yanmar-case` or `ground-maintenance`. The table under "Update the dealer
    data" below lists the brands in each group.

4. **Run the refresh:**

        .\.venv\Scripts\python.exe refresh.py bobcat

    Leave the window open until it says **"Done"**. It prints each brand's
    dealer count before and after. If something failed, the workbook is put
    back as it was, and you can stop here.

5. **Check the result.** Open the workbook, look at the refreshed brand's
   sheet, then close Excel again. A small change in counts is normal. A big
   drop usually means the website blocked the searches, not that dealers
   closed.

6. **Rebuild the dashboards and update the dates.** Save a history snapshot
   with today's date and rebuild the dashboards and their screenshots:

        .\.venv\Scripts\python.exe build_dashboards.py --save-snapshot 2027-01-15 --label "Bobcat refresh" --screenshots

    Then update the "Data last refreshed" line at the top of this handbook and
    the "Data as of" line in `README.md`, and the dealer totals if they changed.

7. **Upload your changes to GitHub:**

        git status
        git add Dealer_Locations_core_oems_NA_expanded.xlsx powerbi/Dealer_Dashboard_Data.xlsx dashboards docs/images README.md docs/HANDBOOK.md
        git commit -m "Refresh bobcat dealers"
        git push

    `git status` lists what changed. Only add the files listed above, unless
    you also changed code on purpose. Run files, logs and backups are ignored
    by Git automatically.

8. **Tell the team you are done,** so they can run `git pull` and get the
   new data.

**To refresh everything,** run steps 3 and 4 once for each group, then do
steps 5 to 8 once at the end. All four groups take about 50 minutes.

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
  handbook and in `README.md`, and save a dated copy of the workbook for history (section 4, step 2).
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

### Open the Power BI report

The report is a **Power BI Project**: `powerbi\DealerDashboards\DealerDashboards.pbip`.
It works like a `.pbix`, but it is saved as text files, so Git can track
every change to pages, visuals and measures.

1. Double-click `DealerDashboards.pbip`. It opens in Power BI Desktop.
2. **First time only:** if your project folder is not
   `C:\Users\amotiashov\cat-global-dealers`, go to **Home** > **Transform data** >
   **Edit parameters** and set **ProjectFolder** to your project folder (the
   folder that contains `README.md`), then click **Apply changes**.
3. Click **Refresh** on the Home ribbon. The data is not stored in Git, so a
   fresh copy needs one refresh to load it.
4. Edit as usual and save with **Ctrl+S**. Commit the changed files under
   `powerbi\DealerDashboards\`. Power BI's own cache and local settings
   (`.pbi\cache.abf`, `.pbi\localSettings.json`) are ignored by Git.

**Pages:** Channel Location Overview (map, four slicers, KPI cards, locations by
manufacturer, dealer table) and Manufacturer Overlap (Bobcat KPIs, map coloured
by dealership type, competitors at Bobcat locations, brand-by-brand overlap
matrix). Channel History is empty for now.

**Measures** (on the `Locations` and `SnapshotCounts` tables): Dealer Count,
Manufacturer Listings, Multi-brand Locations, Multi-brand %, States Covered,
Bobcat Locations, Bobcat Shared Locations, Bobcat Shared %, Bobcat Locations
Selling Brand, Snapshot Listings, First Snapshot Listings, Latest Snapshot
Listings and Listing Change.

**After a data refresh** (`refresh.py`), open the report and click **Refresh**
to load the new numbers.

**Check that it works.** On the Channel Location Overview page, set the
slicers and compare the Dealer Count card with these numbers from the
11 December 2026 data. After a new refresh, the numbers change a little.

| Slicers | Dealer Count should be |
|---|---|
| Nothing selected | 17,874 |
| Manufacturers = Kubota | 1,154 |
| Manufacturers = Kubota, Overlap With = Bad Boy | 43 |
| Manufacturers = Kubota, Overlap With = Bad Boy, Location = Indiana | 6 |
| Manufacturers = Bobcat | 2,574 |
| Manufacturers = Bobcat, Overlap With = Toro | 276 |

If the numbers are higher, check in **Model view** that the three
relationships from `Locations` have **Cross filter direction: Both**.

**If the map is blank or missing:** go to **File** > **Options and settings** >
**Options** > **Global** > **Security**, tick **Use Map and Filled Map visuals**
and **Use Azure Map visual**, then restart Power BI. If those options are
greyed out, your IT admin has turned maps off.

To get a single `.pbix` file to send someone, use **File** > **Save as** and
choose the `.pbix` type.

### Rebuild the Power BI data file

```powershell
.\.venv\Scripts\python.exe .\build_powerbi_data.py
```

It writes `powerbi\Dealer_Dashboard_Data.xlsx` from the main workbook.
`refresh.py` does this automatically. Afterwards, click **Refresh** in Power BI.

### Rebuild the HTML dashboards

```powershell
.\.venv\Scripts\python.exe .\build_dashboards.py                 # rebuild dashboards\index.html
.\.venv\Scripts\python.exe .\build_dashboards.py --screenshots   # also update docs\images\*.png
.\.venv\Scripts\python.exe .\build_dashboards.py --save-snapshot 2027-01-15 --label "January refresh"
```

It reads `powerbi\Dealer_Dashboard_Data.xlsx` and
`dashboards\data\snapshot_counts.csv` and writes one page,
`dashboards\index.html`, with three tabs: Channel Location Overview,
Manufacturer Overlap and Channel History. The page is self-contained, because
the data and the chart library are inside it. Double-click it to open it in any
browser, even offline. It is about 6 MB.

- `refresh.py` does **not** rebuild the dashboards. Run this after a refresh,
  with `--save-snapshot` if you want the refresh in the history.
- `--screenshots` uses Microsoft Edge (through Playwright) to save one PNG per
  tab for the README.
- To change the layout, colours or charts, edit `dashboards\template.html` and
  rebuild. Do not edit `index.html` directly, because it is overwritten.
- GitHub shows `.html` files as source code. To view the page, download it, or
  publish the repository with GitHub Pages (**Settings > Pages**). GitHub Pages
  on a free account needs a public repository.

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
| `git` is not recognized | Git is not installed, or PowerShell was open during the install. Install it (section 5, step 3), then close and reopen PowerShell. |
| `git clone` says "Repository not found" | You have not accepted the GitHub invitation yet, or you signed in with a different account. Check your email for the invitation (section 5, step 1). |
| `git pull` says "Your local changes would be overwritten" | You changed the workbook without pushing. To keep your changes, commit and push them first (section 9). To throw them away, run `git restore Dealer_Locations_core_oems_NA_expanded.xlsx`, then `git pull` again. |
| `git push` says "rejected" or "fetch first" | Someone pushed before you. Run `git pull`, then `git push` again. If it reports a conflict on the workbook, stop and agree with them which version to keep. |
| `git pull` or `git push` reports a conflict on the workbook | Someone else changed it at the same time. Agree which version to keep. Do not force-push. |
| A file name starts with `~$` | Excel's temporary lock file. Ignore it. It disappears when Excel closes. |
| Power BI says "Could not find a part of the path" or "Could not find file" when refreshing | The `ProjectFolder` parameter points to the wrong folder. Set it in **Transform data** > **Edit parameters** to the folder that contains `README.md` (section 9, "Open the Power BI report"). |
| Power BI cards show "(Blank)" | The data has not been loaded yet. Click **Refresh** on the Home ribbon. |
| Power BI won't open the `.pbip` file | Update Power BI Desktop. Older versions cannot open Power BI Projects. |

**If you break the workbook:** close Excel, then run
`git restore Dealer_Locations_core_oems_NA_expanded.xlsx`. It brings back the
last version you pulled or committed. You can also copy the newest backup from
`archive\previous_workbooks\` over the workbook.

---

## 11. Questions and contact

Anton Motiashov (GitHub `motbottt`): antonmotiashov@gmail.com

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
  in `archive\previous_workbooks\` on the original author's computer. They
  are not on GitHub.
- Follow each manufacturer's website terms and keep request rates low.
