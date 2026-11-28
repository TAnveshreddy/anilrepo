# Tooltip follows the Column Selector

## Already done in the .pbix
On the **ToolTip** page I added a hidden copy of the **Column Selector** slicer (`KPIs[Value4]`). It is in the same sync group (`KPIs`) as the slicer on the Distillate page. Whatever you pick in the Column Selector now also filters `KPIs[Value4]` on the tooltip page. Nothing else in the report was changed.

## One step left: edit the measure `Measure[Property Details HTML]`
The measure builds the table as a single HTML string, so it has to check the selection itself. Change it in Power BI Desktop like this:

1. Add these two variables at the top of the measure:

```DAX
VAR _SelProps = VALUES ( KPIs[Value4] )
VAR _ShowAll  = NOT ISFILTERED ( KPIs[Value4] )
```

2. Wrap each property's `<tr> ... </tr>` row in an `IF` that uses the exact `KPIs[Value4]` text for that property:

```DAX
VAR _RowCetane =
    IF ( _ShowAll || "Cetane Index" IN _SelProps,
         "<tr><td>Cetane Index</td><td>" & ... & "</td></tr>" )   -- your existing row text

VAR _RowFlash =
    IF ( _ShowAll || "Flash Point (Deg °F)" IN _SelProps,
         "<tr><td>Flash Point (°F)</td>...</tr>" )

VAR _RowCloud =
    IF ( _ShowAll || "Cloud Point (Deg °F)" IN _SelProps,
         "<tr><td>Cloud Point (°F)</td>...</tr>" )

-- repeat for T90, Viscosity, Pour Point, FBP, Sulfur, Freeze Point, Cetane Index Proc A ...

RETURN
    "<table ...>" & <header row> &
    _RowCetane & _RowFlash & _RowCloud & ... &
    "</table>"
```

The text in quotes must match the values in the `KPIs[Value4]` column exactly. Check them in Data view, for example `Cetane Index`, `Flash Point (Deg °F)` and `Cloud Point (Deg °F)`.
If nothing is selected (or "Select all" is ticked), `_ShowAll` is TRUE and every property still shows.
