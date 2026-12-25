# How the pieces fit together

This project runs on one computer. It reads weather files, models the dishes hour by hour and prints tables and figures. There is no server, database or deployment; the what-if app is a local Streamlit page over the same functions.

```mermaid
flowchart LR
    W["data/<br/>PVGIS typical year<br/>and 2005-2023"] --> R["weather.py<br/>read, check, clean DNI"]
    C["configs/base.yaml<br/>inputs from our reports"] --> K["config.py"]
    R --> T["irradiance.py<br/>sunlight on the<br/>tracking mirror"]
    T --> H["simulate.py<br/>heat per dish, then<br/>hourly dispatch"]
    K --> L["load.py, fuel.py<br/>steam demand by hour,<br/>LPG energy"]
    L --> H
    H --> E["economics.py<br/>NPV, payback, cost of heat"]
    U["configs/uncertainty.yaml<br/>ranges and reasons"] --> M["uncertainty.py<br/>Monte Carlo, Sobol, sweep"]
    E --> M
    M --> O["cli.py, notebooks/, app/"]
    H --> O
    K --> P["reproduce.py<br/>rebuilds the final<br/>report's figures"]
    P --> O
```

## The parts

| File (in `src/en630/`) | What it does |
|------------------------|--------------|
| `weather.py` | Downloads the PVGIS series, reads them, checks them and sets impossible sunrise beam values to zero |
| `solar.py`, `irradiance.py` | Sun position, and sunlight on a fixed or tracking surface |
| `dish.py` | The dish formulas of our final report: efficiencies and receiver losses |
| `load.py`, `fuel.py` | The cooking load by meal and hour; LPG energy, cylinders and CO2 |
| `simulate.py` | Heat from the field, then hour by hour: kitchen first, then the store, LPG for the rest |
| `economics.py` | NPV, payback, IRR and the levelised cost of heat |
| `uncertainty.py` | Evaluates one design under one set of inputs, and repeats that for the draws and the sweep |
| `reproduce.py` | Recomputes the printed figures of the final report its own way, to compare |
| `plotting.py`, `cli.py`, `config.py` | Figure style, the command line, loading the inputs |

`reproduce.py` is kept apart on purpose. It counts LPG saved as the report did, so that the comparison stays honest, while the simulation also allows for the losses in the cooking pot.

## One day of data, followed through

17 May of the typical year, for 8 dishes and a 750 MJ store.

1. **Weather.** `data/pvgis_tmy_iitb.csv` has one row per hour in UTC. The row for 01:00 UTC (06:30 in India) holds a beam value (DNI) of 325 W/m2 and an air temperature of 27.7°C.
2. **Mirror.** `tracker_beam` turns DNI into the beam on a single-axis tracking mirror, DNI times the cosine of the sun's declination.
3. **Collector.** `collector_heat_mj` multiplies by the 11.65 m2 aperture, the reflectivity and the absorptivity, subtracts the receiver's heat loss and counts only hours with DNI of at least 200 W/m2.
4. **Kitchen.** `demand_array` places each meal's steam in the hours set in `configs/base.yaml`.
5. **Dispatch.** Heat goes to the kitchen first, the surplus into the store, and LPG covers what is left. All values are MJ in that hour, and the store level is what remains at its end:

| Local time | Collected | Demand | Used directly | Into store | From store | LPG | Store level |
|------------|----------:|-------:|--------------:|-----------:|-----------:|----:|------------:|
| 06:30 | 48.5 | 38.0 | 38.0 | 10.5 | 0.0 | 0.0 | 9.9 |
| 08:30 | 88.9 | 0.0 | 0.0 | 88.9 | 0.0 | 0.0 | 127.0 |
| 10:30 | 149.7 | 327.1 | 149.7 | 0.0 | 177.4 | 0.0 | 52.5 |
| 11:30 | 153.8 | 327.1 | 153.8 | 0.0 | 49.9 | 123.5 | 0.0 |
| 17:30 | 39.2 | 331.6 | 39.2 | 0.0 | 292.4 | 0.0 | 235.7 |
| 18:30 | 0.0 | 331.6 | 0.0 | 0.0 | 223.9 | 107.7 | 0.0 |

   At lunch the store runs out during the second hour and LPG takes over. The afternoon refills it, and it is empty again during dinner.
6. **Year.** The 8760 hours add up to the solar heat used. Dividing by the steam heat that does the work of one cylinder gives the cylinders saved, and `economics.py` turns those into money.

## Why it is built this way

- **Inputs in two files, not in code.** `base.yaml` holds what our reports stated, with page numbers; `uncertainty.yaml` holds what I varied and why.
- **One engine.** The command line, the notebooks and the app call the same functions, so they cannot drift apart.
- **The sun is computed once per weather year.** The uncertainty runs reuse it, which keeps thousands of runs to minutes.
- **Plain files, no database.** The data is about 170 thousand rows and is read in seconds.
