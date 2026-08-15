# System Activity Map Generator

This zero-dependency Python 3 tool generates contribution-grid-shaped SVG artwork. The maps are deterministic synthetic illustrations; they are never derived from, or presented as, official GitHub contribution history.

## Generate the configured archive

```bash
python profile-art/contribution-generator/generate.py --all
```

Generate one plate with explicit controls:

```bash
python profile-art/contribution-generator/generate.py \
  --year 2025 \
  --seed 2025 \
  --pattern cathedral

python profile-art/contribution-generator/generate.py \
  --year 2026 \
  --seed 2026 \
  --pattern agent_swarm
```

Available fields are `random`, `clustered`, `agent_swarm`, `cathedral`, `brutalist`, `signal_noise`, and `architectural_grid`. Each field is shaped by configured bursts, silence windows, probability, intensity, and controlled noise.

The generated plates use a real Sunday-first calendar layout, custom etched cell treatments, accessible titles/descriptions, and a responsive `viewBox`. Their footer always identifies them as synthetic, non-official artwork.
