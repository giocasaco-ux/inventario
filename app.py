import streamlit as st
import pandas as pd

# Initialize the DataFrame in Streamlit's session state
# This ensures the DataFrame persists across reruns
if 'df' not in st.session_state:
    data = {
        'CODIGO': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
        'PRODUCTO': [
            'HOJAS DE COLORES', 'SOLICITUDES DE EMPLEO', 'HOJA DE OPALINA MARFIL', 'HOJA DE ACETATO', 'HOJAS MILIMETRICAS',
            'PAPEL BOND', 'CUADERNOS RAYADOS', 'BOLIGRAFOS AZULES', 'MARCADORES NEGROS', 'CARPETAS PLASTICAS',
            'CLIPS METALICOS', 'POST-ITS AMARILLOS', 'TIJERAS ESCOLARES', 'PEGAMENTO EN BARRA', 'PLUMONES DE COLORES',
            'CALCULADORA BASICA', 'REGLA DE 30 CM', 'BORRADORES DE NATA', 'SACAPUNTAS METALICO', 'CORRECTOR LIQUIDO'
        ],
        'COSTO': [0.61, 1.33, 1.63, 2.00, 0.66, 2.50, 1.20, 0.50, 1.00, 1.50, 0.20, 0.75, 2.00, 1.20, 3.00, 10.00, 0.80, 0.30, 0.70, 1.50],
        'PRECIO': [1.0, 2.0, 2.5, 3.0, 1.0, 4.0, 2.0, 1.0, 1.50, 2.50, 0.50, 1.20, 3.00, 2.00, 5.00, 15.00, 1.50, 0.50, 1.20, 2.50],
        'ENTRADAS': [50, 0, 0, 0, 0, 100, 50, 200, 75, 60, 300, 150, 40, 80, 50, 20, 100, 250, 120, 90],
        'SALIDAS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        'EXISTENCIAS': [70, 100, 100, 100, 100, 100, 50, 200, 75, 60, 300, 150, 40, 80, 50, 20, 100, 250, 120, 90] # Example updated stock
    }
    st.session_state.df = pd.DataFrame(data)

# --- Inventory Management Functions (copied from notebook) ---

def agregar_entrada(codigo_producto, cantidad):
    """Agrega una cantidad al stock de un producto dado su código.

    Args:
        codigo_producto (int): El código del producto a actualizar.
        cantidad (int): La cantidad a agregar al stock.
    """
    df_current = st.session_state.df

    if 'EXISTENCIAS' not in df_current.columns:
        st.error("Error: La columna 'EXISTENCIAS' no existe en el DataFrame. Por favor, asegúrese de que el DataFrame esté correctamente inicializado.")
        return

    producto_idx = df_current[df_current['CODIGO'] == codigo_producto].index

    if not producto_idx.empty:
        df_current.loc[producto_idx, 'EXISTENCIAS'] += cantidad
        st.session_state.df = df_current # Update session state
        st.success(f"Se agregaron {cantidad} unidades al producto con código {codigo_producto}. Nuevo stock: {df_current.loc[producto_idx, 'EXISTENCIAS'].values[0]}")
    else:
        st.error(f"Error: Producto con código {codigo_producto} no encontrado.")

def registrar_salida(codigo_producto, cantidad):
    """Registra la salida de una cantidad de un producto dado su código,
    asegurando que el stock no caiga por debajo de cero.

    Args:
        codigo_producto (int): El código del producto a actualizar.
        cantidad (int): La cantidad a remover del stock.
    """
    df_current = st.session_state.df

    if 'EXISTENCIAS' not in df_current.columns:
        st.error("Error: La columna 'EXISTENCIAS' no existe en el DataFrame. Por favor, asegúrese de que el DataFrame esté correctamente inicializado.")
        return

    producto_idx = df_current[df_current['CODIGO'] == codigo_producto].index

    if not producto_idx.empty:
        current_stock = df_current.loc[producto_idx, 'EXISTENCIAS'].values[0]
        if current_stock >= cantidad:
            df_current.loc[producto_idx, 'EXISTENCIAS'] -= cantidad
            st.session_state.df = df_current # Update session state
            st.success(f"Se retiraron {cantidad} unidades del producto con código {codigo_producto}. Nuevo stock: {df_current.loc[producto_idx, 'EXISTENCIAS'].values[0]}")
        else:
            st.warning(f"Error: Stock insuficiente para el producto con código {codigo_producto}. Stock actual: {current_stock}, Cantidad solicitada: {cantidad}")
    else:
        st.error(f"Error: Producto con código {codigo_producto} no encontrado.")

def buscar_producto_dinamico(search_term, search_by='PRODUCTO'):
    """Busca productos en el DataFrame 'df' dinámicamente.

    Args:
        search_term (str or int): El término a buscar.
        search_by (str, optional): La columna por la cual buscar ('CODIGO' o 'PRODUCTO').
                                    Por defecto es 'PRODUCTO'.
    """
    df_current = st.session_state.df
    df_filtered = pd.DataFrame()

    if search_by == 'CODIGO':
        try:
            search_term_int = int(search_term)
            df_filtered = df_current[df_current['CODIGO'] == search_term_int]
        except ValueError:
            st.error("Error: Para buscar por 'CODIGO', el término de búsqueda debe ser un número entero.")
            return
    elif search_by == 'PRODUCTO':
        if not isinstance(search_term, str):
            st.error("Error: Para buscar por 'PRODUCTO', el término de búsqueda debe ser una cadena de texto.")
            return
        df_filtered = df_current[df_current['PRODUCTO'].str.lower().str.contains(str(search_term).lower(), na=False)]
    else:
        st.error(f"Error: El parámetro 'search_by' debe ser 'CODIGO' o 'PRODUCTO'. Se recibió: {search_by}")
        return

    if not df_filtered.empty:
        st.write("Productos encontrados:")
        st.dataframe(df_filtered)
    else:
        st.info(f"No se encontraron productos para el término '{search_term}' en '{search_by}'.")

# --- Streamlit UI Elements ---

st.title('Inventory Management Application')
st.write('Welcome to the inventory management system!')

st.subheader('Current Inventory Status')
st.dataframe(st.session_state.df)

# Inventory Operations Section
st.subheader('Inventory Operations')

operation = st.radio("Choose an operation:", ('Add Stock', 'Remove Stock'))

product_code = st.number_input('Enter Product CODIGO:', min_value=1, value=1, key='op_code')
quantity = st.number_input('Enter Quantity:', min_value=1, value=10, key='op_qty')

if operation == 'Add Stock':
    if st.button('Add to Stock'):
        agregar_entrada(product_code, quantity)
        st.subheader('Updated Inventory Status')
        st.dataframe(st.session_state.df)
elif operation == 'Remove Stock':
    if st.button('Remove from Stock'):
        registrar_salida(product_code, quantity)
        st.subheader('Updated Inventory Status')
        st.dataframe(st.session_state.df)

# Product Search Section
st.subheader('Search Products')

search_by_option = st.selectbox('Search by:', ('PRODUCTO', 'CODIGO'))
search_term_input = st.text_input(f'Enter search term for {search_by_option}:', key='search_term')

if st.button('Search'):
    if search_term_input:
        buscar_producto_dinamico(search_term_input, search_by=search_by_option)
    else:
        st.warning("Please enter a search term.")
