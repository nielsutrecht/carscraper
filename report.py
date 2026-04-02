"""
Generate a self-contained HTML report from the current DB state.
Sortable columns, range sliders, filters, distance to Utrecht, Google Maps links.
"""
import math
import urllib.parse

from db import init_db, get_all_listings, get_location_cache


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def fmt_price(v):
    return f"€\u202f{v:,}".replace(",", "\u202f") if v is not None else "—"

def fmt_mileage(v):
    return f"{v:,}".replace(",", "\u202f") if v is not None else "—"

def fmt_power(kw):
    if kw is None:
        return "—"
    pk = round(kw * 1.341)
    return f"{kw} kW / {pk} pk"

def fmt_distance(d):
    return f"{int(d)} km" if d is not None else "—"

def fmt_str(v):
    return v or "—"

def maps_link(location: str) -> str:
    q = urllib.parse.quote(location + ", Netherlands")
    return f"https://www.google.com/maps/search/?api=1&query={q}"


# ---------------------------------------------------------------------------
# Range computation (tasks 1.1)
# ---------------------------------------------------------------------------

def compute_ranges(listings: list[dict], distances: dict) -> dict:
    def minmax(vals):
        v = [x for x in vals if x is not None and x != 0]
        return (min(v), max(v)) if v else (0, 1)

    ratios = [l["price_eur"] / l["mileage_km"]
              for l in listings if l.get("price_eur") and l.get("mileage_km")]
    dist_vals = [v for v in distances.values() if v is not None]

    return {
        "year":     minmax(l.get("year") for l in listings),
        "price":    minmax(l.get("price_eur") for l in listings),
        "mileage":  minmax(l.get("mileage_km") for l in listings),
        "ratio":    (
            math.floor(min(ratios) * 1000) / 1000,
            math.ceil(max(ratios) * 1000) / 1000,
        ) if ratios else (0, 1),
        "power":    minmax(l.get("power_kw") for l in listings),
        "distance": (
            math.floor(min(dist_vals) / 5) * 5,
            math.ceil(max(dist_vals) / 5) * 5,
        ) if dist_vals else (0, 300),
    }


# ---------------------------------------------------------------------------
# Slider assets (tasks 2.1, 2.2, 3.1, 3.2)
# Kept as plain strings — no brace-escaping needed here.
# ---------------------------------------------------------------------------

SLIDER_CSS = """\
  .sliders { display: flex; flex-wrap: wrap; gap: 20px; margin-bottom: 16px; padding: 14px 16px; background: #fff; border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,.1); }
  .slider-group { display: flex; flex-direction: column; min-width: 140px; flex: 1; }
  .slider-label { font-size: 0.78rem; color: #555; margin-bottom: 8px; display: flex; justify-content: space-between; gap: 8px; }
  .slider-val { color: #1a6fc4; font-weight: 500; white-space: nowrap; }
  .slider-track { position: relative; height: 20px; }
  .track-fill { position: absolute; top: 50%; transform: translateY(-50%); left: 0; right: 0; height: 4px; border-radius: 2px; pointer-events: none; }
  .slider-track input[type=range] { position: absolute; left: 0; top: 0; width: 100%; height: 100%; -webkit-appearance: none; appearance: none; background: transparent; margin: 0; padding: 0; pointer-events: none; }
  .slider-track input[type=range]::-webkit-slider-thumb { -webkit-appearance: none; width: 14px; height: 14px; border-radius: 50%; background: #1a1a2e; cursor: pointer; pointer-events: all; border: 2px solid #fff; box-shadow: 0 1px 3px rgba(0,0,0,.3); margin-top: -5px; }
  .slider-track input[type=range]::-moz-range-thumb { width: 14px; height: 14px; border-radius: 50%; background: #1a1a2e; cursor: pointer; pointer-events: all; border: 2px solid #fff; box-shadow: 0 1px 3px rgba(0,0,0,.3); }
  .slider-track input[type=range]::-webkit-slider-runnable-track { background: transparent; height: 4px; }
  .slider-track input[type=range]::-moz-range-track { background: transparent; height: 4px; }"""

SLIDER_CONTROLS_HTML = """\
<div class="sliders">
  <div class="slider-group" id="sl-year">
    <div class="slider-label">Year <span class="slider-val"></span></div>
    <div class="slider-track"><div class="track-fill"></div><input type="range" class="lo"><input type="range" class="hi"></div>
  </div>
  <div class="slider-group" id="sl-price">
    <div class="slider-label">Price <span class="slider-val"></span></div>
    <div class="slider-track"><div class="track-fill"></div><input type="range" class="lo"><input type="range" class="hi"></div>
  </div>
  <div class="slider-group" id="sl-mileage">
    <div class="slider-label">Mileage (km) <span class="slider-val"></span></div>
    <div class="slider-track"><div class="track-fill"></div><input type="range" class="lo"><input type="range" class="hi"></div>
  </div>
  <div class="slider-group" id="sl-ratio">
    <div class="slider-label">\u20ac/km <span class="slider-val"></span></div>
    <div class="slider-track"><div class="track-fill"></div><input type="range" class="lo"><input type="range" class="hi"></div>
  </div>
  <div class="slider-group" id="sl-power">
    <div class="slider-label">Power (kW) <span class="slider-val"></span></div>
    <div class="slider-track"><div class="track-fill"></div><input type="range" class="lo"><input type="range" class="hi"></div>
  </div>
  <div class="slider-group" id="sl-distance">
    <div class="slider-label">Distance (km) <span class="slider-val"></span></div>
    <div class="slider-track"><div class="track-fill"></div><input type="range" class="lo"><input type="range" class="hi"></div>
  </div>
</div>"""


def make_slider_js(ranges: dict) -> str:
    """Build the slider initialisation script with ranges embedded (task 3.2)."""
    r = ranges
    return f"""\
<script>
(function() {{
  var CFG = {{
    'sl-year':     {{min:{r['year'][0]},      max:{r['year'][1]},      step:1,     col:1, fmt:function(v){{return Math.round(v);}}}},
    'sl-price':    {{min:{r['price'][0]},     max:{r['price'][1]},     step:50,    col:2, fmt:function(v){{return '\u20ac'+Math.round(v).toLocaleString('nl-NL');}}}},
    'sl-mileage':  {{min:{r['mileage'][0]},   max:{r['mileage'][1]},   step:1000,  col:3, fmt:function(v){{return Math.round(v/1000)+'k';}}}},
    'sl-ratio':    {{min:{r['ratio'][0]:.4f}, max:{r['ratio'][1]:.4f}, step:0.001, col:4, fmt:function(v){{return parseFloat(v).toFixed(3);}}}},
    'sl-power':    {{min:{r['power'][0]},     max:{r['power'][1]},     step:5,     col:5, fmt:function(v){{return Math.round(v)+' kW';}}}},
    'sl-distance': {{min:{r['distance'][0]:.0f}, max:{r['distance'][1]:.0f}, step:5, col:8, fmt:function(v){{return Math.round(v)+' km';}}}}
  }};
  for (var id in CFG) (function(id, cfg) {{
    var g = document.getElementById(id);
    if (!g) return;
    g.dataset.sliderCol = cfg.col;
    var lo = g.querySelector('.lo'), hi = g.querySelector('.hi');
    var fill = g.querySelector('.track-fill'), lbl = g.querySelector('.slider-val');
    lo.min = hi.min = cfg.min; lo.max = hi.max = cfg.max; lo.step = hi.step = cfg.step;
    lo.value = cfg.min; hi.value = cfg.max;
    g.dataset.loVal = cfg.min; g.dataset.hiVal = cfg.max;
    function refresh() {{
      var pLo = (lo.value - cfg.min) / (cfg.max - cfg.min) * 100;
      var pHi = (hi.value - cfg.min) / (cfg.max - cfg.min) * 100;
      fill.style.background = 'linear-gradient(to right,#ddd '+pLo+'%,#1a6fc4 '+pLo+'%,#1a6fc4 '+pHi+'%,#ddd '+pHi+'%)';
      lbl.textContent = cfg.fmt(lo.value) + ' \u2013 ' + cfg.fmt(hi.value);
      g.dataset.loVal = lo.value; g.dataset.hiVal = hi.value;
      if (window._applyFilters) window._applyFilters();
    }}
    lo.addEventListener('input', function(){{ if (+lo.value > +hi.value) lo.value = hi.value; refresh(); }});
    hi.addEventListener('input', function(){{ if (+hi.value < +lo.value) hi.value = lo.value; refresh(); }});
    refresh();
  }})(id, CFG[id]);
}})();
</script>"""


# ---------------------------------------------------------------------------
# HTML template
# Uses {{ / }} for literal JS braces since .format() is called on it.
# Slider CSS/HTML/JS are injected as pre-built strings (no escaping needed).
# ---------------------------------------------------------------------------

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Car Listings</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: system-ui, sans-serif; background: #f5f5f5; color: #222; padding: 24px; }}
  h1 {{ font-size: 1.4rem; margin-bottom: 4px; }}
  .meta {{ color: #666; font-size: 0.85rem; margin-bottom: 12px; }}
  .controls {{ display: flex; align-items: center; gap: 16px; margin-bottom: 16px; flex-wrap: wrap; }}
  .controls label {{ font-size: 0.85rem; display: flex; align-items: center; gap: 5px; cursor: pointer; }}
  #count {{ font-size: 0.85rem; color: #666; margin-left: auto; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 4px rgba(0,0,0,.1); }}
  th, td {{ padding: 9px 13px; text-align: left; }}
  th {{ background: #1a1a2e; color: #fff; cursor: pointer; user-select: none; white-space: nowrap; }}
  th:hover {{ background: #2a2a4e; }}
  th.sort-asc::after {{ content: " ↑"; }}
  th.sort-desc::after {{ content: " ↓"; }}
  tr:nth-child(even) td {{ background: #f9f9f9; }}
  tr:hover td {{ background: #eef4ff; }}
  td {{ font-size: 0.875rem; }}
  a {{ color: #1a6fc4; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  .price {{ font-weight: 600; }}
  .tag {{ display: inline-block; padding: 2px 7px; border-radius: 4px; font-size: 0.75rem; background: #e8f0fe; color: #1a6fc4; }}
  .tag.private {{ background: #fef3e2; color: #b45309; }}
  .maplink {{ font-size: 0.75rem; color: #888; margin-left: 4px; }}
{slider_css}
</style>
</head>
<body>
<h1>Volvo V70 / XC70 Listings</h1>
<p class="meta">{total} total &mdash; scraped {scraped_at} &mdash; distances from Utrecht</p>
{slider_controls}
<div class="controls">
  <label><input type="checkbox" id="chk-complete" checked> Hide incomplete listings</label>
  <label><input type="checkbox" id="chk-auto"> Automatic only</label>
  <label><input type="checkbox" id="chk-manual"> Manual only</label>
  <span id="count"></span>
</div>
<table id="tbl">
  <thead>
    <tr>
      <th data-col="0">Title</th>
      <th data-col="1">Year</th>
      <th data-col="2">Price</th>
      <th data-col="3">Mileage (km)</th>
      <th data-col="4">&euro;/km</th>
      <th data-col="5">Power</th>
      <th data-col="6">Transmission</th>
      <th data-col="7">Location</th>
      <th data-col="8">Distance</th>
      <th data-col="9">Seller</th>
    </tr>
  </thead>
  <tbody>
{rows}
  </tbody>
</table>
<script>
(function() {{
  var tbl = document.getElementById('tbl');
  var countEl = document.getElementById('count');
  var sortCol = 2, sortDir = 1;

  function val(row, col) {{
    return row.cells[col].dataset.val !== undefined ? row.cells[col].dataset.val : row.cells[col].textContent.trim();
  }}

  function applyFilters() {{
    var hideIncomplete = document.getElementById('chk-complete').checked;
    var autoOnly = document.getElementById('chk-auto').checked;
    var manualOnly = document.getElementById('chk-manual').checked;
    var sliderGroups = document.querySelectorAll('.slider-group');
    var visible = 0;
    var rows = tbl.tBodies[0].rows;
    for (var i = 0; i < rows.length; i++) {{
      var row = rows[i];
      var hide = false;
      if (hideIncomplete && row.dataset.incomplete === '1') hide = true;
      if (!hide && autoOnly && row.dataset.transmission !== 'Automatisch') hide = true;
      if (!hide && manualOnly && row.dataset.transmission !== 'Handgeschakeld') hide = true;
      if (!hide) {{
        for (var j = 0; j < sliderGroups.length; j++) {{
          var sg = sliderGroups[j];
          var col = parseInt(sg.dataset.sliderCol, 10);
          if (isNaN(col)) continue;
          var lo = parseFloat(sg.dataset.loVal);
          var hi = parseFloat(sg.dataset.hiVal);
          var v = parseFloat(val(row, col));
          if (!isNaN(v) && !isNaN(lo) && !isNaN(hi) && (v < lo || v > hi)) {{ hide = true; break; }}
        }}
      }}
      row.style.display = hide ? 'none' : '';
      if (!hide) visible++;
    }}
    countEl.textContent = 'Showing ' + visible + ' listings';
  }}
  window._applyFilters = applyFilters;

  function sort(col) {{
    if (sortCol === col) sortDir *= -1; else {{ sortCol = col; sortDir = 1; }}
    var tbody = tbl.tBodies[0];
    var rows = Array.prototype.slice.call(tbody.rows);
    rows.sort(function(a, b) {{
      var av = val(a, col), bv = val(b, col);
      var an = parseFloat(av), bn = parseFloat(bv);
      if (!isNaN(an) && !isNaN(bn)) return (an - bn) * sortDir;
      if (av === '\u2014') return 1; if (bv === '\u2014') return -1;
      return av.localeCompare(bv) * sortDir;
    }});
    rows.forEach(function(r) {{ tbody.appendChild(r); }});
    var ths = tbl.tHead.rows[0].cells;
    for (var i = 0; i < ths.length; i++) {{
      ths[i].className = i === sortCol ? (sortDir === 1 ? 'sort-asc' : 'sort-desc') : '';
    }}
  }}

  var ths = tbl.tHead.rows[0].querySelectorAll('th');
  ths.forEach(function(th) {{
    th.addEventListener('click', function() {{ sort(+th.dataset.col); }});
  }});
  ['chk-complete','chk-auto','chk-manual'].forEach(function(id) {{
    document.getElementById(id).addEventListener('change', function() {{
      if (id === 'chk-auto' && document.getElementById('chk-auto').checked)
        document.getElementById('chk-manual').checked = false;
      if (id === 'chk-manual' && document.getElementById('chk-manual').checked)
        document.getElementById('chk-auto').checked = false;
      applyFilters();
    }});
  }});

  tbl.tHead.rows[0].cells[sortCol].className = 'sort-asc';
  applyFilters();
}})();
</script>
{slider_js}
</body>
</html>
"""

ROW_TEMPLATE = """\
    <tr data-incomplete="{incomplete}" data-transmission="{transmission_raw}">
      <td><a href="{url}" target="_blank">{title}</a></td>
      <td data-val="{year_val}">{year}</td>
      <td data-val="{price_val}" class="price">{price}</td>
      <td data-val="{mileage_val}">{mileage}</td>
      <td data-val="{ratio_val}">{ratio}</td>
      <td data-val="{power_val}">{power}</td>
      <td>{transmission}</td>
      <td>{location_cell}</td>
      <td data-val="{distance_val}">{distance}</td>
      <td><span class="tag {seller_class}">{seller_type}</span></td>
    </tr>"""


def is_incomplete(l: dict) -> bool:
    return not all([l.get("fuel_type"), l.get("transmission"), l.get("mileage_km"), l.get("price_eur")])


def make_row(l: dict, distances: dict[str, float | None]) -> str:
    title = l.get("title") or f"Volvo {l.get('model', '')} {l.get('year', '')}".strip()
    location = l.get("location")
    dist = distances.get(location) if location else None

    loc_html = (
        f'{location} <a class="maplink" href="{maps_link(location)}" target="_blank">map</a>'
        if location else "—"
    )

    price = l.get("price_eur")
    mileage = l.get("mileage_km")
    ratio = price / mileage if price and mileage else None
    power = l.get("power_kw")

    return ROW_TEMPLATE.format(
        incomplete="1" if is_incomplete(l) else "0",
        transmission_raw=l.get("transmission") or "",
        url=l.get("url") or "#",
        title=title or "—",
        year_val=l.get("year") or 0,
        year=l.get("year") or "—",
        price_val=price or 0,
        price=fmt_price(price),
        mileage_val=mileage or 0,
        mileage=fmt_mileage(mileage),
        ratio_val=f"{ratio:.4f}" if ratio else "9999",
        ratio=f"{ratio:.3f}" if ratio else "—",
        power_val=power or 0,
        power=fmt_power(power),
        transmission=fmt_str(l.get("transmission")),
        location_cell=loc_html,
        distance_val=int(dist) if dist is not None else 9999,
        distance=fmt_distance(dist),
        seller_class="private" if l.get("seller_type") == "private" else "",
        seller_type=fmt_str(l.get("seller_type")),
    )


def generate_report(output_path="report.html"):
    init_db()
    listings = get_all_listings()
    distances = get_location_cache()

    scraped_at = "—"
    if listings:
        scraped_at = max(l["scraped_at"] for l in listings)[:10]

    ranges = compute_ranges(listings, distances)
    rows = "\n".join(make_row(l, distances) for l in listings)
    html = HTML_TEMPLATE.format(
        total=len(listings),
        scraped_at=scraped_at,
        rows=rows,
        slider_css=SLIDER_CSS,
        slider_controls=SLIDER_CONTROLS_HTML,
        slider_js=make_slider_js(ranges),
    )

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Report written to {output_path} ({len(listings)} listings)")


if __name__ == "__main__":
    generate_report()
