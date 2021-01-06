# Tornado and Routing Project (Project Anthony)

This is the code for the paper *Using tornado-related weather data to route unmanned aerial vehicles to locate damage and victims* by Sean Grogan, Robert Pellerin, and Michel Gamache (Polytechnique Montréal), submitted to OR Spectrum.

The idea is to use National Weather Service (NWS) storm-based warnings (SBWs) and local storm reports (LSRs) to decide where to send a small fleet of UAVs after a tornado. Roads inside the tornado warnings are used as a stand-in for where people might be, the roads are turned into "waypoints" for the UAVs to visit, and then the UAVs are routed from fire stations so the longest route (the makespan, t̄) is as short as possible.

Internally the project was called "Project Anthony", which is why that name shows up all over the code.

## How it works

The program runs in two steps.

1. **Waypoint generation.** Road points inside the tornado SBWs are grouped into waypoints so that every road point is within the scanning radius of a waypoint. Several methods are compared:

   | Method (`wpt_method` name) | Paper section | What it does |
   |---|---|---|
   | `rec` / `rectangular` | 4.1.1 | Rounds each road point onto a square grid with spacing √2 × r |
   | `hex` / `hexagon` | 4.1.2 | Rounds each road point onto a hexagonal grid |
   | `mean shift` / `meanshift` | Tables 6 to 8 | scikit-learn MeanShift clustering of the road points |
   | `steiner` / `steiner_zone` | 4.1.3 | Builds the candidate groups (Steiner zones) and solves a minimum set covering problem |
   | `random_steiner_zone_no_improve` | 4.1.4 | Steiner zone heuristic without the tabu improvement |
   | `random_steiner_zone` | 4.1.4 | Steiner zone heuristic with the tabu improvement |

2. **Routing.** The waypoints are routed with the cluster first route second (CFRS) heuristic from Section 4.2. The waypoints are clustered with k-means++ (one cluster per UAV), each cluster is routed with a minimum insertion heuristic, and then each route gets the fire station that is cheapest to add. The return leg to the fire station is not counted in t̄.

There is also a "test box" (`test_cases.py`) that makes small random square SBWs in Oklahoma and compares the CFRS heuristic to the exact model from Section 3 (Section 5.1 of the paper).

## Requirements

* Python 3.8 (the results in the paper were run on Python 3.7.5, and 3.7 should also work)
* The packages in `requirements.txt`:

  ```
  pip install -r requirements.txt
  ```

* **Optional:** Gurobi. The paper used Gurobi 8.1 through PuLP for the exact Steiner zone method and the exact routing model in the test box. If Gurobi isn't installed, the set covering problem falls back to CPLEX and then to CBC (which comes with PuLP), and the exact routing model uses the first solver PuLP can find. CBC works, it is just a lot slower on the bigger instances.

## Data

The data is all publicly available but it is too big to put in the repo, so it needs to be downloaded separately. The parameter files expect it to be in a `data` folder like this:

```
data/
├── oklahoma/
│   ├── fire_stations/ok_firestations.csv
│   ├── roads/
│   │   ├── highways/ODOT_Highways.shp
│   │   ├── local/odot_local_roads.shp
│   │   └── major_roadways/odot_roadways.shp
│   └── state_bounds/StateBoundsOK.shp          (optional, only for the test box)
├── texas/
│   ├── fire_stations/Fire_Stations_Tx.csv
│   └── roads/TxDOT_Roadways/TxDOT_Roadways.shp
└── storms/
    ├── 2013_moore_newcastle/
    │   ├── lsr_201305201700_201305210900/lsr_201305201700_201305210900.shp
    │   └── wwa_201305201700_201305210900/wwa_201305201700_201305210900.shp
    ├── 2016_katie/
    │   ├── lsr_201605090405_201605101605/...
    │   └── wwa_201605090405_201605101605/...
    └── 2017_east_texas/
        ├── lsr_201704292105_201704300459/...
        └── wwa_201704292105_201704300459/...
```

If your data is somewhere else, just change the paths in the parameter file.

Where the data comes from:

| Data | Source |
|---|---|
| Oklahoma roads and state boundary | Oklahoma GIS Data Clearinghouse, <https://okmaps.org> |
| Texas roads | TxDOT Open Data Portal, <https://gis-txdot.opendata.arcgis.com/> |
| Oklahoma fire stations | Oklahoma GIS Data Clearinghouse (professional, non-volunteer stations) |
| Texas fire stations | Fire Stations (TechniGraphics), from the ArcGIS Open Data Hub |
| SBWs and LSRs | NWS storm-based warnings and local storm reports, downloaded as shapefiles from the Iowa Environmental Mesonet, <https://mesonet.agron.iastate.edu/> |

The fire station csv files need either `x` and `y` columns or `lon` and `lat` columns (in degrees), and a `name` column. Column names are not case sensitive.

## Running it

Everything is controlled with a JSON parameter file. The only command line argument is the path to the parameter file.

```
python main.py                                        # uses ./parameters/par1.json (Moore-Newcastle 2013)
python main.py -p ./parameters/par_katie_2016.json
python main.py -p ./parameters/par_east_texas_2017.json
```

The test box has its own entry point and parameter file:

```
python test_cases.py                                  # uses ./parameters/parTestBox.json
```

Run these from the root of the repo since all the imports and paths are relative to it.

### Parameter files

| File | Case | UAVs (`n_depots`) |
|---|---|---|
| `parameters/par1.json` | Moore-Newcastle, OK, May 20, 2013 | 4 |
| `parameters/par_katie_2016.json` | Katie, OK, May 9, 2016 | 20 |
| `parameters/par_east_texas_2017.json` | East Texas, April 29, 2017 | 10 |
| `parameters/parTestBox.json` | Random test boxes in Oklahoma (Section 5.1) | 2 |

### Parameters

| Parameter | Used by | Description |
|---|---|---|
| `name` | both | Name of the run, used in the output file names |
| `mp` | both | `true` to use multiprocessing when adding points along the roads and when building the Steiner zone groups |
| `wpt_method` | `main.py` | List of waypoint methods to run (see the table above). Defaults to all of them |
| `routing` | `main.py` | Routing method, `cfrs` was used for the paper. Defaults to `cfrs` |
| `road_files` | both | List of road shapefiles |
| `sbws` | `main.py` | List of SBW (watch/warning) shapefiles |
| `lsrs` | `main.py` | List of LSR shapefiles. Only SBWs that contain a tornado LSR are kept |
| `fire_stations` | both | List of fire station csv or shapefiles |
| `scanning_radius` | both | Scanning radius of the UAV in meters (300 in the paper) |
| `n_depots` | both | Number of UAVs to launch, one per fire station |
| `round_pts_to` | both | Road points (in UTM meters) are rounded to this power of ten (1 means the nearest meter) to remove near duplicates |
| `time_interval_start`, `time_interval_end` | both | Only SBWs and LSRs in this window are kept. Written as `{"time": YYYYMMDDHHMM, "zone": "utc"}`. Any zone other than `utc` is treated as US Central time (`America/Chicago`) |
| `state_bounds` | `test_cases.py` | Optional state boundary shapefile. It is read but not used to place the boxes right now, since each random box starts at a random road point |
| `sbw_size` | `test_cases.py` | Side length of the random square SBWs in meters |
| `n_test_cases` | `test_cases.py` | Number of random test boxes |
| `random_seed` | `test_cases.py` | Random seed for the test boxes |

### Output

Everything is written to the `output` folder:

* `output/points/`: the waypoints for each method (json)
* `output/solution/`: the routes for each method (json), keyed by fire station
* `output/distances/`: the length of each route in meters, the longest one is marked with a `*`
* `output/img/`: plots of the waypoints and the routes
* `output/timings/`: how long each step took for each method (json and csv)
* `output/logs/`: the log file

The test box also appends a line to `comparison<timestamp>.csv` for every case and method: case number, method, number of waypoints, exact t̄, and heuristic t̄ (both in meters). The exact t̄ is left blank if the solver hit its time limit without finding a solution, which happens a lot with CBC.

## Repository layout

```
main.py                       Runs the waypoint and routing comparison for one case
main_utilities.py             Command line argument, reading and filtering the storm data, UTM conversion
test_cases.py                 The test box (heuristic vs exact on small random instances)
ensure_road_point_distances.py  Adds points along long straight roads so they aren't missed
smallest_bounding_circle.py   Welzl's minimum enclosing circle
time_tools.py                 Reading the times in the parameter file and filtering storms by time
parameters/                   Parameter files and the parameter file reader
waypoint_generation/          Rectangular, hexagonal, mean shift, and Steiner zone waypoint methods
routing/                      CFRS heuristic, exact PuLP model, and older routing experiments
i_o_tools/                    Reading the geospatial files and writing the output
plotting_toolbox/             Plotting in UTM coordinates
grogies_toolbox/              A few helpers copied from my personal toolbox
```

## Notes

* **Some bugs were fixed after the results in the paper were made** (see the git history for details). The main ones: points added along long roads were placed in the wrong spot, the Steiner zone group builder could make groups that don't fit in one scanning circle, and the tabu improvement for the Steiner zone heuristic was not re-run or skipping tabu groups the way the paper describes. Because of this, the numbers you get may not match the tables in the paper exactly.
* The hexagonal method rounds the two coordinates separately, with columns `2 × r_scan` apart. This leaves small gaps between the columns, so a few road points can end up slightly farther than `r_scan` from their waypoint. This is how the method is described in the paper, so it was left as is.
* Distances are in UTM meters. To get times, the code uses a UAV speed of 22 m/s, and the exact model uses an endurance of 8 hours. These are hard coded in `routing/anthony_pulp/anthony_pulp.py` and `test_cases.py`.
* The `tabu` and `cfes` routing methods in `routing/solver.py` are older experiments and weren't used in the paper.
* The 2019 versions of this project (`project_anthony` and `project-anthony`) have the earlier history, including the old CPLEX version of the exact model.

## Acknowledgements

This work was supported by the Natural Sciences and Engineering Research Council of Canada and the Jarislowsky/SNC-Lavalin Research Chair in the Management of International Projects. Thanks to Prof. Frédéric Fabry of McGill University, Brad Small of the National Weather Service, and Dr. Patrick Marsh of the Storm Prediction Center for their help finding and understanding the meteorological data.

Questions? sean.grogan@polymtl.ca
