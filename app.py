import gspread
import pandas as pd
import streamlit as st

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA Y ESTILOS CSS
# ==========================================
st.set_page_config(
    page_title="Bodega y Precios",
    page_icon="🛒",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
    /* Fondo claro y texto oscuro */
    .stApp {
        background-color: #f0f4f8;
        color: #0f172a;
    }
    /* Ocultar barra de GitHub, Fork, menú y footer */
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
    /* Banner superior (Azul marino + borde verde esmeralda para diferenciar de la ferretería) */
    .banner {
        background-color: #0f294a;
        color: #ffffff;
        padding: 16px 20px;
        border-radius: 16px;
        margin-bottom: 18px;
        border-bottom: 5px solid #10b981;
        box-shadow: 0 4px 10px rgba(15, 41, 74, 0.15);
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .banner-icon {
        background-color: #1e4273;
        border: 1px solid rgba(16, 185, 129, 0.4);
        width: 46px;
        height: 46px;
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
        color: #ffffff;
    }
    /* Tarjeta de producto rápida */
    .bodega-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 14px 16px;
        margin-bottom: 10px;
        box-shadow: 0 2px 5px rgba(15, 23, 42, 0.04);
    }
    .bodega-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 6px;
    }
    .bodega-name {
        font-size: 18px;
        font-weight: 700;
        color: #0f172a;
        margin: 0;
    }
    .bodega-price {
        font-size: 21px;
        font-weight: 800;
        color: #059669;
        margin: 0;
    }
    .bodega-meta {
        font-size: 13px;
        color: #475569;
        margin-bottom: 6px;
    }
    .chip-prov {
        background: #e0f2fe;
        color: #0369a1;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
    }
    .chip-falta {
        background: #fef2f2;
        color: #dc2626;
        border: 1px solid #fecaca;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 700;
        margin-left: 6px;
    }
    .calc-box {
        background: #f8fafc;
        border-radius: 8px;
        padding: 6px 10px;
        font-size: 13px;
        color: #334155;
        border-left: 3px solid #10b981;
        margin-top: 6px;
    }
    div.stButton > button {
        border-radius: 10px;
        font-weight: 600;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ==========================================
# 2. CONEXIÓN A GOOGLE SHEETS
# ==========================================
@st.cache_resource
def conectar_sheets():
  credenciales = dict(st.secrets["gcp_service_account"])
  gc = gspread.service_account_from_dict(credenciales)
  return gc.open("DB_Bodega")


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
    """
<div class="banner">
    <div class="banner-icon">🛒</div>
    <p class="banner-title">Control de Bodega</p>
</div>
""",
    unsafe_allow_html=True,
)


# ==========================================
# 4. PESTAÑAS PRINCIPALES
# ==========================================
tab1, tab2, tab3 = st.tabs(
    ["🔍 Precios y Pesos", "📋 Lista por Proveedor", "✏️ Precios / Nuevo"]
)


# ---------- PESTAÑA 1: BUSCADOR RÁPIDO ----------
with tab1:
  busqueda = st.text_input(
      "Buscar producto:",
      placeholder="Ej: pollo, arroz, gaseosa, atún, chicle...",
  )

  if not df.empty:
    if busqueda.strip():
      b = busqueda.strip().lower()
      df_filt = df[
          df["nombre"].astype(str).str.lower().str.contains(b, na=False)
          | df["categoria"].astype(str).str.lower().str.contains(b, na=False)
      ]
    else:
      df_filt = df

    if df_filt.empty:
      st.info("No se encontró ese producto.")
    else:
      for i, row in df_filt.iterrows():
        fila_excel = (
            i + 2
        )  # +2 porque Excel empieza en 1 y la fila 1 son encabezados
        nombre = str(row.get("nombre", ""))
        categoria = str(row.get("categoria", "-"))
        proveedor = str(row.get("proveedor", "Mercado Local"))
        unidad = str(row.get("unidad", "Unidad"))
        precio = float(row.get("precio_venta", 0) or 0)
        falta = str(row.get("falta_pedir", "NO")).strip().upper() == "SI"

        badge_falta = '<span class="chip-falta">Falta pedir</span>' if falta else ""

        # Calculadora automática si se vende por Kilo
        calc_html = ""
        if "kilo" in unidad.lower() or "kg" in unidad.lower():
          p_cuarto = precio * 0.25
          p_medio = precio * 0.50
          p_tres = precio * 0.75
          calc_html = (
              f'<div class="calc-box"><b>1/4 kg:</b> S/ {p_cuarto:.2f} &nbsp;|&nbsp;'
              f'<b>1/2 kg:</b> S/ {p_medio:.2f} &nbsp;|&nbsp;'
              f'<b>3/4 kg:</b> S/ {p_tres:.2f}</div>'
          )

        st.markdown(
            f"""
                <div class="bodega-card">
                    <div class="bodega-header">
                        <p class="bodega-name">{nombre}</p>
                        <p class="bodega-price">S/ {precio:.2f}</p>
                    </div>
                    <div class="bodega-meta">
                        Por <b>{unidad}</b> &bull; {categoria} &nbsp;
                        <span class="chip-prov">{proveedor}</span>
                        {badge_falta}
                    </div>
                    {calc_html}
                </div>
                """,
            unsafe_allow_html=True,
        )

        # Botón rápido para marcar/desmarcar como faltante
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
          if not falta:
            if st.button(
                "➕ Marcar falta",
                key=f"ped_{fila_excel}",
                use_container_width=True,
            ):
              ws_prod.update_cell(fila_excel, 6, "SI")
              st.rerun()
          else:
            if st.button(
                "✅ Ya lo compré",
                key=f"ok_{fila_excel}",
                use_container_width=True,
            ):
              ws_prod.update_cell(fila_excel, 6, "NO")
              st.rerun()
  else:
    st.info("Aún no hay productos en DB_Bodega.")


# ---------- PESTAÑA 2: LISTA DE FALTANTES POR PROVEEDOR ----------
with tab2:
  st.subheader("¿Qué falta comprar o pedir?")
  if not df.empty:
    faltantes = df[df["falta_pedir"].astype(str).str.strip().str.upper() == "SI"]
    if faltantes.empty:
      st.success("¡Todo completo! No hay productos marcados como faltantes.")
    else:
      proveedores = sorted(faltantes["proveedor"].astype(str).unique().tolist())
      for prov in proveedores:
        items_prov = faltantes[faltantes["proveedor"].astype(str) == prov]
        with st.expander(f"🚚 {prov} ({len(items_prov)} productos)", expanded=True):
          texto_wa = f"Pedido para *{prov}*:\n"
          for _, r in items_prov.iterrows():
            st.write(f"• **{r['nombre']}** ({r['unidad']})")
            texto_wa += f"- {r['nombre']}\n"

          st.caption("Copia este cuadro para enviarlo por WhatsApp:")
          st.code(texto_wa, language="text")

          if st.button(
              f"Limpiar lista de {prov}",
              key=f"limpiar_{prov}",
              use_container_width=True,
          ):
            for idx_df in items_prov.index:
              ws_prod.update_cell(idx_df + 2, 6, "NO")
            st.success(f"Lista de {prov} limpiada.")
            st.rerun()
  else:
    st.info("Sin datos.")


# ---------- PESTAÑA 3: CAMBIAR PRECIO RÁPIDO / AGREGAR ----------
with tab3:
  modo = st.radio(
      "¿Qué quieres hacer?",
      ["Cambiar precio rápido", "Agregar producto nuevo"],
      horizontal=True,
  )

  if modo == "Cambiar precio rápido" and not df.empty:
    nombres = df["nombre"].astype(str).tolist()
    elegido = st.selectbox("Selecciona el producto:", nombres)
    idx_sel = df[df["nombre"].astype(str) == elegido].index[0]
    fila_sel = df.loc[idx_sel]
    precio_act = float(fila_sel.get("precio_venta", 0) or 0)

    with st.form("form_precio"):
      st.write(
          f"Precio actual de **{elegido}**: **S/ {precio_act:.2f}**"
          f" ({fila_sel.get('unidad', '')})"
      )
      nuevo_p = st.number_input(
          "Nuevo precio de venta (S/):",
          min_value=0.0,
          value=precio_act,
          step=0.10,
      )
      nuevo_prov = st.text_input(
          "Proveedor:", value=str(fila_sel.get("proveedor", ""))
      )
      if st.form_submit_button("Actualizar Precio", type="primary"):
        ws_prod.update_cell(idx_sel + 2, 3, nuevo_prov.strip())
        ws_prod.update_cell(idx_sel + 2, 5, round(nuevo_p, 2))
        st.success(f"¡Precio de {elegido} actualizado a S/ {nuevo_p:.2f}!")
        st.rerun()

  elif modo == "Agregar producto nuevo":
    with st.form("form_nuevo_bodega"):
      n_nom = st.text_input("Nombre (ej. Pollo, Galleta Casino, Ají)").strip()
      n_cat = st.selectbox(
          "Categoría:",
          [
              "Abarrotes",
              "Carnes / Pollo",
              "Gaseosas / Bebidas",
              "Golosinas / Galletas",
              "Helados",
              "Higiene / Limpieza",
              "Verduras / Especias",
              "Otros",
          ],
      )
      n_prov = st.text_input(
          "Proveedor (ej. Mercado Local, Coca-Cola, Pepsico, Donofrio):"
      ).strip()
      n_uni = st.selectbox(
          "Unidad de venta:", ["Unidad", "Kilo", "Bolsita", "Paquete", "Litro"]
      )
      n_pre = st.number_input("Precio de venta (S/):", min_value=0.0, step=0.10)

      if st.form_submit_button("Guardar Producto", type="primary"):
        if not n_nom or not n_prov:
          st.warning("Ingresa al menos el nombre y el proveedor.")
        else:
          ws_prod.append_row([n_nom, n_cat, n_prov, n_uni, round(n_pre, 2), "NO"])
          st.success(f"{n_nom} agregado correctamente.")
          st.rerun()
