# Data Directory

## Files

| File | Description |
|------|-------------|
| `sample_vein_points.csv` | Synthetic 3D contact points (HW/FW) for a narrow-vein deposit |
| `sample_drill_log.csv` | Synthetic drill log with depth intervals, lithology, and Au grades |

## Generation

All data is **synthetic** and generated via `src/orebody_geometry.py` `VeinModel.from_synthetic_data()`. No proprietary data is included.

Random seed is fixed at `42` for reproducibility.

## Schema

### sample_vein_points.csv
- `point_id`: contact point identifier
- `side`: HW (hanging wall) or FW (foot wall)
- `east`, `north`, `elev`: 3D coordinates in metres

### sample_drill_log.csv
- `hole_id`: drill hole ID (DDH-001, DDH-002, DDH-003)
- `collar_east`, `collar_north`: surface collar location
- `azimuth_deg`, `dip_deg`: hole orientation
- `from_m`, `to_m`: depth interval boundaries
- `lithology`: QV (quartz vein) or GR (granite host)
- `au_g_t`: gold grade in grams per tonne
