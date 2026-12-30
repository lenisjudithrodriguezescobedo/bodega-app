import gspread
import pandas as pd
import streamlit as st

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA Y ESTILOS CSS
# ==========================================
st.set_page_config(
    page_title="Bodega",
    page_icon="🛒",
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
        background-color: #dde5ee !important;
        color: #0f172a !important;
    }
    /* Forzar texto oscuro en etiquetas, párrafos, pestañas y campos */
    .stApp p, .stApp span, .stApp label, .stApp div,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMarkdownContainer"] p,
    button[data-baseweb="tab"] p {
        color: #0f172a !important;
    }
    /* Campos de texto y listas desplegables */
    input, textarea, select,
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div {
        background-color: #ffffff !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
    }
    /* Botones normales */
    div.stButton > button,
    div[data-testid="stPopover"] > button {
        background-color: #f8fafc !important;
        color: #0f172a !important;
        border: 1px solid #94a3b8 !important;
        border-radius: 8px;
        font-weight: 600;
    }
    /* Botón principal (Guardar / Agregar) */
    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button {
        background-color: #059669 !important;
        color: #ffffff !important;
        border: none !important;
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
    /* Banner superior */
    .banner {
        background-color: #0f294a;
        color: #ffffff !important;
        padding: 16px 20px;
        border-radius: 16px;
        margin-bottom: 18px;
        border-bottom: 5px solid #10b981;
        box-shadow: 0 4px 12px rgba(15, 41, 74, 0.22);
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .banner-icon {
        background-color: #1e4273;
        border: 1px solid rgba(16, 185, 129, 0.4);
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
    /* Forzar texto blanco dentro del banner oscuro */
    .stApp .banner,
    .stApp .banner p,
    .stApp .banner .banner-title,
    .stApp [data-testid="stMarkdownContainer"] .banner-title {
        color: #ffffff !important;
    }
    /* Tarjeta blanca con alto contraste */
    [data-testid="stVerticalBlockBorderWrapper"],
    div[class*="st-key-card_"] {
        background-color: #ffffff !important;
        border: 1px solid #94a3b8 !important;
        border-top: 5px solid #0f294a !important;
        border-radius: 14px !important;
        padding: 14px 16px !important;
        margin-bottom: 16px !important;
        box-shadow: 0 6px 14px rgba(15, 23, 42, 0.12) !important;
    }
    .group-title {
        font-size: 19px;
        font-weight: 800;
        color: #0f172a !important;
        margin: 0;
    }
    .group-meta {
        font-size: 12px;
        color: #475569 !important;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 6px;
        margin-bottom: 8px;
    }
    .chip-prov {
        background: #dbeafe;
        color: #1d4ed8 !important;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 600;
    }
    .chip-falta {
        background: #fef2f2;
        color: #dc2626 !important;
        border: 1px solid #fecaca;
        padding: 1px 6px;
        border-radius: 8px;
        font-size: 11px;
        font-weight: 700;
        margin-left: 4px;
    }
    .var-price {
        font-size: 17px;
        font-weight: 800;
        color: #059669 !important;
        white-space: nowrap;
    }
    .calc-line {
        font-size: 12px;
        color: #166534 !important;
        background: #dcfce7;
        border-radius: 6px;
        padding: 4px 8px;
        margin-top: 2px;
        margin-bottom: 6px;
    }
    hr {
        margin: 8px 0 !important;
        border-color: #cbd5e1 !important;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ==========================================
# 2. CONEXIÓN A GOOGLE SHEETS Y UTILIDADES
# ==========================================
@st.cache_resource
def conectar_sheets():
  credenciales = dict(st.secrets["gcp_service_account"])
  gc = gspread.service_account_from_dict(credenciales)
  return gc.open("DB_Bodega")


def parse_precio(valor):
  """Convierte cualquier texto con punto o coma en número decimal con punto."""
  try:
    txt = str(valor).replace("S/", "").replace(",", ".").strip()
    return round(float(txt), 2)
  except (ValueError, TypeError):
    return 0.0


def fmt_soles(valor):
  """Formatea el precio siempre con punto decimal: S/ 3.50"""
  return f"S/ {parse_precio(valor):.2f}"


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


try:
  sh = conectar_sheets()
  ws_prod = sh.worksheet("Productos")
  df = cargar_productos(ws_prod)
except Exception as e:
  st.error(f"Error conectando a DB_Bodega: {e}")
  st.stop()


# ==========================================
# 3. BANNER SUPERIOR
# ==========================================
st.markdown(
    '<div class="banner"><div class="banner-icon">🛒</div><p class="banner-title">Control de Bodega</p></div>',
    unsafe_allow_html=True,
)


# ==========================================
# 4. PESTAÑAS PRINCIPALES
# ==========================================
tab1, tab2, tab3 = st.tabs(["🔍 Precios", "📋 Pedidos", "✏️ Editar / Nuevo"])


# ---------- PESTAÑA 1: BUSCADOR UNIFICADO ----------
with tab1:
  col_b1, col_b2 = st.columns([2, 1.2])
  with col_b1:
    busqueda = st.text_input(
        "Buscar",
        placeholder="Buscar producto...",
        label_visibility="collapsed",
    )
  with col_b2:
    categorias_disp = ["Todas"]
    if not df.empty:
      categorias_disp += sorted(df["categoria"].astype(str).unique().tolist())
    cat_sel = st.selectbox(
        "Categoría",
        categorias_disp,
        label_visibility="collapsed",
    )

  solo_faltantes = st.toggle("Solo faltantes", value=False)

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
        primera = grupo_df.iloc[0]
        nombre_mostrar = str(primera.get("nombre", "")).strip()
        categoria = str(primera.get("categoria", "-"))
        proveedor = str(primera.get("proveedor", "Mercado Local"))

        with st.container(border=True, key=f"card_{g_idx}"):
          st.markdown(
              f'<p class="group-title">{nombre_mostrar}</p>'
              f'<div class="group-meta">'
              f"<span>{categoria}</span>"
              f'<span class="chip-prov">{proveedor}</span>'
              f"</div>",
              unsafe_allow_html=True,
          )

          for idx_fila, (_, row) in enumerate(grupo_df.iterrows()):
            if idx_fila > 0:
              st.divider()

            fila_excel = int(row["_fila_excel"])
            unidad = str(row.get("unidad", "Unidad"))
            precio = parse_precio(row.get("precio_venta", 0))
            falta = str(row.get("falta_pedir", "NO")).strip().upper() == "SI"
            es_kilo = "kilo" in unidad.lower() or "kg" in unidad.lower()
            badge = '<span class="chip-falta">Falta</span>' if falta else ""

            c_med, c_pre, c_btn = st.columns(
                [2.2, 1.5, 1.3], vertical_alignment="center"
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
                    "➕ Falta",
                    key=f"ped_{fila_excel}",
                    use_container_width=True,
                ):
                  ws_prod.update_cell(fila_excel, 6, "SI")
                  st.rerun()
              else:
                if st.button(
                    "✅ Listo",
                    key=f"ok_{fila_excel}",
                    use_container_width=True,
                ):
                  ws_prod.update_cell(fila_excel, 6, "NO")
                  st.rerun()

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
  else:
    st.info("No hay productos registrados.")


# ---------- PESTAÑA 2: LISTA DE FALTANTES POR PROVEEDOR ----------
with tab2:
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
            st.rerun()
  else:
    st.info("Sin datos.")


# ---------- PESTAÑA 3: EDITAR / NUEVO / ELIMINAR ----------
with tab3:
  modo = st.radio(
      "Acción",
      ["Editar", "Nuevo", "Eliminar"],
      horizontal=True,
      label_visibility="collapsed",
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
    precio_act = parse_precio(fila_sel.get("precio_venta", 0))

    with st.form("form_editar"):
      nueva_med = st.text_input(
          "Medida / Presentación (ej. 500 ml, 1 L, Kilo):",
          value=str(fila_sel.get("unidad", "")),
      ).strip()
      nuevo_p_txt = st.text_input(
          "Precio (S/) usando punto:",
          value=f"{precio_act:.2f}",
      )
      nuevo_prov = st.text_input(
          "Proveedor:", value=str(fila_sel.get("proveedor", ""))
      ).strip()
      if st.form_submit_button("Guardar cambios", type="primary"):
        nuevo_p = parse_precio(nuevo_p_txt)
        ws_prod.update_cell(elegido_idx + 2, 3, nuevo_prov)
        ws_prod.update_cell(elegido_idx + 2, 4, nueva_med)
        ws_prod.update(
            range_name=f"E{elegido_idx + 2}",
            values=[[f"{nuevo_p:.2f}"]],
            value_input_option="RAW",
        )
        st.rerun()

  elif modo == "Nuevo":
    with st.form("form_nuevo"):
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
      n_med = st.text_input("Medida (ej. 500 ml, 1 L, Kilo, Unidad):").strip()
      n_cat = st.selectbox(
          "Categoría:",
          [
              "Gaseosas / Bebidas",
              "Abarrotes",
              "Carnes / Pollo",
              "Golosinas / Galletas",
              "Helados",
              "Higiene / Limpieza",
              "Verduras / Especias",
              "Otros",
          ],
      )
      n_prov = st.text_input("Proveedor:").strip()
      n_pre_txt = st.text_input(
          "Precio (S/) usando punto (ej. 3.50):", value="0.00"
      )

      if st.form_submit_button("Agregar", type="primary"):
        nombre_final = (
            prod_exist if prod_exist != "-- Nuevo --" else n_nom_manual
        )
        if not nombre_final or not n_med or not n_prov:
          st.warning("Completa nombre, medida y proveedor.")
        else:
          n_pre = parse_precio(n_pre_txt)
          ws_prod.append_row(
              [nombre_final, n_cat, n_prov, n_med, f"{n_pre:.2f}", "NO"],
              value_input_option="RAW",
          )
          st.rerun()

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
    if st.button("Confirmar eliminación", type="primary"):
      ws_prod.delete_rows(elegido_del + 2)
      st.rerun()
