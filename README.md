![LeScan • A two-part camera wrist for the SO-101 Follower](docs/hero.jpg)

<p align="center">
  <strong>English</strong> &nbsp;·&nbsp; <a href="README.fr.md">Français</a> &nbsp; | &nbsp;
  <a href="hardware/Assembly.step">Assembly</a> &nbsp;·&nbsp;
  <a href="hardware/Plan_interfaces.pdf">Drawings</a> &nbsp;·&nbsp;
  <a href="hardware/Guide_V1.pdf">Build guide</a> &nbsp;·&nbsp;
  <a href="benchmark/LeScan_comparatif_ABC.pdf">Study</a>
</p>

# LeScan

LeScan is a reversible, two-part conversion of the **SO-101 Follower** for research on active 3D object reconstruction. It replaces the gripper with a tilting USB camera. The arm keeps all six STS3215 servos, its controller and both wrist horns. Keep the gripper parts to restore the original configuration.

> [!IMPORTANT]
> **Digital prototype · V1**  
> The parts have been checked in CAD and simulation. Physical fit, servo calibration, cable motion and RGB reconstruction still need testing. The URDF is for visualization. Do not send gripper commands to the converted wrist.

| The complete arm | Joint 6 in motion |
| :---: | :---: |
| <img src="docs/bras_complet.jpg" width="460" alt="LeScan arm with its camera tilted down"> | <img src="docs/tilt.gif" width="460" alt="CAD sweep showing the camera holder rotating around the final servo"> |
| The first five joints keep their original axes. | The camera tilts through the simulated ±90° range. |

## Two parts to print

| Part | Function | Print in mm | Edit |
| --- | --- | --- | --- |
| **Wrist adapter** | Mounts on J5 and holds the J6 servo body | [STL](hardware/Wrist_Adapter.stl) | [STEP](hardware/Wrist_Adapter.step) |
| **Camera holder** | Pivots on both J6 horns and supports the USB cable | [STL](hardware/Camera_Holder.stl) | [STEP](hardware/Camera_Holder.step) |

The STL files above are oriented for printing. The files under `robot/` and `benchmark/` are simulation assets. Inspect the [47-solid assembly](hardware/Assembly.step) or open the [URDF](hardware/robot/vision.urdf) with its surrounding directories intact.

![Exploded CAD view of the existing wrist, adapter, servo, camera holder and sensor board](docs/eclatee.jpg)

### Before slicing

1. **Check the camera.** The nominal 32 × 32 × 1.6 mm board has a 27 × 27 mm hole pattern and four Ø2.2 mm holes. Each Ø4.5 mm spacer needs a clear seat. The lens envelope is Ø17 × 15 mm. Check the rear components against the [dimensioned drawings](hardware/Plan_interfaces.pdf).
2. **Plug in the cable for measurement.** The model assumes a lateral 9 × 8 × 9 mm connector, a Ø3.4 mm cable and a 17 mm bend radius. Confirm the 36.4 mm span across the two servo horn faces. Adjust [the parameters](hardware/parametres.json) before regenerating if needed.
3. **Plan the hardware.** Reuse the wrist fasteners. The camera assembly uses four M2 × 12 screws, four M2 nuts, four 4 mm insulating spacers and a narrow cable tie. See the [illustrated guide in French](hardware/Guide_V1.pdf) for the assembly order.
4. **Inspect the slice.** Start with a 0.4 mm nozzle, 0.2 mm layers, five walls and 35–45% infill. Check the adapter key, inner steps of the holder and cable tab for local support. Keep the servo unpowered during the first fit check.

<details>
<summary><strong>Print orientation and USB routing</strong></summary>

| Build plate orientation | Rear connector and strain relief |
| :---: | :---: |
| <img src="docs/impression.jpg" width="460" alt="Both prints on their intended bed faces"> | <img src="docs/arriere.jpg" width="460" alt="Rear camera view with servo hidden for clarity"> |

The modeled loop is a rigid envelope. It cannot predict cable twisting, drag, minimum bend radius under load or the slack needed beyond the wrist.

</details>

## What has been checked?

| Check | Result | Evidence |
| --- | --- | --- |
| STEP and STL round trip | One valid solid and one closed shell per part | [Geometry](hardware/controles/relecture.json) |
| Wrist sweep | 8,463 sampled configurations, including refinement near contact | [All samples](hardware/controles/balayage.csv) |
| Moving assembly | 1.05 mm minimum modeled clearance within ±90° across 21 J4/J5 postures | [Clearances](hardware/controles/synthese.json) |
| Field of view | The arm entered the frame in 137 of 1,911 regular samples, all at J4 = +90° | [Guide, p. 6](hardware/Guide_V1.pdf) |
| Offline inverse kinematics | All 120 known reachable targets recovered across two initializations within 0.5 mm and 0.5° | [IK trials](benchmark/out/ik_lescan.csv) |

The sweep fixes J1–J3 at zero. The IK test checks position and pointing direction. It does not check the route between poses, full self-collision or camera roll.

## How much does active tilt help?

We compared the stock wrist camera, LeScan and [CamBot](https://github.com/open-thought/cambot) using the same virtual monocular field of view. Four scrambled Sobol runs sampled 524,288 joint configurations each, evaluated at three positions of a 50 mm target.

![Azimuth and elevation coverage maps for one object location, averaged over four samples](docs/maps.jpg)

*Each column represents 15° of azimuth. Elevation increases from the horizon at the bottom to the zenith at the top. The map shows one target. The table averages all three.*

| Setup | View bins found / 144 | Max horizontal radius¹ | 12-view volumetric IoU² |
| --- | ---: | ---: | ---: |
| A · SO-101 with wrist camera | 81.25 | 418.5 mm | 96.36% |
| **B · LeScan** | **105.17** | **472.5 mm** | **98.64%** |
| C · CamBot | 86.50 | 531.0 mm | 98.57% |

¹ Sampled camera center above the table before collision filtering. For CamBot we use the midpoint of the two optical frames in its URDF.  
² Intersection over union of volumes reconstructed from perfect silhouettes of two synthetic shapes. These scores do not measure photographic reconstruction quality.

**A useful control.** With the same sample budget, fixing LeScan at −90° found 123.08 bins, more than sampling tilt uniformly. The fixed setting concentrates the search. Testing new objects against this baseline is essential before claiming a benefit from actuated tilt.

The experimental [next-best-view selector](benchmark/sources/nbv.py) uses only previously observed silhouettes to rank the next view. On LeScan it gained 1.41 IoU points at four views and lost 0.24 at twelve compared with angular spacing. [Read the study](benchmark/LeScan_comparatif_ABC.pdf) or inspect the [paired trials](benchmark/out/nbv.csv).

## Reproduce the work

Tested on Linux x86-64 with Python 3.12 and a C++17 compiler (`g++`). From the repository root, use a fresh checkout. Regeneration overwrites generated outputs.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r hardware/requirements.txt
python tools/check.py
python hardware/regenerer.py --tout
python benchmark/reproduire.py
python benchmark/bilan.py
```

For the benchmark alone, install [its two dependencies](benchmark/requirements.txt) and run the last two commands. Its input geometry is frozen at V1. Changing the CAD does not update the benchmark automatically. [Hardware notes](hardware/README.md) and [experiment details](benchmark/README.md) are in French.

## Contributing

The most useful next data are real board measurements, printed fit checks and calibrated photographs of a known object. See [how to report a test](CONTRIBUTING.md). Please label simulations, bench measurements and motorized tests separately.

## Credits and licensing

LeScan builds on [TheRobotStudio’s SO-101](https://github.com/TheRobotStudio/SO-ARM100) and compares against [open-thought’s CamBot](https://github.com/open-thought/cambot). The upstream models retain their Apache 2.0 licenses. See [hardware attribution](hardware/NOTICE.txt), [SO-101 license](hardware/references/LICENSE), [benchmark sources](benchmark/NOTICE.md) and [CamBot license](benchmark/inputs/CamBot/LICENSE). No additional license is declared for original LeScan contributions in this snapshot.
