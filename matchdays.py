"""Date delle partite di Cuneo Volley lette dal sito della Lega Volley.

Uso:
    from matchdays import load_match_days
    giorni, messaggio = load_match_days()   # giorni = ('2026-10-18', ...), messaggio = stato

Legge il calendario e il tabellone dei risultati della SuperLega sul sito legavolley.it
(si aggiorna ogni 30 minuti). Se il sito non è raggiungibile usa l'elenco BASE_MATCHES.
A inizio stagione vanno aggiornati BASE_MATCHES e MATCH_OPPONENTS.
"""
import re
import unicodedata
from datetime import date, datetime
from html.parser import HTMLParser

import requests
import streamlit as st

LEGA_BASE = "https://www.legavolley.it"

# Regular Season SuperLega 2026/27 (si ricava dal menu del sito)
LEGA_CAMPIONATO_ID = 999

REQ_HEADERS = {"User-Agent": "Mozilla/5.0 (Cuneo Volley Performance Hub)"}

# Nomi (abbreviati, in minuscolo) delle avversarie nel campionato 2026/27
MATCH_OPPONENTS = [
    "cisterna", "civitanova", "milano", "modena", "monza", "padova",
    "perugia", "piacenza", "prata", "trent", "verona",
]

# Elenco di ripiego, usato solo per le partite che il sito non mostra più con la data
# (già giocate) o se il sito non è raggiungibile.
# Chiave: (avversaria, H = in casa / A = in trasferta)
BASE_MATCHES = {
    # girone d'andata
    ("perugia", "H"): "2026-10-18", ("milano", "A"): "2026-10-25",
    ("civitanova", "H"): "2026-11-01", ("monza", "H"): "2026-11-04",
    ("prata", "A"): "2026-11-08", ("verona", "H"): "2026-11-20",
    ("padova", "A"): "2026-11-29", ("modena", "A"): "2026-12-02",
    ("piacenza", "H"): "2026-12-06", ("cisterna", "A"): "2026-12-13",
    ("trent", "A"): "2026-12-20",
    # girone di ritorno
    ("modena", "H"): "2026-12-26", ("civitanova", "A"): "2027-01-03",
    ("milano", "H"): "2027-01-10", ("trent", "H"): "2027-01-13",
    ("verona", "A"): "2027-01-17", ("monza", "A"): "2027-01-24",
    ("prata", "H"): "2027-01-31", ("perugia", "A"): "2027-02-14",
    ("padova", "H"): "2027-02-21", ("piacenza", "A"): "2027-02-24",
    ("cisterna", "H"): "2027-02-28",
}

MATCH_DAYS = set(BASE_MATCHES.values())

_MONTHS_ABBR = {
    "jan": 1, "gen": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "mag": 5,
    "jun": 6, "giu": 6, "jul": 7, "lug": 7, "aug": 8, "ago": 8, "sep": 9,
    "set": 9, "oct": 10, "ott": 10, "nov": 11, "dec": 12, "dic": 12,
}

def _ascii_lower(text):
  text = unicodedata.normalize("NFKD", str(text))
  return text.encode("ascii", "ignore").decode().lower()


def _fetch_html(url, timeout=10):
  try:
    r = requests.get(url, headers=REQ_HEADERS, timeout=timeout)
    if r.status_code == 200:
      return r.text
  except Exception:
    pass
  return ""


class _TableParser(HTMLParser):
  """Legge le tabelle di una pagina HTML: lista di tabelle, righe, celle (testo)."""

  def __init__(self):
    super().__init__(convert_charrefs=True)
    self.tables = []
    self._stack = []
    self._row = None
    self._cell = None

  def _close_cell(self):
    if self._cell is not None and self._row is not None:
      self._row.append(" ".join("".join(self._cell).split()))
    self._cell = None

  def _close_row(self):
    self._close_cell()
    if self._row is not None and self._stack:
      self._stack[-1].append(self._row)
    self._row = None

  def handle_starttag(self, tag, attrs):
    if tag == "table":
      self._stack.append([])
    elif tag == "tr" and self._stack:
      self._close_row()
      self._row = []
    elif tag in ("td", "th") and self._row is not None:
      self._close_cell()
      self._cell = []
    elif tag == "br" and self._cell is not None:
      self._cell.append(" ")

  def handle_endtag(self, tag):
    if tag in ("td", "th"):
      self._close_cell()
    elif tag == "tr":
      self._close_row()
    elif tag == "table" and self._stack:
      self._close_row()
      self.tables.append(self._stack.pop())

  def handle_data(self, data):
    if self._cell is not None:
      self._cell.append(data)


def _html_tables(page):
  parser = _TableParser()
  try:
    parser.feed(page or "")
    parser.close()
  except Exception:
    pass
  return parser.tables


def _opp_key(name):
  n = _ascii_lower(name)
  return next((k for k in MATCH_OPPONENTS if k in n), None)


def _cuneo_from_calendar(page):
  """Partite di Cuneo dalla pagina «Calendario»: {(avversaria, H/A): 'AAAA-MM-GG'}."""
  out = {}
  for table in _html_tables(page):
    cols = None
    for row in table:
      low = [c.strip().lower() for c in row]
      if "casa" in low and "ospite" in low:
        cols = (low.index("casa"), low.index("ospite"))
        continue
      if cols is None or len(row) <= max(cols):
        continue
      home, away = row[cols[0]], row[cols[1]]
      if "cuneo" not in (home + " " + away).lower():
        continue
      m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", " ".join(row[: min(cols)]))
      if not m:
        continue  # partita senza data ufficiale
      home_is_cuneo = "cuneo" in home.lower()
      key = _opp_key(away if home_is_cuneo else home)
      if key:
        out[(key, "H" if home_is_cuneo else "A")] = (
            f"{int(m.group(3)):04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
        )
  return out


def _cuneo_from_grid(page):
  """Partite future di Cuneo dalla «Griglia Campionato» della pagina Risultati."""
  today = date.today()
  season_start = today.year if today.month >= 8 else today.year - 1
  out = {}
  for table in _html_tables(page):
    header = None
    for row in table:
      cells = [c.strip() for c in row]
      if header is None:
        if "Cuneo" in cells and "Perugia" in cells:
          header = cells
        continue
      if len(cells) < 3:
        continue

      def to_date(text):
        m = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]{3,4})\.?", text)
        month = _MONTHS_ABBR.get(m.group(2).lower()[:3]) if m else None
        if not month:
          return None
        year = season_start if month >= 8 else season_start + 1
        return f"{year:04d}-{month:02d}-{int(m.group(1)):02d}"

      ci = header.index("Cuneo")
      if cells[0] == "Cuneo":  # partite in casa di Cuneo
        for j, text in enumerate(cells):
          if j == 0 or j >= len(header):
            continue
          d, key = to_date(text), _opp_key(header[j])
          if d and key:
            out[(key, "H")] = d
      elif len(cells) > ci:  # partite in trasferta di Cuneo
        d, key = to_date(cells[ci]), _opp_key(cells[0])
        if d and key:
          out[(key, "A")] = d
  return out


def _lega_campionato_id():
  """ID del campionato (Regular Season SuperLega) dal menu del sito, con ripiego."""
  home = _fetch_html(LEGA_BASE + "/", timeout=15)
  m = re.search(
      r'href="[^"]*calendario/\?idCampionato=(\d+)"[^>]*>\s*Calendario Regular Season',
      home,
      flags=re.I,
  )
  return int(m.group(1)) if m else LEGA_CAMPIONATO_ID


@st.cache_resource
def _match_memory():
  """Ultima data nota di ogni partita: resta anche quando il sito mostra solo il risultato."""
  return dict(BASE_MATCHES)


@st.cache_data(ttl=1800, show_spinner=False)
def load_match_days():
  """Date delle partite di Cuneo dalla Lega Volley. Ritorna (date, messaggio)."""
  known = _match_memory()
  camp = _lega_campionato_id()
  cal = _cuneo_from_calendar(
      _fetch_html(f"{LEGA_BASE}/calendario/?idCampionato={camp}", timeout=25)
  )
  grid = _cuneo_from_grid(
      _fetch_html(f"{LEGA_BASE}/risultati/?IdCampionato={camp}", timeout=25)
  )
  live = {**grid, **cal}  # il calendario ufficiale ha la precedenza (anticipi e posticipi)
  known.update(live)
  days = tuple(sorted(set(known.values())))
  hhmm = datetime.now().strftime("%H:%M")
  if not live:
    msg = (
        f"sito Lega Volley non raggiungibile, uso l'elenco salvato nel codice"
        f" ({len(days)} partite)"
    )
  elif len(live) >= len(BASE_MATCHES):
    msg = f"{len(days)} partite dal sito Lega Volley (aggiornato alle {hhmm})"
  else:
    msg = (
        f"{len(days)} partite: {len(live)} dal sito Lega Volley, il resto"
        f" dall'elenco salvato (aggiornato alle {hhmm})"
    )
  return days, msg
