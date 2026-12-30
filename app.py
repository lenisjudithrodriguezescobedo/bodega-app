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
    /* Banner superior (Azul marino + borde verde esmeralda) */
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
    /* Tarjeta de producto */
    .bodega-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 14px 16px;
        margin-bottom: 8px;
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
        white-space: nowrap;
    }
    .bodega-meta {
        font-size: 13px;
        color: #475569;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 6px;
    }
    .chip-prov {
        background: #e0f2fe;
        color: #0369a1;
        padding: 2px 9px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
    }
    .chip-falta {
        background: #fef2f2;
        color: #dc2626;
        border: 1px solid #fecaca;
        padding: 2px 9px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 700;
    }
    .calc-box {
        background: #f0fdf4;
        border-radius: 8px;
        padding: 8px 10px;
        font-size: 13px;
        color: #166534;
        border-left: 3px solid #10b981;
        margin-top: 10px;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 6px;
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
    '<div class="banner"><div class="banner-icon">🛒</div><p class="banner-title">Control de Bodega</p></div>',
    unsafe_allow_html=True,
)


# ==========================================
# 4. PESTAÑAS PRINCIPALES
# ==========================================
tab1, tab2, tab3 = st.tabs(
    ["🔍 Precios y Pesos", "📋 Lista por Proveedor", "✏️ Editar / Nuevo"]
)


# ---------- PESTAÑA 1: BUSCADOR RÁPIDO ----------
with tab1:
  col_b1, col_b2 = st.columns([2, 1.2])
  with col_b1:
    busqueda = st.text_input(
        "Buscar producto:",
        placeholder="Ej: pollo, arroz, atún, chicle...",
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

  solo_faltantes = st.toggle("Ver solo productos que faltan pedir", value=False)

  if not df.empty:
    df_filt = df.copy()
    if busqueda.strip():
      b = busqueda.strip().lower()
      df_filt = df_filt[
          df_filt["nombre"].astype(str).str.lower().str.contains(b, na=False)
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
      st.info("No se encontraron productos con ese filtro.")
    else:
      for i, row in df_filt.iterrows():
        fila_excel = i + 2
        nombre = str(row.get("nombre", ""))
        categoria = str(row.get("categoria", "-"))
        proveedor = str(row.get("proveedor", "Mercado Local"))
        unidad = str(row.get("unidad", "Unidad"))
        precio = float(row.get("precio_venta", 0) or 0)
        falta = str(row.get("falta_pedir", "NO")).strip().upper() == "SI"
        es_kilo = "kilo" in unidad.lower() or "kg" in unidad.lower()

        badge_falta = (
            '<span class="chip-falta">Falta pedir</span>' if falta else ""
        )

        # HTML en una sola línea sin sangría para que Streamlit nunca lo muestre como código
        calc_html = ""
        if es_kilo:
          p_cuarto = precio * 0.25
          p_medio = precio * 0.50
          p_tres = precio * 0.75
          calc_html = (
              f'<div class="calc-box">'
              f"<span><b>1/4 kg:</b> S/ {p_cuarto:.2f}</span>"
              f"<span><b>1/2 kg:</b> S/ {p_medio:.2f}</span>"
              f"<span><b>3/4 kg:</b> S/ {p_tres:.2f}</span>"
              f"</div>"
          )

        card_html = (
            f'<div class="bodega-card">'
            f'<div class="bodega-header">'
            f'<p class="bodega-name">{nombre}</p>'
            f'<p class="bodega-price">S/ {precio:.2f}</p>'
            f"</div>"
            f'<div class="bodega-meta">'
            f"<span>Por <b>{unidad}</b> • {categoria}</span>"
            f'<span class="chip-prov">{proveedor}</span>'
            f"{badge_falta}"
            f"</div>"
            f"{calc_html}"
            f"</div>"
        )
        st.markdown(card_html, unsafe_allow_html=True)

        # Acciones rápidas en fila
        if es_kilo:
          col_a1, col_a2 = st.columns([1.2, 1])
          with col_a1:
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
          with col_a2:
            with st.popover("⚖️ Calcular", use_container_width=True):
              monto = st.number_input(
                  f"¿Cuántos soles de {nombre}?",
                  min_value=0.5,
                  value=2.0,
                  step=0.5,
                  key=f"m_{fila_excel}",
              )
              if precio > 0:
                gramos = (monto / precio) * 1000
                st.success(f"Entregar: **{gramos:.0f} g**")
        else:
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
        st.write("")
  else:
    st.info("Aún no hay productos en DB_Bodega. Agrega uno en la pestaña 'Editar / Nuevo'.")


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


# ---------- PESTAÑA 3: CAMBIAR PRECIO / NUEVO / ELIMINAR ----------
with tab3:
  modo = st.radio(
      "¿Qué quieres hacer?",
      ["Cambiar precio rápido", "Agregar producto nuevo", "Eliminar producto"],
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

  elif modo == "Eliminar producto" and not df.empty:
    nombres_del = df["nombre"].astype(str).tolist()
    elegido_del = st.selectbox("Selecciona el producto a eliminar:", nombres_del)
    idx_del = df[df["nombre"].astype(str) == elegido_del].index[0]
    st.warning(f"¿Seguro que deseas eliminar **{elegido_del}** de tu lista?")
    if st.button("Confirmar eliminación", type="primary"):
      ws_prod.delete_rows(idx_del + 2)
      st.success(f"{elegido_del} eliminado.")
      st.rerun()
