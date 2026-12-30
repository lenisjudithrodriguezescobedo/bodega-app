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
    /* Cabecera de bloque agrupado */
    .group-header {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-top: 4px solid #0f294a;
        border-radius: 14px 14px 4px 4px;
        padding: 12px 16px;
        margin-top: 12px;
        margin-bottom: 4px;
        box-shadow: 0 2px 4px rgba(15, 23, 42, 0.04);
    }
    .group-title {
        font-size: 19px;
        font-weight: 800;
        color: #0f172a;
        margin: 0 0 4px 0;
    }
    .group-meta {
        font-size: 12px;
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
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 700;
    }
    /* Fila de cada medida dentro del bloque */
    .var-row {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #10b981;
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 4px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
    }
    .var-left {
        display: flex;
        flex-direction: column;
        gap: 3px;
    }
    .var-unit {
        font-size: 15px;
        font-weight: 700;
        color: #1e293b;
    }
    .var-price {
        font-size: 19px;
        font-weight: 800;
        color: #059669;
        white-space: nowrap;
    }
    .calc-box {
        background: #f0fdf4;
        border-radius: 6px;
        padding: 5px 10px;
        font-size: 12px;
        color: #166534;
        margin-bottom: 4px;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 6px;
    }
    div.stButton > button {
        border-radius: 8px;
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
    ["🔍 Precios y Medidas", "📋 Lista por Proveedor", "✏️ Editar / Nuevo"]
)


# ---------- PESTAÑA 1: BUSCADOR AGRUPADO POR PRODUCTO ----------
with tab1:
  col_b1, col_b2 = st.columns([2, 1.2])
  with col_b1:
    busqueda = st.text_input(
        "Buscar producto:",
        placeholder="Ej: inca kola, pollo, arroz, atún...",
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
      st.info("No se encontraron productos con ese filtro.")
    else:
      # Agrupar por nombre de producto (un solo bloque por producto)
      for _, grupo_df in df_filt.groupby("_grupo", sort=False):
        primera = grupo_df.iloc[0]
        nombre_mostrar = str(primera.get("nombre", "")).strip()
        categoria = str(primera.get("categoria", "-"))
        proveedor = str(primera.get("proveedor", "Mercado Local"))
        cant_medidas = len(grupo_df)
        texto_medidas = (
            f"{cant_medidas} medidas" if cant_medidas > 1 else "1 medida"
        )

        # Cabecera del bloque
        header_html = (
            f'<div class="group-header">'
            f'<p class="group-title">{nombre_mostrar}</p>'
            f'<div class="group-meta">'
            f"<span>{categoria} • {texto_medidas}</span>"
            f'<span class="chip-prov">{proveedor}</span>'
            f"</div>"
            f"</div>"
        )
        st.markdown(header_html, unsafe_allow_html=True)

        # Cada presentación / medida dentro del bloque
        for _, row in grupo_df.iterrows():
          fila_excel = int(row["_fila_excel"])
          unidad = str(row.get("unidad", "Unidad"))
          precio = float(row.get("precio_venta", 0) or 0)
          falta = str(row.get("falta_pedir", "NO")).strip().upper() == "SI"
          es_kilo = "kilo" in unidad.lower() or "kg" in unidad.lower()

          badge_falta = (
              '<span class="chip-falta">Falta pedir</span>' if falta else ""
          )

          var_html = (
              f'<div class="var-row">'
              f'<div class="var-left">'
              f'<span class="var-unit">{unidad}</span>'
              f"{badge_falta}"
              f"</div>"
              f'<span class="var-price">S/ {precio:.2f}</span>'
              f"</div>"
          )
          st.markdown(var_html, unsafe_allow_html=True)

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
            st.markdown(calc_html, unsafe_allow_html=True)

          # Botones compactos para cada medida
          if es_kilo:
            c1, c2 = st.columns([1.3, 1])
            with c1:
              if not falta:
                if st.button(
                    f"➕ Falta ({unidad})",
                    key=f"ped_{fila_excel}",
                    use_container_width=True,
                ):
                  ws_prod.update_cell(fila_excel, 6, "SI")
                  st.rerun()
              else:
                if st.button(
                    f"✅ Comprado ({unidad})",
                    key=f"ok_{fila_excel}",
                    use_container_width=True,
                ):
                  ws_prod.update_cell(fila_excel, 6, "NO")
                  st.rerun()
            with c2:
              with st.popover("⚖️ Calcular", use_container_width=True):
                monto = st.number_input(
                    f"¿Cuántos soles de {nombre_mostrar}?",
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
                  f"➕ Falta ({unidad})",
                  key=f"ped_{fila_excel}",
                  use_container_width=True,
              ):
                ws_prod.update_cell(fila_excel, 6, "SI")
                st.rerun()
            else:
              if st.button(
                  f"✅ Comprado ({unidad})",
                  key=f"ok_{fila_excel}",
                  use_container_width=True,
              ):
                ws_prod.update_cell(fila_excel, 6, "NO")
                st.rerun()
  else:
    st.info(
        "Aún no hay productos en DB_Bodega. Agrega uno en la pestaña 'Editar / Nuevo'."
    )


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
            st.write(f"• **{r['nombre']}** — {r['unidad']}")
            texto_wa += f"- {r['nombre']} ({r['unidad']})\n"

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
      ["Cambiar precio rápido", "Agregar producto / medida", "Eliminar"],
      horizontal=True,
  )

  if modo == "Cambiar precio rápido" and not df.empty:
    opciones = [
        f"{r['nombre']} ({r['unidad']}) — S/ {float(r['precio_venta'] or 0):.2f}"
        for _, r in df.iterrows()
    ]
    elegido_idx = st.selectbox(
        "Selecciona el producto y su medida:",
        range(len(opciones)),
        format_func=lambda x: opciones[x],
    )
    fila_sel = df.iloc[elegido_idx]
    precio_act = float(fila_sel.get("precio_venta", 0) or 0)

    with st.form("form_precio"):
      st.write(
          f"Editando **{fila_sel.get('nombre', '')} ({fila_sel.get('unidad', '')})**"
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
        ws_prod.update_cell(elegido_idx + 2, 3, nuevo_prov.strip())
        ws_prod.update_cell(elegido_idx + 2, 5, round(nuevo_p, 2))
        st.success(
            f"¡Precio de {fila_sel.get('nombre', '')} ({fila_sel.get('unidad', '')}) actualizado a S/ {nuevo_p:.2f}!"
        )
        st.rerun()

  elif modo == "Agregar producto / medida":
    st.caption(
        "💡 *Tip:* Para agrupar varias medidas en un mismo bloque (ej. Inca Kola de 500 ml y 3 L), elige un producto existente o escribe exactamente el mismo nombre."
    )
    with st.form("form_nuevo_bodega"):
      nombres_exist = (
          sorted(df["nombre"].astype(str).str.strip().unique().tolist())
          if not df.empty
          else []
      )
      prod_exist = st.selectbox(
          "¿Agregar medida a un producto existente? (opcional)",
          ["-- Es un producto nuevo --"] + nombres_exist,
      )
      n_nom_manual = st.text_input(
          "O escribe el nombre del producto nuevo (ej. Inca Kola, Pollo):"
      ).strip()
      n_med = st.text_input(
          "Medida o presentación (ej. 500 ml, 1 L, 3 L, Kilo, Unidad, Bolsita):"
      ).strip()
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
      n_prov = st.text_input(
          "Proveedor (ej. Mercado Local, Coca-Cola, Pepsico, Donofrio):"
      ).strip()
      n_pre = st.number_input("Precio de venta (S/):", min_value=0.0, step=0.10)

      if st.form_submit_button("Guardar", type="primary"):
        nombre_final = (
            prod_exist
            if prod_exist != "-- Es un producto nuevo --"
            else n_nom_manual
        )
        if not nombre_final or not n_med or not n_prov:
          st.warning("Completa el nombre, la medida y el proveedor.")
        else:
          ws_prod.append_row(
              [nombre_final, n_cat, n_prov, n_med, round(n_pre, 2), "NO"]
          )
          st.success(
              f"Guardado: {nombre_final} ({n_med}) a S/ {n_pre:.2f}."
          )
          st.rerun()

  elif modo == "Eliminar" and not df.empty:
    opciones_del = [
        f"{r['nombre']} ({r['unidad']}) — S/ {float(r['precio_venta'] or 0):.2f}"
        for _, r in df.iterrows()
    ]
    elegido_del = st.selectbox(
        "Selecciona el registro a eliminar:",
        range(len(opciones_del)),
        format_func=lambda x: opciones_del[x],
    )
    st.warning(f"¿Seguro que deseas eliminar **{opciones_del[elegido_del]}**?")
    if st.button("Confirmar eliminación", type="primary"):
      ws_prod.delete_rows(elegido_del + 2)
      st.success("Registro eliminado.")
      st.rerun()
