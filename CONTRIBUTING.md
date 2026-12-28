# Testing LeScan

The first priority is to compare V1 with real SO-101 Follower hardware. A single measured discrepancy with a clear reference surface can improve the design.

## Report a fit check

- Give the revision, camera board model, connector orientation and which part you checked.
- State whether the result comes from CAD, a print, a dry fit, or a powered experiment.
- For a print, record the material, nozzle, layer height, scale, orientation and supports.
- Compare nominal and measured dimensions in millimetres. Mark the reference surfaces in a close-up if useful.
- For interference, include the joint convention, the affected parts and any cable tension. Keep private data, device identifiers and credentials out of screenshots and logs.

## Propose a design change

Keep the conversion reversible. Explain which measured issue the change addresses. Update the parameter or construction script along with any regenerated files. Rerun the geometry checks and report both gains and regressions. Keep comparison data labeled with the exact geometry and sampling budget used.

## Compare view planners

Keep the same object, first view, reachable candidate set and image budget. Include the angular-spacing baseline and a fixed-tilt control. Report time and failure cases alongside reconstruction quality. Separate synthetic masks from camera measurements.

Contributions and test reports in English or French are welcome.
