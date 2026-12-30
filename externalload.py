"""externalload.py — sezione External Load (Overtraq): carico esterno per sessione e ACWR.

- Legge dalla cartella data i file di Overtraq con la colonna EXTERNAL LOAD TOT
  (una riga al minuto con il totale cumulato: il carico della sessione è l'ultimo valore).
- ACWR = carico degli ultimi 7 giorni / media settimanale degli ultimi 28 giorni
  (media mobile «coupled»). I giorni senza sessione contano come zero.
- Stato: grigio = carico basso (< 0,8), verde = ok (0,8-1,3), giallo = alto (1,3-1,5),
  rosso = a rischio (> 1,5). Servono 28 giorni di dati per ogni atleta.
- Stessa grafica di DataJump: filtri laterali, scheda giocatore, riquadri e schede.
- Le date delle partite (🟠) si leggono dal sito della Lega Volley (matchdays.py);
  se non è disponibile si usa MATCH_DAYS di core.py.
"""
from core import *

try:  # date delle partite dal sito della Lega Volley (file matchdays.py)
  from matchdays import load_match_days as _load_match_days_live
except Exception:
  _load_match_days_live = None

try:  # per riusare la scheda giocatore (foto, link Lega) di DataJump, se c'è
  import datajump as _dj
except Exception:
  _dj = None

# ------------------------------------------------------------------------------
# Traduzioni inglesi di questa sezione (si sommano a quelle di core.py)
# ------------------------------------------------------------------------------
EN_STATIC.update({'Palleggiatore': 'Setter',
 'Schiacciatore': 'Outside Hitter',
 'Opposto': 'Opposite',
 'Centrale': 'Middle Blocker',
 'Libero': 'Libero',
 'Atleta': 'Athlete',
 '🏠 Torna alla Home': '🏠 Back to Home',
 '🔓 Visualizzazione: Roster Completo': '🔓 View: Full roster',
 '🔍 Filtri Selezione & Confronto': '🔍 Selection & Comparison Filters',
 'Filtra per Ruolo': 'Filter by role',
 'Seleziona Giocatori da Analizzare / Confrontare': 'Select players to analyze / compare',
 'Settimane di Lavoro': 'Training weeks',
 'Date Sedute': 'Session dates',
 '⚔️ Confronto Giocatori': '⚔️ Player comparison',
 'Data Seduta': 'Session date',
 'Giocatore': 'Player',
 '🟠 Colonna / pallino arancione = giorno di partita': '🟠 Orange column / dot = match day',
 'Settimana': 'Week',
 'Serie': 'Set',
 'Giocatori Monitorati': 'Players monitored',
 'Data': 'Date',
 'Ruolo': 'Role',
 'Altro': 'Other',
 '🔗 Vai alla scheda ufficiale su Lega Pallavolo Serie A': '🔗 Go to the official profile on Lega '
                                                          'Pallavolo Serie A',
 '📈\n\nExternal Load\n\nCarico Esterno, ACWR & Stato Atleti': '📈\n'
                                                              '\n'
                                                              'External Load\n'
                                                              '\n'
                                                              'External load, ACWR & athlete '
                                                              'status',
 '### 📈 **External Load** — Carico Esterno & ACWR': '### 📈 **External Load** — External Load & '
                                                    'ACWR',
 '⚠️ Nessun file External Load trovato. Metti i file di Overtraq (con la colonna EXTERNAL LOAD TOT) nella cartella data del repository.': '⚠️ '
                                                                                                                                          'No '
                                                                                                                                          'External '
                                                                                                                                          'Load '
                                                                                                                                          'file '
                                                                                                                                          'found. '
                                                                                                                                          'Put '
                                                                                                                                          'the '
                                                                                                                                          'Overtraq '
                                                                                                                                          'files '
                                                                                                                                          '(with '
                                                                                                                                          'the '
                                                                                                                                          'EXTERNAL '
                                                                                                                                          'LOAD '
                                                                                                                                          'TOT '
                                                                                                                                          'column) '
                                                                                                                                          'in '
                                                                                                                                          'the '
                                                                                                                                          'data '
                                                                                                                                          'folder '
                                                                                                                                          'of '
                                                                                                                                          'the '
                                                                                                                                          'repository.',
 '⚠️ Nessun dato di External Load per questo atleta.': '⚠️ No External Load data for this athlete.',
 'Carico Totale': 'Total load',
 'Carico Max Seduta': 'Max session load',
 'Carico Medio Seduta': 'Average session load',
 '🚦 Stato ACWR': '🚦 ACWR status',
 '📊 Carico Giornaliero': '📊 Daily load',
 '📈 ACWR nel Tempo': '📈 ACWR over time',
 '🗓️ Carico Settimanale': '🗓️ Weekly load',
 'Nessun dato per i filtri scelti.': 'No data for the selected filters.',
 '##### 🚦 Stato attuale di ogni atleta (ACWR, media mobile 7:28)': '##### 🚦 Current status of each '
                                                                   'athlete (ACWR, rolling average '
                                                                   '7:28)',
 'ACWR = carico degli ultimi 7 giorni ÷ media settimanale degli ultimi 28 giorni (compresa la settimana in corso, «coupled»). I giorni senza sessione contano come zero. Per ogni atleta serve un mese di dati.': 'ACWR '
                                                                                                                                                                                                                  '= '
                                                                                                                                                                                                                  'load '
                                                                                                                                                                                                                  'of '
                                                                                                                                                                                                                  'the '
                                                                                                                                                                                                                  'last '
                                                                                                                                                                                                                  '7 '
                                                                                                                                                                                                                  'days '
                                                                                                                                                                                                                  '÷ '
                                                                                                                                                                                                                  'weekly '
                                                                                                                                                                                                                  'average '
                                                                                                                                                                                                                  'of '
                                                                                                                                                                                                                  'the '
                                                                                                                                                                                                                  'last '
                                                                                                                                                                                                                  '28 '
                                                                                                                                                                                                                  'days '
                                                                                                                                                                                                                  '(including '
                                                                                                                                                                                                                  'the '
                                                                                                                                                                                                                  'current '
                                                                                                                                                                                                                  'week, '
                                                                                                                                                                                                                  '«coupled»). '
                                                                                                                                                                                                                  'Days '
                                                                                                                                                                                                                  'without '
                                                                                                                                                                                                                  'a '
                                                                                                                                                                                                                  'session '
                                                                                                                                                                                                                  'count '
                                                                                                                                                                                                                  'as '
                                                                                                                                                                                                                  'zero. '
                                                                                                                                                                                                                  'A '
                                                                                                                                                                                                                  'month '
                                                                                                                                                                                                                  'of '
                                                                                                                                                                                                                  'data '
                                                                                                                                                                                                                  'is '
                                                                                                                                                                                                                  'needed '
                                                                                                                                                                                                                  'for '
                                                                                                                                                                                                                  'each '
                                                                                                                                                                                                                  'athlete.',
 'Carico basso': 'Low load',
 'Carico ok': 'Optimal load',
 'Carico alto': 'High load',
 'Carico a rischio': 'High-risk load',
 'Dati insufficienti': 'Not enough data',
 'mancano {0} giorni di dati': '{0} more days of data needed',
 'dati al {0}': 'data as of {0}',
 'Acuto {0} · Cronico {1}': 'Acute {0} · Chronic {1}',
 'Ultima sessione': 'Last session',
 'Carico ultima sessione': 'Last session load',
 'Carico acuto (7 gg)': 'Acute load (7 d)',
 'Carico cronico (media sett.)': 'Chronic load (weekly avg)',
 'Stato': 'Status',
 '##### 🔵 Carico esterno per Data e Giocatore — ultime 7 sedute': '##### 🔵 External load by date '
                                                                  'and player — last 7 sessions',
 'Carico esterno': 'External load',
 'Nessun valore ACWR disponibile: servono almeno 28 giorni di dati per atleta.': 'No ACWR value '
                                                                                 'available: at '
                                                                                 'least 28 days of '
                                                                                 'data per athlete '
                                                                                 'are needed.',
 '##### 📈 ACWR nel Tempo': '##### 📈 ACWR over time',
 'Nessun giocatore selezionato: vedi la media della squadra. Selezionane uno o più dalla barra laterale.': 'No '
                                                                                                           'player '
                                                                                                           'selected: '
                                                                                                           'showing '
                                                                                                           'the '
                                                                                                           'team '
                                                                                                           'average. '
                                                                                                           'Select '
                                                                                                           'one '
                                                                                                           'or '
                                                                                                           'more '
                                                                                                           'from '
                                                                                                           'the '
                                                                                                           'sidebar.',
 'Media squadra': 'Team average',
 'Zona': 'Zone',
 '🟠 Linea arancione = giorno di partita': '🟠 Orange line = match day',
 'Carico cronico (media settimanale)': 'Chronic load (weekly average)',
 'Carico': 'Load',
 '##### 🔵 Carico Esterno Settimanale': '##### 🔵 Weekly external load',
 '**ACWR attuale per giocatore**': '**Current ACWR per player**',
 '**Carico totale per giocatore**': '**Total load per player**',
 'Carico totale': 'Total load'})

EN_TEMPLATES.update({'🔓 Visualizzazione Dedicata: {0}': '🔓 Dedicated view: {0}',
 'Settimana {0}': 'Week {0}',
 '{0} | Altezza: {1} cm | Classe {2}': '{0} | Height: {1} cm | Class of {2}',
 '🟠 Partite: {0}': '🟠 Matches: {0}',
 '{0} partite dal sito Lega Volley (aggiornato alle {1})': '{0} matches from the Lega Volley site '
                                                           '(updated at {1})',
 "{0} partite: {1} dal sito Lega Volley, il resto dall'elenco salvato (aggiornato alle {2})": '{0} '
                                                                                              'matches: '
                                                                                              '{1} '
                                                                                              'from '
                                                                                              'the '
                                                                                              'Lega '
                                                                                              'Volley '
                                                                                              'site, '
                                                                                              'the '
                                                                                              'rest '
                                                                                              'from '
                                                                                              'the '
                                                                                              'saved '
                                                                                              'list '
                                                                                              '(updated '
                                                                                              'at '
                                                                                              '{2})',
 "sito Lega Volley non raggiungibile, uso l'elenco salvato nel codice ({0} partite)": 'Lega Volley '
                                                                                      'site not '
                                                                                      'reachable, '
                                                                                      'using the '
                                                                                      'list saved '
                                                                                      'in the code '
                                                                                      '({0} '
                                                                                      'matches)',
 '📁 {0} file External Load · {1} sedute': '📁 {0} External Load files · {1} sessions',
 '##### Carico acuto e cronico — {0}': '##### Acute and chronic load — {0}'})
_TEMPLATES.clear()  # i modelli di frase vengono ricompilati con quelli nuovi


EXT_LOAD_COLUMN = "EXTERNAL LOAD TOT"
ACWR_ACUTE_DAYS = 7
ACWR_CHRONIC_DAYS = 28
ZONE_NAMES = ["Carico basso", "Carico ok", "Carico alto", "Carico a rischio"]
ZONE_NO_DATA = "Dati insufficienti"
# colore della casella e del testo per ogni stato
ZONE_STYLE = {
    "Carico basso": ("#9ca3af", "#111827"),
    "Carico ok": ("#22c55e", "#052e16"),
    "Carico alto": ("#facc15", "#422006"),
    "Carico a rischio": ("#ef4444", "#ffffff"),
    ZONE_NO_DATA: ("#f1f5f9", "#475569"),
}


def _extract_week_num(w_str):
  try:
    return int(str(w_str).replace("Settimana ", ""))
  except Exception:
    return 0


def _match_days():
  """Date delle partite (puntino arancione): dal sito della Lega, altrimenti MATCH_DAYS."""
  if _load_match_days_live is not None:
    try:
      return _load_match_days_live()
    except Exception:
      pass
  return tuple(sorted(MATCH_DAYS)), ""


def _player_card(p):
  """Scheda del giocatore, come in DataJump (con foto e link Lega se disponibili)."""
  role = ruoli_dict.get(p, "Atleta")
  bio = player_info.get(p, {}).get("bio", "Cuneo Volley Prima Squadra")
  photo = None
  getter = getattr(_dj, "get_player_photo", None)
  if callable(getter):
    try:
      photo = getter(p)
    except Exception:
      photo = None
  link = None
  ids_fn = getattr(_dj, "load_lega_player_ids", None)
  if callable(ids_fn):
    try:
      key = ids_fn().get(p)
      base = getattr(_dj, "LEGA_BASE", "https://www.legavolley.it")
      link = (
          f"{base}/player/{key}"
          if key
          else f"{base}/ricerca/?Search={quote(p.split()[-1])}&TipoOgg=ATL&FindAll=0"
      )
    except Exception:
      link = None
  if photo:
    pic = (
        f'<img src="{photo}" alt="{html_lib.escape(p)}" style="width:130px;height:130px;'
        "object-fit:cover;object-position:top;border-radius:50%;"
        'border:3px solid #2563eb;flex-shrink:0;">'
    )
  else:
    pic = '<div style="font-size:3.2rem;flex-shrink:0;">🛡️</div>'
  link_html = (
      f'<a href="{link}" target="_blank" '
      'style="color:#2563eb;text-decoration:none;font-weight:600;">'
      + T("🔗 Vai alla scheda ufficiale su Lega Pallavolo Serie A")
      + " &rarr;</a>"
      if link
      else ""
  )
  st.markdown(
      '<div class="player-card" style="display:flex;align-items:center;'
      'gap:24px;flex-wrap:wrap;">'
      f"{pic}<div>"
      f'<div class="player-title">{html_lib.escape(p)}</div>'
      f'<div class="player-role">{html_lib.escape(T("Ruolo"))}: {html_lib.escape(T(role))}</div>'
      '<p style="color:#475569;margin-top:8px;margin-bottom:12px;">'
      f"{html_lib.escape(T(bio))}</p>"
      f"{link_html}</div></div>",
      unsafe_allow_html=True,
  )


# ------------------------------------------------------------------------------
# Dati External Load, ACWR e caselle colorate
# ------------------------------------------------------------------------------
def acwr_zone(v):
  if pd.isna(v):
    return ZONE_NO_DATA
  if v < 0.8:
    return "Carico basso"
  if v <= 1.3:
    return "Carico ok"
  if v <= 1.5:
    return "Carico alto"
  return "Carico a rischio"


def _fmt_num(x, decimals=0):
  s = f"{float(x):,.{decimals}f}"
  if current_lang() == "it":
    s = s.replace(",", "§").replace(".", ",").replace("§", ".")
  return s


def _tf(template, *args):
  """Traduce un testo con segnaposto {0}, {1}... e poi lo compila."""
  return T(template).format(*args)


@st.cache_data(ttl=60)
def load_external_load_data(files_signature):
  """Carico esterno per atleta e giorno dai file Overtraq (colonna EXTERNAL LOAD TOT).

  Il file ha una riga al minuto con il totale cumulato della sessione: il carico
  della sessione è l'ultimo valore. Più sessioni nello stesso giorno si sommano.
  """
  frames, n_files = [], 0
  for f in [s[0] for s in files_signature]:
    try:
      temp = pd.read_csv(f, sep=";", encoding="utf-8-sig", index_col=False)
    except Exception:
      continue
    temp.columns = temp.columns.astype(str).str.strip()
    if EXT_LOAD_COLUMN not in temp.columns or "DATE" not in temp.columns:
      continue
    temp = temp.loc[:, ~temp.columns.str.startswith("Unnamed")].copy()
    n_files += 1
    frames.append(temp)
  if not frames:
    return pd.DataFrame()
  df = pd.concat(frames, ignore_index=True)
  df["ATHLETE"] = (
      df["NAME"].astype(str).str.strip() + " " + df["SURNAME"].astype(str).str.strip()
  )
  df["ROLE"] = df["ATHLETE"].map(ruoli_dict).fillna("Altro")
  df["DATE_DT"] = pd.to_datetime(
      df["DATE"].astype(str).str.strip(), errors="coerce"
  ).dt.normalize()
  df["TOT"] = pd.to_numeric(
      df[EXT_LOAD_COLUMN].astype(str).str.replace(",", ".", regex=False),
      errors="coerce",
  )
  df = df.dropna(subset=["DATE_DT", "TOT"])
  if df.empty:
    return pd.DataFrame()
  order = "DATE TIME" if "DATE TIME" in df.columns else "TIME"
  # la stessa seduta esportata due volte conta una volta sola
  df = df.drop_duplicates(subset=["ATHLETE", "DATE_DT", order])
  df = df.sort_values(["ATHLETE", "DATE_DT", order], kind="stable")
  # se il totale riparte da zero nello stesso giorno, è una nuova sessione
  drop = df.groupby(["ATHLETE", "DATE_DT"])["TOT"].diff() < -0.5
  df["SESS"] = drop.groupby([df["ATHLETE"], df["DATE_DT"]]).cumsum()
  sess = df.groupby(["ATHLETE", "ROLE", "DATE_DT", "SESS"], as_index=False)["TOT"].max()
  daily = sess.groupby(["ATHLETE", "ROLE", "DATE_DT"], as_index=False)["TOT"].sum()
  daily = daily.rename(columns={"TOT": "LOAD"})
  daily["DATE_STR"] = daily["DATE_DT"].dt.strftime("%Y-%m-%d")
  daily["WEEK"] = get_custom_week(daily["DATE_DT"])
  daily["N_FILES"] = n_files
  return daily


def compute_acwr(daily):
  """ACWR giorno per giorno: carico degli ultimi 7 giorni / media settimanale degli ultimi 28.

  Media mobile «coupled»: i 28 giorni comprendono anche la settimana in corso.
  I giorni senza sessione contano come zero. Il valore c'è solo dopo 28 giorni di storia.
  """
  if daily.empty:
    return pd.DataFrame()
  last = daily["DATE_DT"].max()
  parts = []
  for ath, g in daily.groupby("ATHLETE"):
    s = g.groupby("DATE_DT")["LOAD"].sum()
    idx = pd.date_range(s.index.min(), last, freq="D")
    s = s.reindex(idx, fill_value=0.0)
    acute = s.rolling(ACWR_ACUTE_DAYS, min_periods=ACWR_ACUTE_DAYS).sum()
    chronic = (
        s.rolling(ACWR_CHRONIC_DAYS, min_periods=ACWR_CHRONIC_DAYS).sum()
        / (ACWR_CHRONIC_DAYS / ACWR_ACUTE_DAYS)
    )
    acwr = acute / chronic.where(chronic > 0)
    parts.append(pd.DataFrame({
        "ATHLETE": ath,
        "ROLE": g["ROLE"].iloc[0],
        "DATE_DT": idx,
        "LOAD": s.values,
        "ACUTE": acute.values,
        "CHRONIC": chronic.values,
        "ACWR": acwr.values,
        "FIRST_DATE": s.index.min(),
    }))
  out = pd.concat(parts, ignore_index=True)
  out["DATE_STR"] = out["DATE_DT"].dt.strftime("%Y-%m-%d")
  out["WEEK"] = get_custom_week(out["DATE_DT"])
  out["ZONE"] = out["ACWR"].map(acwr_zone)
  return out


def status_box_html(name, role, acwr, zone, acute, chronic, as_of, missing_days):
  bg, fg = ZONE_STYLE[zone]
  value = _fmt_num(acwr, 2) if pd.notna(acwr) else "—"
  if zone == ZONE_NO_DATA:
    extra = (
        _tf("mancano {0} giorni di dati", missing_days)
        if missing_days > 0
        else _tf("dati al {0}", as_of)
    )
  else:
    extra = _tf("Acuto {0} · Cronico {1}", _fmt_num(acute), _fmt_num(chronic))
  dashed = "border:2px dashed #94a3b8;" if zone == ZONE_NO_DATA else ""
  return (
      f'<div style="background:{bg};color:{fg};border-radius:14px;padding:16px 18px;'
      f'flex:1 1 190px;max-width:250px;box-shadow:0 4px 12px rgba(0,0,0,0.10);{dashed}">'
      f'<div style="font-weight:800;font-size:1.05rem;">{html_lib.escape(name)}</div>'
      f'<div style="font-size:0.8rem;opacity:0.85;margin-bottom:6px;">{html_lib.escape(T(role))}</div>'
      f'<div style="font-size:2.1rem;font-weight:800;line-height:1.1;">{value}</div>'
      f'<div style="font-weight:700;">{html_lib.escape(T(zone))}</div>'
      f'<div style="font-size:0.78rem;opacity:0.9;margin-top:6px;">{html_lib.escape(extra)}</div>'
      "</div>"
  )


def zone_legend_html():
  ranges = {
      "Carico basso": f"< {_fmt_num(0.8, 1)}",
      "Carico ok": f"{_fmt_num(0.8, 1)} – {_fmt_num(1.3, 1)}",
      "Carico alto": f"{_fmt_num(1.3, 1)} – {_fmt_num(1.5, 1)}",
      "Carico a rischio": f"> {_fmt_num(1.5, 1)}",
  }
  chips = ""
  for z in ZONE_NAMES:
    bg, fg = ZONE_STYLE[z]
    chips += (
        f'<span style="background:{bg};color:{fg};padding:5px 12px;border-radius:999px;'
        f'font-weight:700;font-size:0.85rem;margin-right:8px;display:inline-block;'
        f'margin-bottom:6px;">{html_lib.escape(T(z))} · {html_lib.escape(ranges[z])}</span>'
    )
  return chips


# ------------------------------------------------------------------------------
# Pagina External Load
# ------------------------------------------------------------------------------
def render(allowed_athletes):
  """Pagina External Load (allowed_athletes: 'ALL' oppure l'atleta del link ?atleta=)."""
  col_h1, col_h2 = st.columns([8, 2])
  with col_h1:
    st.markdown("### 📈 **External Load** — Carico Esterno & ACWR")
  with col_h2:
    if st.button("🏠 Torna alla Home", use_container_width=True):
      st.session_state.page = "home"
      st.rerun()

  if allowed_athletes == "ALL":
    st.sidebar.success("🔓 Visualizzazione: Roster Completo")
  else:
    st.sidebar.success(f"🔓 Visualizzazione Dedicata: {allowed_athletes[0]}")

  daily_all = load_external_load_data(get_files_signature())
  if daily_all.empty:
    st.warning(
        "⚠️ Nessun file External Load trovato. Metti i file di Overtraq (con la"
        " colonna EXTERNAL LOAD TOT) nella cartella data del repository."
    )
    st.stop()

  if allowed_athletes != "ALL":
    daily_all = daily_all[daily_all["ATHLETE"].isin(allowed_athletes)]
    if daily_all.empty:
      st.warning("⚠️ Nessun dato di External Load per questo atleta.")
      st.stop()

  st.sidebar.caption(
      f"📁 {int(daily_all['N_FILES'].iloc[0])} file External Load · "
      f"{daily_all['DATE_STR'].nunique()} sedute"
  )
  match_days, match_info = _match_days()
  match_days_set = set(match_days)
  if match_info:
    st.sidebar.caption(f"🟠 Partite: {match_info}")

  acwr_all = compute_acwr(daily_all)

  st.sidebar.divider()
  st.sidebar.header("🔍 Filtri Selezione & Confronto")
  ruoli_list = sorted(list(set(daily_all["ROLE"].unique())))
  selected_roles = st.sidebar.multiselect("Filtra per Ruolo", ruoli_list)
  df_f = daily_all.copy()
  ac_f = acwr_all.copy()
  if selected_roles:
    df_f = df_f[df_f["ROLE"].isin(selected_roles)]
    ac_f = ac_f[ac_f["ROLE"].isin(selected_roles)]

  giocatori_list = sorted(df_f["ATHLETE"].unique())
  selected_players = st.sidebar.multiselect(
      "Seleziona Giocatori da Analizzare / Confrontare", giocatori_list
  )
  if selected_players:
    df_f = df_f[df_f["ATHLETE"].isin(selected_players)]
    ac_f = ac_f[ac_f["ATHLETE"].isin(selected_players)]

  unique_weeks = sorted(
      [w for w in df_f["WEEK"].unique() if pd.notna(w)],
      key=_extract_week_num,
      reverse=True,
  )
  selected_weeks = st.sidebar.multiselect("Settimane di Lavoro", unique_weeks)
  if selected_weeks:
    df_f = df_f[df_f["WEEK"].isin(selected_weeks)]
    ac_f = ac_f[ac_f["WEEK"].isin(selected_weeks)]

  sessioni_list = sorted(
      [d for d in df_f["DATE_STR"].unique() if pd.notna(d)], reverse=True
  )
  selected_sessions = st.sidebar.multiselect("Date Sedute", sessioni_list)
  if selected_sessions:
    df_f = df_f[df_f["DATE_STR"].isin(selected_sessions)]
    ac_f = ac_f[ac_f["DATE_STR"].isin(selected_sessions)]

  single_player_target = (
      selected_players[0]
      if selected_players and len(selected_players) == 1
      else (allowed_athletes[0] if allowed_athletes != "ALL" else None)
  )
  if single_player_target:
    _player_card(single_player_target)

  c1, c2, c3, c4 = st.columns(4)
  c1.metric("Carico Totale", _fmt_num(df_f["LOAD"].sum()) if not df_f.empty else "0")
  c2.metric("Carico Max Seduta", _fmt_num(df_f["LOAD"].max()) if not df_f.empty else "0")
  c3.metric("Carico Medio Seduta", _fmt_num(df_f["LOAD"].mean()) if not df_f.empty else "0")
  c4.metric(
      "Giocatori Monitorati",
      f"{df_f['ATHLETE'].nunique() if not df_f.empty else 0}",
  )

  st.divider()

  tab_stato, tab_giorno, tab_trend, tab_sett, tab_conf = st.tabs([
      "🚦 Stato ACWR",
      "📊 Carico Giornaliero",
      "📈 ACWR nel Tempo",
      "🗓️ Carico Settimanale",
      "⚔️ Confronto Giocatori",
  ])

  # --- Stato attuale: una casella colorata per atleta ---------------------------
  with tab_stato:
    if ac_f.empty:
      st.info("Nessun dato per i filtri scelti.")
    else:
      st.markdown("##### 🚦 Stato attuale di ogni atleta (ACWR, media mobile 7:28)")
      st.markdown(zone_legend_html(), unsafe_allow_html=True)
      latest = (
          ac_f.sort_values("DATE_DT").groupby("ATHLETE", as_index=False).tail(1)
      )
      latest = latest.assign(_k=latest["ACWR"].fillna(-1)).sort_values(
          ["_k", "ATHLETE"], ascending=[False, True]
      )
      boxes = ""
      for _, r in latest.iterrows():
        have = (r["DATE_DT"] - r["FIRST_DATE"]).days + 1
        boxes += status_box_html(
            r["ATHLETE"], r["ROLE"], r["ACWR"], r["ZONE"], r["ACUTE"], r["CHRONIC"],
            r["DATE_STR"], max(0, ACWR_CHRONIC_DAYS - have),
        )
      st.markdown(
          f'<div style="display:flex;flex-wrap:wrap;gap:14px;margin:10px 0 20px 0;">{boxes}</div>',
          unsafe_allow_html=True,
      )
      st.caption(
          "ACWR = carico degli ultimi 7 giorni ÷ media settimanale degli ultimi 28"
          " giorni (compresa la settimana in corso, «coupled»). I giorni senza"
          " sessione contano come zero. Per ogni atleta serve un mese di dati."
      )

      last_sess = df_f.sort_values("DATE_DT").groupby("ATHLETE").tail(1).set_index("ATHLETE")
      table = pd.DataFrame({
          "Atleta": latest["ATHLETE"].values,
          "Ruolo": latest["ROLE"].values,
          "Ultima sessione": [
              last_sess["DATE_STR"].get(a, "—") for a in latest["ATHLETE"]
          ],
          "Carico ultima sessione": [
              round(float(last_sess["LOAD"].get(a, 0.0)), 1) for a in latest["ATHLETE"]
          ],
          "Carico acuto (7 gg)": latest["ACUTE"].round(1).values,
          "Carico cronico (media sett.)": latest["CHRONIC"].round(1).values,
          "ACWR": latest["ACWR"].round(2).values,
          "Stato": latest["ZONE"].values,
      })
      st.dataframe(table, use_container_width=True, hide_index=True)

  # --- Carico per data e giocatore (ultime 7 sedute) -----------------------------
  with tab_giorno:
    if not df_f.empty:
      st.markdown("##### 🔵 Carico esterno per Data e Giocatore — ultime 7 sedute")
      ultime_date = sorted(df_f["DATE_STR"].unique())[-7:]
      d7 = df_f[df_f["DATE_STR"].isin(ultime_date)].copy()
      match_dates = pd.DataFrame(
          {"DATE_STR": sorted(set(d7["DATE_STR"]) & match_days_set)}
      )
      bars_ext = (
          alt.Chart(d7)
          .mark_bar()
          .encode(
              x=alt.X("DATE_STR:N", title="Data Seduta"),
              y=alt.Y("LOAD:Q", title="Carico esterno"),
              color=alt.Color("ATHLETE:N", title="Giocatore"),
              tooltip=[
                  "DATE_STR",
                  "ATHLETE",
                  alt.Tooltip("LOAD:Q", title="Carico esterno", format=".1f"),
              ],
          )
      )
      if match_dates.empty:
        chart_ext = bars_ext.properties(height=380)
      else:
        match_bg_ext = (
            alt.Chart(match_dates)
            .mark_rect(color="#f97316", opacity=0.2)
            .encode(
                x=alt.X("DATE_STR:N", title="Data Seduta"),
                y=alt.value(0),
                y2=alt.value(380),
            )
        )
        chart_ext = alt.layer(match_bg_ext, bars_ext).properties(height=380)
      st.altair_chart(chart_ext, use_container_width=True)
      st.caption("🟠 Colonna / pallino arancione = giorno di partita")

  # --- ACWR nel tempo con le fasce colorate -----------------------------------
  with tab_trend:
    valid = ac_f.dropna(subset=["ACWR"])
    if valid.empty:
      st.info(
          "Nessun valore ACWR disponibile: servono almeno 28 giorni di dati per atleta."
      )
    else:
      st.markdown("##### 📈 ACWR nel Tempo")
      if selected_players or allowed_athletes != "ALL":
        trend = valid[["ATHLETE", "DATE_DT", "ACWR"]]
      else:
        trend = valid.groupby("DATE_DT", as_index=False)["ACWR"].mean()
        trend["ATHLETE"] = "Media squadra"
        st.caption(
            "Nessun giocatore selezionato: vedi la media della squadra."
            " Selezionane uno o più dalla barra laterale."
        )
      ymax = max(2.0, round(float(trend["ACWR"].max()) + 0.2, 1))
      zones_df = pd.DataFrame({
          "y0": [0.0, 0.8, 1.3, 1.5],
          "y1": [0.8, 1.3, 1.5, ymax],
          "Zona": ZONE_NAMES,
      })
      yscale = alt.Scale(domain=[0, ymax])
      bands = (
          alt.Chart(zones_df)
          .mark_rect(opacity=0.28)
          .encode(
              y=alt.Y("y0:Q", scale=yscale, title="ACWR"),
              y2="y1:Q",
              color=alt.Color(
                  "Zona:N",
                  title=None,
                  scale=alt.Scale(
                      domain=ZONE_NAMES,
                      range=[ZONE_STYLE[z][0] for z in ZONE_NAMES],
                  ),
                  legend=alt.Legend(orient="bottom"),
              ),
          )
      )
      lines = (
          alt.Chart(trend)
          .mark_line(point=True, strokeWidth=2)
          .encode(
              x=alt.X("DATE_DT:T", title="Data", axis=alt.Axis(format="%d/%m")),
              y=alt.Y("ACWR:Q", scale=yscale, title="ACWR"),
              color=alt.Color("ATHLETE:N", title="Giocatore"),
              tooltip=[
                  "ATHLETE",
                  alt.Tooltip("DATE_DT:T", title="Data", format="%d/%m/%Y"),
                  alt.Tooltip("ACWR:Q", title="ACWR", format=".2f"),
              ],
          )
      )
      layers = [bands, lines]
      m_dates = pd.DataFrame({"DATE_DT": pd.to_datetime(sorted(match_days_set))})
      m_dates = m_dates[
          (m_dates["DATE_DT"] >= trend["DATE_DT"].min())
          & (m_dates["DATE_DT"] <= trend["DATE_DT"].max())
      ]
      if not m_dates.empty:
        layers.append(
            alt.Chart(m_dates)
            .mark_rule(color="#f97316", strokeDash=[4, 4], strokeWidth=2)
            .encode(x="DATE_DT:T")
        )
      st.altair_chart(
          alt.layer(*layers).resolve_scale(color="independent").properties(height=420),
          use_container_width=True,
      )
      st.caption("🟠 Linea arancione = giorno di partita")

      if single_player_target:
        g = valid[valid["ATHLETE"] == single_player_target]
        st.markdown(f"##### Carico acuto e cronico — {single_player_target}")
        acute_chronic = pd.concat([
            g[["DATE_DT"]].assign(Serie="Carico acuto (7 gg)", Valore=g["ACUTE"].values),
            g[["DATE_DT"]].assign(
                Serie="Carico cronico (media settimanale)", Valore=g["CHRONIC"].values
            ),
        ])
        st.altair_chart(
            alt.Chart(acute_chronic)
            .mark_line(point=True, strokeWidth=2)
            .encode(
                x=alt.X("DATE_DT:T", title="Data", axis=alt.Axis(format="%d/%m")),
                y=alt.Y("Valore:Q", title="Carico", scale=alt.Scale(zero=False)),
                color=alt.Color("Serie:N", title=None, legend=alt.Legend(orient="bottom")),
                tooltip=[
                    alt.Tooltip("DATE_DT:T", title="Data", format="%d/%m/%Y"),
                    "Serie",
                    alt.Tooltip("Valore:Q", title="Carico", format=".1f"),
                ],
            )
            .properties(height=320),
            use_container_width=True,
        )

  # --- Carico settimanale ----------------------------------------------------------
  with tab_sett:
    if not df_f.empty:
      st.markdown("##### 🔵 Carico Esterno Settimanale")
      weekly_ext = df_f.groupby(["ATHLETE", "WEEK"], as_index=False)["LOAD"].sum()
      week_order = sorted(weekly_ext["WEEK"].unique(), key=_extract_week_num)
      st.altair_chart(
          alt.Chart(weekly_ext)
          .mark_bar()
          .encode(
              x=alt.X("WEEK:N", sort=week_order, title="Settimana"),
              y=alt.Y("LOAD:Q", title="Carico esterno"),
              color=alt.Color("ATHLETE:N", title="Giocatore"),
              tooltip=[
                  "WEEK",
                  "ATHLETE",
                  alt.Tooltip("LOAD:Q", title="Carico esterno", format=".1f"),
              ],
          )
          .properties(height=380),
          use_container_width=True,
      )

  # --- Confronto tra giocatori ----------------------------------------------------
  with tab_conf:
    if not ac_f.empty:
      col_a, col_b = st.columns(2)
      latest_c = ac_f.sort_values("DATE_DT").groupby("ATHLETE", as_index=False).tail(1)
      latest_c = latest_c.dropna(subset=["ACWR"])
      with col_a:
        st.write("**ACWR attuale per giocatore**")
        if latest_c.empty:
          st.info("Nessun valore ACWR disponibile: servono almeno 28 giorni di dati per atleta.")
        else:
          st.altair_chart(
              alt.Chart(latest_c)
              .mark_bar()
              .encode(
                  x=alt.X("ATHLETE:N", sort="-y", title="Giocatore"),
                  y=alt.Y("ACWR:Q", title="ACWR"),
                  color=alt.Color(
                      "ZONE:N",
                      title=None,
                      scale=alt.Scale(
                          domain=ZONE_NAMES,
                          range=[ZONE_STYLE[z][0] for z in ZONE_NAMES],
                      ),
                      legend=alt.Legend(orient="bottom"),
                  ),
                  tooltip=[
                      "ATHLETE",
                      alt.Tooltip("ACWR:Q", title="ACWR", format=".2f"),
                      alt.Tooltip("ZONE:N", title="Stato"),
                  ],
              )
              .properties(height=350),
              use_container_width=True,
          )
      with col_b:
        st.write("**Carico totale per giocatore**")
        tot_df = df_f.groupby("ATHLETE", as_index=False)["LOAD"].sum()
        st.altair_chart(
            alt.Chart(tot_df)
            .mark_bar(color="#2563eb")
            .encode(
                x=alt.X("ATHLETE:N", sort="-y", title="Giocatore"),
                y=alt.Y("LOAD:Q", title="Carico totale"),
                tooltip=[
                    "ATHLETE",
                    alt.Tooltip("LOAD:Q", title="Carico totale", format=".1f"),
                ],
            )
            .properties(height=350),
            use_container_width=True,
        )
