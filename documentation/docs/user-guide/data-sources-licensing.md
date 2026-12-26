# Data sources and licensing

CricketLogic's code and its data are licensed separately. This page explains where the data comes from and what you owe if you build on it.

## Code

CricketLogic itself is MIT licensed. See the `LICENSE` file in the repository.

## Data

CricketLogic does not ship match data. When you download data, it fetches ball by ball match data and the player register from [Cricsheet](https://cricsheet.org/). That data stays under Cricsheet's licences, not MIT:

- Most Cricsheet data, including the JSON match data and the register, is under the [Open Data Commons Attribution License (ODC-BY 1.0)](https://opendatacommons.org/licenses/by/1.0/).
- The XML match data alone is under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

Both licences let you share, create from and adapt the data, including for commercial use. In return you must attribute it.

## Attribution

Attribute any public use of the data, or of works produced from it, in the manner the licence specifies. A line such as this covers the common case:

> Data from [Cricsheet](https://cricsheet.org/), used under the Open Data Commons Attribution License.

Put it where your users will see it: a footer or About view in an app, a credits section in a report, or the documentation of a dataset.

## Redistributing a built database

A DuckDB file built by CricketLogic contains Cricsheet data, so passing that file on is redistributing the dataset. If you do:

- Make the licence clear to whoever receives it.
- Keep any notices on the original dataset.
- Attribute Cricsheet as above, and indicate if you changed the data.

The same applies to exports, dashboards and datasets derived from the warehouse.

## Check the current terms

Licences can change. Before relying on this page for a product or a legal review, read the current wording at [cricsheet.org/licensing](https://cricsheet.org/licensing/) and the full licence texts linked there.
