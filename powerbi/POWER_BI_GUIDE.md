# Power BI guide: Channel Location Overview

> **A ready-made report exists:** `powerbi\DealerDashboards\DealerDashboards.pbip`
> already has this page and the Manufacturer Overlap page. See
> `docs\HANDBOOK.md`, section 9, "Open the Power BI report". Use this guide
> to learn how the page is put together, or to rebuild it from scratch.

This guide builds the **Channel Location Overview** dashboard in Power BI
Desktop from the project's data: a map of dealer locations, a dealer count, a
dealer table, and four filters (Location, Manufacturers, Overlap With,
Products). It takes about 45 minutes the first time.

The finished page looks like this:

```
+-----------------------------------+---------------------+------------------+
|                                   | Location  [v]       | Dealer Count  43 |
|                                   +-------------+-------+------+-----------+
|              MAP                  | Manufacturers [v] | Overlap With [v] | Products [v] |
|   (dots coloured by               +-------------------+------------------+--------------+
|    Dealership Type)               | Name          | Address        | Manufacturers     |
|                                   | ...           | ...            | ...               |
+-----------------------------------+------------------------------------------------+
```

---

## 1. Before you start

1. **Install Power BI Desktop.** It is free from the Microsoft Store or
   https://powerbi.microsoft.com/desktop. Your company may need to install it.
2. **Make the data file.** It is rebuilt automatically every time you run
   `refresh.py`. To build it by hand, run this from PowerShell in the project
   folder:

        .\.venv\Scripts\python.exe build_powerbi_data.py

    It writes `powerbi\Dealer_Dashboard_Data.xlsx`. It only reads the main
    workbook and never changes it.

### What is in the data file

| Table | One row per | Used for |
|---|---|---|
| `Locations` | Physical dealer location. Listings from different manufacturers at the same place are merged into one location. | The map, the table and the Dealer Count |
| `LocationManufacturers` | Manufacturer at a location | The **Manufacturers** filter |
| `LocationOverlap` | Manufacturer at a location (the same rows, column called "Overlap With") | The **Overlap With** filter |
| `LocationProducts` | Product label at a location | The **Products** filter |
| `Listings` | Original manufacturer listing, with its Location ID | Reference only. Do not load it for this page. |

The `Locations` table also has:

- **State/Province**, cleaned so each state or province appears once, for
  example "Chambly, Qc" becomes "Quebec".
- **Manufacturers**: every brand at the location, comma-separated.
- **Dealership Type**: "Bobcat" if Bobcat is sold there, otherwise
  "Competitor". To use a different brand, run
  `build_powerbi_data.py --our-brand <name>`.

**Why the two filter tables:** choosing *Manufacturers = Kubota* and
*Overlap With = Bad Boy* keeps only the locations that carry **both**, which is
what the original dashboard does.

---

## 2. Load the data

1. Open Power BI Desktop and choose **Blank report**.
2. **Home** > **Get data** > **Excel workbook**, then pick
   `powerbi\Dealer_Dashboard_Data.xlsx`.
3. In the **Navigator** window, tick these four **tables**. Use the ones with
   the table icon, not the sheets:

    - `Locations`
    - `LocationManufacturers`
    - `LocationOverlap`
    - `LocationProducts`

4. Click **Load**.

---

## 3. Set up the columns

Open **Table view**, the grid icon on the left, and select the `Locations` table.

1. Click the **Latitude** column. On the **Column tools** ribbon, set:

    - Data type: **Decimal number**
    - Data category: **Latitude**
    - Summarization: **Don't summarize**

2. Do the same for **Longitude**, with Data category **Longitude**.
3. Click **Location ID** and set Summarization to **Don't summarize**. Repeat for
   **Location ID** in the three other tables.
4. Click **State/Province** and set Data category to **State or Province**.

---

## 4. Create the relationships

Open **Model view**, the third icon on the left.

1. Power BI may have created some relationships automatically. Delete any that
   are **not** between `Locations` and another table. Right-click the line and
   choose **Delete**.
2. Make three relationships, each from `Locations[Location ID]` to the same
   column in the other table. Drag `Location ID` from `Locations` onto
   `Location ID` in:

    - `LocationManufacturers`
    - `LocationOverlap`
    - `LocationProducts`

3. Double-click each relationship line and check:

    - **Cardinality:** One to many (1:*), with `Locations` on the "one" side
    - **Cross filter direction:** **Both**
    - **Make this relationship active:** ticked

    **"Both" is essential.** It lets a choice in the Manufacturers, Overlap With
    or Products filter narrow down the locations on the map, the table and the
    Dealer Count.

4. There must be **no** relationships between the three smaller tables. They
   connect only through `Locations`.

---

## 5. Add the Dealer Count measure

1. In the **Data** pane on the right, right-click `Locations` > **New measure**.
2. Type:

        Dealer Count = COUNTROWS ( Locations )

3. Press Enter.

It counts each physical location once, even when several manufacturers are
listed there.

---

## 6. Build the page

Click **Report view**, the first icon on the left. Make the page wide: in
**Format page** > **Canvas settings**, choose **16:9**.

### 6.1 Title

**Insert** > **Text box**. Type `Channel Location Overview`, size 20, and place
it across the top. Add a thin blue line under it with **Insert** > **Shapes** >
**Line** if you like.

### 6.2 Map (left half)

1. In **Visualizations**, choose **Azure Maps**, the globe with a pin. If you
   can't see it, see section 8.
2. Drag fields from `Locations`:

    - **Latitude** to *Latitude*
    - **Longitude** to *Longitude*
    - **Dealership Type** to *Legend*
    - **Dealer Name**, **Manufacturers**, **City** and **State/Province** to *Tooltips*

3. Format the visual:

    - **Bubble layer** > Size: about 5 px. Colors: Competitor dark blue, Bobcat orange.
    - **Legend**: on, position bottom right, title "Dealership Type".

4. Resize it to fill the left half of the page.

### 6.3 Filters (slicers)

For each one, click an empty part of the page, choose the **Slicer** visual,
drag in the field, then set **Format** > **Slicer settings** > **Style** to
**Dropdown**. Rename the header in **Format** > **Slicer header** > **Title text**.

| Slicer title | Field |
|---|---|
| Location | `Locations[State/Province]` |
| Manufacturers | `LocationManufacturers[Manufacturer]` |
| Overlap With | `LocationOverlap[Overlap With]` |
| Products | `LocationProducts[Product]` |

Optional for Location: drag `Locations[Country]` in above State/Province to get
a Country > State list.

For multi-select, go to **Slicer settings** > **Selection** and turn on
**Multi-select with Ctrl**. Turn on **Show "Select all" option** too.

Place **Location** at the top right, and **Manufacturers**, **Overlap With** and
**Products** in a row below it.

### 6.4 Dealer Count card

1. Choose the **Card** visual.
2. Drag the **Dealer Count** measure onto it.
3. Format: **Category label** off. Add a title "Dealer Count" with
   **General** > **Title**, or put a text box next to it.
4. Place it to the right of the Location slicer.

### 6.5 Dealer table

1. Choose the **Table** visual.
2. Drag in, from `Locations`, in this order: **Dealer Name**, **Address**,
   **City**, **State/Province**, **Manufacturers**.
3. Rename **Dealer Name** to **Name**: in the *Columns* box, double-click it.
4. Format:

    - **Style presets**: "Alternating rows"
    - **Column headers**: background dark blue, text white, bold
    - **Values**: **Text wrap** on, so long manufacturer lists fit

5. Sort by **Manufacturers**: click the header in the visual.
6. Fill the space below the slicers on the right.

Save the report as `powerbi\Channel_Location_Overview.pbix`.

---

## 7. Check that it works

Set the filters and compare with these numbers, from the data refreshed on
11 December 2026:

| Filters | Dealer Count should be |
|---|---|
| Nothing selected | 17,874 |
| Manufacturers = Kubota | 1,154 |
| Manufacturers = Kubota, Overlap With = Bad Boy | **43** |
| Manufacturers = Kubota, Overlap With = Bad Boy, Location = Indiana | 6 |
| Manufacturers = Bobcat | 2,574 |
| Manufacturers = Bobcat, Overlap With = Toro | 276 |

If your numbers are higher, a relationship is probably not set to **Both**
(section 4). If they don't change when you pick a filter, the slicer may be
using a field from the wrong table (section 6.3).

---

## 8. Troubleshooting

| Problem | Fix |
|---|---|
| No **Azure Maps** visual, or the map is blank | **File** > **Options and settings** > **Options** > **Global** > **Security**: tick **Use Map and Filled Map visuals** and **Use Azure Map visual**, then restart Power BI. If they are greyed out, your IT admin has turned maps off. Ask them, or use the older **Map** visual with the same fields. |
| "Ambiguous" relationship error | Make sure the only relationships are the three from `Locations` (section 4). |
| The Products list is long and inconsistent | Expected for now. It shows each manufacturer's own product labels. Standardizing products is the project's next step (`docs/HANDBOOK.md`, section 4). |
| Some locations are missing from the map | Locations with no usable coordinates have no map position. They still count in the Dealer Count and appear in the table. |
| Power BI says the file is in use | Close `Dealer_Dashboard_Data.xlsx` in Excel, then refresh. |

---

## 9. Updating the dashboard after a data refresh

1. Run the refresh as usual, for example `.\.venv\Scripts\python.exe refresh.py bobcat`.
   It rebuilds `powerbi\Dealer_Dashboard_Data.xlsx` at the end.
2. Open `Channel_Location_Overview.pbix` and click **Home** > **Refresh**.

**If you moved the project folder,** Power BI will not find the file. Go to
**Home** > **Transform data** > **Data source settings** > **Change Source**,
and pick the file in its new place.

---

## 10. Notes

- **Dealership Type** compares Bobcat with everyone else, as in the Manufacturer
  Overlap example. It applies to the next dashboard too.
- The original dashboard also lists brands this project does not collect yet,
  such as Billy Goat, CFMoto and American Landmaster. Only the 19 collected
  manufacturers appear here.
- The same data file supports the **Manufacturer Overlap** dashboard. Use a bar
  chart with `LocationOverlap[Overlap With]` on the axis and **Dealer Count** as
  the value.
