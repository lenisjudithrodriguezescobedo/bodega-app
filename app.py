import re
import gspread
import pandas as pd
import streamlit as st

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA Y ESTILOS CSS
# ==========================================
st.set_page_config(
    page_title="Bodega",
    page_icon="🛍️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
    /* Forzar esquema claro siempre, ignorando modo oscuro de Chrome */
    :root {
        color-scheme: light !important;
    }
    .stApp {
        background-color: #fdf2f8 !important;
        color: #3b1d2e !important;
    }
    /* Forzar texto oscuro legible en etiquetas, párrafos y campos */
    .stApp p, .stApp span, .stApp label, .stApp div,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMarkdownContainer"] p {
        color: #3b1d2e !important;
    }
    /* Campos de texto y listas desplegables */
    input, textarea, select,
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div {
        background-color: #ffffff !important;
        color: #3b1d2e !important;
        -webkit-text-fill-color: #3b1d2e !important;
        border-color: #f472b6 !important;
    }
    /* Menú de navegación superior (persistente) */
    div[role="radiogroup"] {
        gap: 6px !important;
        flex-wrap: wrap !important;
    }
    /* Botones normales */
    div.stButton > button,
    div[data-testid="stPopover"] > button {
        background-color: #fff5f9 !important;
        color: #6d2858 !important;
        border: 1px solid #f472b6 !important;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.25rem 0.5rem !important;
        min-height: 2.2rem !important;
    }
    /* Botón principal (Guardar / Agregar) */
    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button {
        background-color: #be185d !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px;
    }
    div.stButton > button[kind="primary"] p,
    div.stFormSubmitButton > button p {
        color: #ffffff !important;
    }
    header[data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    #MainMenu,
    footer {
        display: none !important;
        visibility: hidden !important;
    }
    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 2.5rem !important;
    }
    /* Banner superior femenino (ciruela y rosa frambuesa) */
    .banner {
        background: linear-gradient(135deg, #6d2858 0%, #9d174d 100%);
        color: #ffffff !important;
        padding: 16px 20px;
        border-radius: 18px;
        margin-bottom: 14px;
        border-bottom: 5px solid #f472b6;
        box-shadow: 0 4px 14px rgba(157, 23, 77, 0.22);
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .banner-icon {
        background-color: rgba(255, 255, 255, 0.18);
        border: 1px solid rgba(251, 207, 232, 0.6);
        width: 44px;
        height: 44px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 22px;
        flex-shrink: 0;
    }
    .banner-title {
        font-size: 22px;
        font-weight: 800;
        margin: 0;
        color: #ffffff !important;
    }
    .stApp .banner,
    .stApp .banner p,
    .stApp .banner .banner-title,
    .stApp [data-testid="stMarkdownContainer"] .banner-title {
        color: #ffffff !important;
    }
    /* Tarjeta blanca para productos de 1 sola medida */
    [data-testid="stVerticalBlockBorderWrapper"],
    div[class*="st-key-card_"] {
        background-color: #ffffff !important;
        border: 1px solid #f9a8d4 !important;
        border-top: 5px solid #9d174d !important;
        border-radius: 16px !important;
        padding: 14px 16px !important;
        margin-bottom: 14px !important;
        box-shadow: 0 6px 14px rgba(157, 23, 77, 0.08) !important;
    }
    /* Estilo del desplegable (expander) para productos con varias medidas */
    div[data-testid="stExpander"] {
        background-color: #ffffff !important;
        border: 1px solid #f9a8d4 !important;
        border-top: 5px solid #9d174d !important;
        border-radius: 16px !important;
        margin-bottom: 14px !important;
        box-shadow: 0 6px 14px rgba(157, 23, 77, 0.08) !important;
        overflow: hidden;
    }
    div[data-testid="stExpander"] summary {
        background-color: #ffffff !important;
        padding: 12px 14px !important;
        font-weight: 700 !important;
        color: #500724 !important;
    }
    div[data-testid="stExpander"] summary p {
        font-size: 16px !important;
        font-weight: 800 !important;
        color: #500724 !important;
    }
    div[data-testid="stExpanderDetails"] {
        background-color: #ffffff !important;
        padding: 0 14px 14px 14px !important;
    }
    .group-title {
        font-size: 19px;
        font-weight: 800;
        color: #500724 !important;
        margin: 0;
    }
    .group-meta {
        font-size: 12px;
        color: #6b4c5e !important;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 6px;
        margin-bottom: 8px;
    }
    .chip-prov {
        background: #fce7f3;
        color: #9d174d !important;
        padding: 2px 9px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 700;
    }
    .chip-falta {
        background: #fff1f2;
        color: #e11d48 !important;
        border: 1px solid #fda4af;
        padding: 1px 6px;
        border-radius: 8px;
        font-size: 11px;
        font-weight: 700;
        margin-left: 4px;
    }
    .var-price {
        font-size: 17px;
        font-weight: 800;
        color: #be185d !important;
        white-space: nowrap;
    }
    .calc-line {
        font-size: 12px;
        color: #831843 !important;
        background: #fce7f3;
        border-radius: 8px;
        padding: 4px 8px;
        margin-top: 2px;
        margin-bottom: 6px;
    }
    hr {
        margin: 8px 0 !important;
        border-color: #fbcfe8 !important;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ==========================================
# 2. CONSTANTES, CONEXIÓN Y UTILIDADES
# ==========================================
CATEGORIAS = [
    "Bebidas / Gaseosas",
    "Abarrotes / Desayuno",
    "Condimentos / Salsas",
    "Carnes / Pollo",
    "Golosinas / Snacks",
    "Helados",
    "Higiene / Limpieza",
    "Regalos / Juguetes / Otros",
]

PROVEEDORES_BASE = [
    "Coca-Cola",
    "Kr",
    "Chisitos y bizcochos",
    "Mercado",
]
OPCION_OTRO_PROV = "+ Otro proveedor (escribir)"


@st.cache_resource
def conectar_sheets():
  credenciales = dict(st.secrets["gcp_service_account"])
  gc = gspread.service_account_from_dict(credenciales)
  return gc.open("DB_Bodega")


def parse_precio(valor):
  try:
    txt = str(valor).replace("S/", "").replace(",", ".").strip()
    return round(float(txt), 2)
  except (ValueError, TypeError):
    return 0.0


def fmt_soles(valor):
  return f"S/ {parse_precio(valor):.2f}"


def clave_orden_tamano(unidad_txt):
  u = str(unidad_txt).strip().lower()
  match = re.search(r"(\d+(?:[.,]\d+)?)", u)
  if match:
    num = float(match.group(1).replace(",", "."))
    if any(p in u for p in ["litro", "lt"]) or re.search(
        r"\b\d+(?:[.,]\d+)?\s*l\b", u
    ):
      return (0, num * 1000, u)
    if any(p in u for p in ["ml", "cc"]):
      return (0, num, u)
    if any(p in u for p in ["kilo", "kg"]):
      return (1, num * 1000, u)
    if any(p in u for p in ["gramo", "gr"]) or re.search(
        r"\b\d+(?:[.,]\d+)?\s*g\b", u
    ):
      return (1, num, u)
    return (2, num, u)

  if "personal" in u or "chico" in u or "peque" in u:
    return (0, 250, u)
  if "media" in u or "mediano" in u or "medio" in u:
    return (0, 500, u)
  if "kilo" in u or "kg" in u:
    return (1, 1000, u)
  if "litro" in u:
    return (0, 1000, u)
  if "grande" in u or "familiar" in u or "gordita" in u:
    return (2, 1500, u)
  return (3, 0, u)


def obtener_lista_proveedores(df_actual):
  ocultos = {
      p.lower() for p in st.session_state.get("proveedores_ocultos", [])
  }
  agregados = st.session_state.get("proveedores_extra", [])

  lista = []
  vistos = set()

  def agregar(nombre):
    n = str(nombre).strip()
    if n and n.lower() not in vistos and n.lower() not in ocultos:
      lista.append(n)
      vistos.add(n.lower())

  for p in PROVEEDORES_BASE:
    agregar(p)
  for p in agregados:
    agregar(p)
  if not df_actual.empty and "proveedor" in df_actual.columns:
    for p in sorted(df_actual["proveedor"].astype(str).unique().tolist()):
      agregar(p)

  if not lista:
    lista.append("Mercado")
  return lista


def existe_duplicado(df_actual, nombre, unidad, excluir_idx=None):
  if df_actual.empty:
    return False
  nom_k = str(nombre).strip().lower()
  uni_k = str(unidad).strip().lower()
  for i, r in df_actual.iterrows():
    if excluir_idx is not None and i == excluir_idx:
      continue
    r_nom = str(r.get("nombre", "")).strip().lower()
    r_uni = str(r.get("unidad", "")).strip().lower()
    if r_nom == nom_k and r_uni == uni_k:
      return True
  return False


def cargar_productos(ws):
  datos = ws.get_all_records()
  if not datos:
    return pd.DataFrame(
        columns=[
            "nombre",
            "categoria",
            "proveedor",
            "unidad",
            "precio_venta",
            "falta_pedir",
        ]
    )
  return pd.DataFrame(datos)


def avisar_y_recargar(mensaje):
  st.session_state["mensaje_ok"] = mensaje
  st.rerun()


def renderizar_filas_medidas(grupo_df, nombre_mostrar):
  """Dibuja las filas de medidas/precios dentro de una tarjeta o desplegable."""
  for idx_fila, (_, row) in enumerate(grupo_df.iterrows()):
    if idx_fila > 0:
      st.divider()

    fila_excel = int(row["_fila_excel"])
    unidad = str(row.get("unidad", "Unidad"))
    precio = parse_precio(row.get("precio_venta", 0))
    falta = str(row.get("falta_pedir", "NO")).strip().upper() == "SI"
    es_kilo = "kilo" in unidad.lower() or "kg" in unidad.lower()
    badge = '<span class="chip-falta">Pedir</span>' if falta else ""

    c_med, c_pre, c_btn = st.columns(
        [2.6, 1.6, 0.8], vertical_alignment="center"
    )
    with c_med:
      st.markdown(f"**{unidad}** {badge}", unsafe_allow_html=True)
    with c_pre:
      st.markdown(
          f'<span class="var-price">{fmt_soles(precio)}</span>',
          unsafe_allow_html=True,
      )
    with c_btn:
      if not falta:
        if st.button(
            "🛒",
            key=f"ped_{fila_excel}",
            help="Agregar a lista de pedidos",
            use_container_width=True,
        ):
          ws_prod.update_cell(fila_excel, 6, "SI")
          avisar_y_recargar(
              f"Añadido a pedidos: {nombre_mostrar} ({unidad})."
          )
      else:
        if st.button(
            "✅",
            key=f"ok_{fila_excel}",
            help="Quitar de lista de pedidos",
            use_container_width=True,
        ):
          ws_prod.update_cell(fila_excel, 6, "NO")
          avisar_y_recargar(
              f"Quitado de pedidos: {nombre_mostrar} ({unidad})."
          )

    if es_kilo:
      p_cuarto = precio * 0.25
      p_medio = precio * 0.50
      p_tres = precio * 0.75
      c_k1, c_k2 = st.columns([2.5, 1], vertical_alignment="center")
      with c_k1:
        st.markdown(
            f'<div class="calc-line">'
            f"<b>1/4:</b> {fmt_soles(p_cuarto)} &nbsp;|&nbsp; "
            f"<b>1/2:</b> {fmt_soles(p_medio)} &nbsp;|&nbsp; "
            f"<b>3/4:</b> {fmt_soles(p_tres)}"
            f"</div>",
            unsafe_allow_html=True,
        )
      with c_k2:
        with st.popover("⚖️ S/", use_container_width=True):
          monto = st.number_input(
              "Monto (S/)",
              min_value=0.5,
              value=2.0,
              step=0.5,
              key=f"m_{fila_excel}",
          )
          if precio > 0:
            gramos = (monto / precio) * 1000
            st.success(f"**{gramos:.0f} g**")


try:
  sh = conectar_sheets()
  ws_prod = sh.worksheet("Productos")
  df = cargar_productos(ws_prod)
except Exception as e:
  st.error(f"Error conectando a DB_Bodega: {e}")
  st.stop()

if "proveedores_ocultos" not in st.session_state:
  st.session_state["proveedores_ocultos"] = []
if "proveedores_extra" not in st.session_state:
  st.session_state["proveedores_extra"] = []
if "pagina_actual" not in st.session_state:
  st.session_state["pagina_actual"] = "🔍 Precios"

lista_provs = obtener_lista_proveedores(df)


# ==========================================
# 3. BANNER SUPERIOR Y NAVEGACIÓN PERSISTENTE
# ==========================================
st.markdown(
    '<div class="banner"><div class="banner-icon">🛍️</div><p class="banner-title">Control de Bodega</p></div>',
    unsafe_allow_html=True,
)

pagina = st.radio(
    "Navegación",
    ["🔍 Precios", "📋 Pedidos", "✏️ Editar / Nuevo"],
    horizontal=True,
    label_visibility="collapsed",
    key="pagina_actual",
)

if "mensaje_ok" in st.session_state and st.session_state["mensaje_ok"]:
  st.success(st.session_state.pop("mensaje_ok"))

st.divider()


# ==========================================
# 4. PÁGINA 1: BUSCADOR DE PRECIOS
# ==========================================
if pagina == "🔍 Precios":
  col_b1, col_b2 = st.columns([2, 1.3])
  with col_b1:
    busqueda = st.text_input(
        "Buscar",
        placeholder="Buscar producto...",
        label_visibility="collapsed",
    )
  with col_b2:
    cats_en_hoja = (
        df["categoria"].astype(str).str.strip().unique().tolist()
        if not df.empty
        else []
    )
    categorias_disp = ["Todas"] + sorted(
        list(set(CATEGORIAS + [c for c in cats_en_hoja if c]))
    )
    cat_sel = st.selectbox(
        "Categoría",
        categorias_disp,
        label_visibility="collapsed",
    )

  solo_faltantes = st.toggle("Solo faltantes", value=False)
  st.caption(
      "Toca la flechita para desplegar o juntar medidas. Usa **🛒** para pedir"
      " o **✅** para quitar."
  )

  if not df.empty:
    df_filt = df.copy()
    df_filt["_fila_excel"] = df_filt.index + 2
    df_filt["_grupo"] = df_filt["nombre"].astype(str).str.strip().str.lower()

    if busqueda.strip():
      b = busqueda.strip().lower()
      df_filt = df_filt[
          df_filt["nombre"].astype(str).str.lower().str.contains(b, na=False)
          | df_filt["unidad"].astype(str).str.lower().str.contains(b, na=False)
          | df_filt["proveedor"]
          .astype(str)
          .str.lower()
          .str.contains(b, na=False)
      ]
    if cat_sel != "Todas":
      df_filt = df_filt[df_filt["categoria"].astype(str) == cat_sel]
    if solo_faltantes:
      df_filt = df_filt[
          df_filt["falta_pedir"].astype(str).str.strip().str.upper() == "SI"
      ]

    if df_filt.empty:
      st.info("Sin resultados.")
    else:
      for g_idx, (_, grupo_df) in enumerate(
          df_filt.groupby("_grupo", sort=False)
      ):
        grupo_df = grupo_df.copy()
        grupo_df["_orden"] = grupo_df["unidad"].apply(clave_orden_tamano)
        grupo_df = grupo_df.sort_values(by="_orden")

        primera = grupo_df.iloc[0]
        nombre_mostrar = str(primera.get("nombre", "")).strip()
        categoria = str(primera.get("categoria", "-"))
        proveedor = str(primera.get("proveedor", "Mercado"))
        cantidad_medidas = len(grupo_df)

        # Si tiene varias medidas, usar un desplegable (expander) con flechita
        if cantidad_medidas > 1:
          precios = grupo_df["precio_venta"].apply(parse_precio)
          p_min = precios.min()
          p_max = precios.max()
          rango_txt = (
              fmt_soles(p_min)
              if p_min == p_max
              else f"{fmt_soles(p_min)} - {fmt_soles(p_max)}"
          )
          hay_falta = (
              grupo_df["falta_pedir"]
              .astype(str)
              .str.strip()
              .str.upper()
              .eq("SI")
              .any()
          )
          marca_falta = " 🔴" if hay_falta else ""
          titulo_exp = (
              f"{nombre_mostrar} ({cantidad_medidas} medidas) — {rango_txt}{marca_falta}"
          )
          # Si se está buscando texto o filtrando solo faltantes, se abre automáticamente
          abrir_auto = bool(busqueda.strip()) or solo_faltantes

          with st.expander(titulo_exp, expanded=abrir_auto):
            st.markdown(
                f'<div class="group-meta">'
                f"<span>{categoria}</span>"
                f'<span class="chip-prov">{proveedor}</span>'
                f"</div>",
                unsafe_allow_html=True,
            )
            renderizar_filas_medidas(grupo_df, nombre_mostrar)
        else:
          # Si tiene 1 sola medida, tarjeta directa sin desplegable
          with st.container(border=True, key=f"card_{g_idx}"):
            st.markdown(
                f'<p class="group-title">{nombre_mostrar}</p>'
                f'<div class="group-meta">'
                f"<span>{categoria}</span>"
                f'<span class="chip-prov">{proveedor}</span>'
                f"</div>",
                unsafe_allow_html=True,
            )
            renderizar_filas_medidas(grupo_df, nombre_mostrar)
  else:
    st.info("No hay productos registrados.")


# ==========================================
# 5. PÁGINA 2: LISTA DE PEDIDOS POR PROVEEDOR
# ==========================================
elif pagina == "📋 Pedidos":
  if not df.empty:
    faltantes = df[df["falta_pedir"].astype(str).str.strip().str.upper() == "SI"]
    if faltantes.empty:
      st.success("Sin faltantes pendientes.")
    else:
      proveedores = sorted(faltantes["proveedor"].astype(str).unique().tolist())
      for prov in proveedores:
        items_prov = faltantes[faltantes["proveedor"].astype(str) == prov]
        with st.expander(f"🚚 {prov} ({len(items_prov)})", expanded=True):
          texto_wa = f"Pedido para *{prov}*:\n"
          for _, r in items_prov.iterrows():
            st.write(f"• **{r['nombre']}** — {r['unidad']}")
            texto_wa += f"- {r['nombre']} ({r['unidad']})\n"

          st.code(texto_wa, language="text")

          if st.button(
              f"Limpiar {prov}",
              key=f"limpiar_{prov}",
              use_container_width=True,
          ):
            for idx_df in items_prov.index:
              ws_prod.update_cell(idx_df + 2, 6, "NO")
            avisar_y_recargar(f"Lista de faltantes limpiada para {prov}.")
  else:
    st.info("Sin datos.")


# ==========================================
# 6. PÁGINA 3: EDITAR / NUEVO / ELIMINAR / PROVEEDORES
# ==========================================
elif pagina == "✏️ Editar / Nuevo":
  modo = st.radio(
      "Acción",
      ["Editar", "Nuevo", "Eliminar", "Proveedores"],
      horizontal=True,
      label_visibility="collapsed",
      key="modo_crud",
  )

  if modo == "Editar" and not df.empty:
    opciones = [
        f"{r['nombre']} ({r['unidad']}) — {fmt_soles(r['precio_venta'])}"
        for _, r in df.iterrows()
    ]
    elegido_idx = st.selectbox(
        "Producto y medida:",
        range(len(opciones)),
        format_func=lambda x: opciones[x],
    )
    fila_sel = df.iloc[elegido_idx]
    nombre_sel = str(fila_sel.get("nombre", "")).strip()
    cat_act = str(fila_sel.get("categoria", "")).strip()
    precio_act = parse_precio(fila_sel.get("precio_venta", 0))
    prov_act = str(fila_sel.get("proveedor", "")).strip()

    idx_cat_act = CATEGORIAS.index(cat_act) if cat_act in CATEGORIAS else 0
    nueva_cat = st.selectbox(
        "Categoría:",
        CATEGORIAS,
        index=idx_cat_act,
        key=f"ed_cat_{elegido_idx}",
    )

    opciones_prov_edit = lista_provs + [OPCION_OTRO_PROV]
    idx_prov_act = (
        opciones_prov_edit.index(prov_act)
        if prov_act in opciones_prov_edit
        else 0
    )

    nueva_med = st.text_input(
        "Medida / Presentación (ej. 500 ml, 1 L, Kilo, Sobre):",
        value=str(fila_sel.get("unidad", "")),
        key=f"ed_med_{elegido_idx}",
    ).strip()
    nuevo_p_txt = st.text_input(
        "Precio (S/) usando punto:",
        value=f"{precio_act:.2f}",
        key=f"ed_pre_{elegido_idx}",
    )
    prov_sel_edit = st.selectbox(
        "Proveedor:",
        opciones_prov_edit,
        index=idx_prov_act,
        key=f"ed_prov_{elegido_idx}",
    )
    prov_otro_edit = ""
    if prov_sel_edit == OPCION_OTRO_PROV:
      prov_otro_edit = st.text_input(
          "Escribe el nombre del nuevo proveedor:",
          key=f"ed_prov_otro_{elegido_idx}",
      ).strip()

    if st.button("Guardar cambios", type="primary", use_container_width=True):
      nuevo_prov = (
          prov_otro_edit
          if prov_sel_edit == OPCION_OTRO_PROV
          else prov_sel_edit
      )
      if not nueva_med or not nuevo_prov:
        st.warning("Completa la medida y el proveedor.")
      elif existe_duplicado(
          df, nombre_sel, nueva_med, excluir_idx=elegido_idx
      ):
        st.warning(
            f"Ya existe otro registro de **{nombre_sel}** con la medida"
            f" **{nueva_med}**."
        )
      else:
        if nuevo_prov in st.session_state["proveedores_ocultos"]:
          st.session_state["proveedores_ocultos"].remove(nuevo_prov)
        nuevo_p = parse_precio(nuevo_p_txt)
        ws_prod.update_cell(elegido_idx + 2, 2, nueva_cat)
        ws_prod.update_cell(elegido_idx + 2, 3, nuevo_prov)
        ws_prod.update_cell(elegido_idx + 2, 4, nueva_med)
        ws_prod.update(
            range_name=f"E{elegido_idx + 2}",
            values=[[f"{nuevo_p:.2f}"]],
            value_input_option="RAW",
        )
        avisar_y_recargar(
            f"Cambios guardados: {nombre_sel} ({nueva_med}) — {fmt_soles(nuevo_p)}."
        )

  elif modo == "Nuevo":
    nombres_exist = (
        sorted(df["nombre"].astype(str).str.strip().unique().tolist())
        if not df.empty
        else []
    )
    prod_exist = st.selectbox(
        "Producto existente (opcional):",
        ["-- Nuevo --"] + nombres_exist,
    )
    n_nom_manual = st.text_input("Nombre del producto:").strip()
    n_med = st.text_input(
        "Medida (ej. Sobre, 500 ml, 1 L, Kilo, Unidad):"
    ).strip()
    n_cat = st.selectbox("Categoría:", CATEGORIAS)

    opciones_prov_nuevo = lista_provs + [OPCION_OTRO_PROV]
    prov_sel_nuevo = st.selectbox("Proveedor:", opciones_prov_nuevo)
    prov_otro_nuevo = ""
    if prov_sel_nuevo == OPCION_OTRO_PROV:
      prov_otro_nuevo = st.text_input(
          "Escribe el nombre del nuevo proveedor:"
      ).strip()

    n_pre_txt = st.text_input(
        "Precio (S/) usando punto (ej. 3.50):", value="0.00"
    )

    if st.button("Agregar", type="primary", use_container_width=True):
      nombre_final = (
          prod_exist if prod_exist != "-- Nuevo --" else n_nom_manual
      )
      n_prov = (
          prov_otro_nuevo
          if prov_sel_nuevo == OPCION_OTRO_PROV
          else prov_sel_nuevo
      )
      if not nombre_final or not n_med or not n_prov:
        st.warning("Completa nombre, medida y proveedor.")
      elif existe_duplicado(df, nombre_final, n_med):
        st.warning(
            f"El producto **{nombre_final}** ({n_med}) ya existe. Si deseas"
            " cambiar su precio o proveedor, ve a la opción **Editar**."
        )
      else:
        if n_prov in st.session_state["proveedores_ocultos"]:
          st.session_state["proveedores_ocultos"].remove(n_prov)
        n_pre = parse_precio(n_pre_txt)
        ws_prod.append_row(
            [nombre_final, n_cat, n_prov, n_med, f"{n_pre:.2f}", "NO"],
            value_input_option="RAW",
        )
        avisar_y_recargar(
            f"Producto agregado: {nombre_final} ({n_med}) — {fmt_soles(n_pre)}."
        )

  elif modo == "Eliminar" and not df.empty:
    opciones_del = [
        f"{r['nombre']} ({r['unidad']}) — {fmt_soles(r['precio_venta'])}"
        for _, r in df.iterrows()
    ]
    elegido_del = st.selectbox(
        "Registro a eliminar:",
        range(len(opciones_del)),
        format_func=lambda x: opciones_del[x],
    )
    reg_del = df.iloc[elegido_del]
    if st.button(
        "Confirmar eliminación", type="primary", use_container_width=True
    ):
      ws_prod.delete_rows(elegido_del + 2)
      avisar_y_recargar(
          f"Registro eliminado: {reg_del['nombre']} ({reg_del['unidad']})."
      )

  elif modo == "Proveedores":
    st.markdown("**Agregar proveedor**")
    col_np1, col_np2 = st.columns([2.5, 1], vertical_alignment="bottom")
    with col_np1:
      nuevo_prov_txt = st.text_input(
          "Nombre del proveedor:",
          placeholder="Ej: Gloria, Backus...",
          key="np_txt",
      ).strip()
    with col_np2:
      if st.button("➕ Añadir", key="btn_add_prov", use_container_width=True):
        if not nuevo_prov_txt:
          st.warning("Escribe un nombre.")
        else:
          if nuevo_prov_txt in st.session_state["proveedores_ocultos"]:
            st.session_state["proveedores_ocultos"].remove(nuevo_prov_txt)
          if nuevo_prov_txt not in st.session_state["proveedores_extra"]:
            st.session_state["proveedores_extra"].append(nuevo_prov_txt)
          avisar_y_recargar(f"Proveedor agregado: {nuevo_prov_txt}.")

    st.divider()
    st.markdown("**Quitar proveedor**")
    if len(lista_provs) <= 1:
      st.info("Debe quedar al menos un proveedor disponible.")
    else:
      prov_quitar = st.selectbox(
          "Selecciona el proveedor a quitar:",
          lista_provs,
          key="sel_quitar_prov",
      )
      provs_reemplazo = [p for p in lista_provs if p != prov_quitar]
      en_uso = (
          df[
              df["proveedor"].astype(str).str.strip().str.lower()
              == prov_quitar.lower()
          ]
          if not df.empty
          else pd.DataFrame()
      )

      prov_reemplazo = provs_reemplazo[0]
      if not en_uso.empty:
        st.caption(
            f"Hay {len(en_uso)} registro(s) con **{prov_quitar}**. Se"
            " reasignarán al proveedor que elijas:"
        )
        prov_reemplazo = st.selectbox(
            "Reasignar productos a:",
            provs_reemplazo,
            key="sel_reemplazo_prov",
        )

      if st.button(
          "🗑️ Quitar proveedor", type="primary", use_container_width=True
      ):
        if not en_uso.empty:
          for idx_df in en_uso.index:
            ws_prod.update_cell(idx_df + 2, 3, prov_reemplazo)
        if prov_quitar in st.session_state["proveedores_extra"]:
          st.session_state["proveedores_extra"].remove(prov_quitar)
        if prov_quitar not in st.session_state["proveedores_ocultos"]:
          st.session_state["proveedores_ocultos"].append(prov_quitar)
        msg = f"Proveedor quitado: {prov_quitar}."
        if not en_uso.empty:
          msg += f" {len(en_uso)} producto(s) movidos a {prov_reemplazo}."
        avisar_y_recargar(msg)
