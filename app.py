import streamlit as st
import pandas as pd
import openai

# API Key (la guardaremos en secrets de Streamlit Cloud)
openai.api_key = st.secrets["OPENAI_API_KEY"]

# --- Cargar Excel como admin ---
@st.cache_data
def cargar_excel():
    df = pd.read_excel("ventas.xlsx")
    return df

df = cargar_excel()

# --- Interfaz ---
st.title("?? Chat con tu Excel (Optimizado)")

st.write("Pregunta lo que quieras sobre el archivo cargado. ?")

pregunta = st.text_input("Escribe tu pregunta:")

if st.button("Preguntar") and pregunta:
    # ?? Buscar datos relevantes en el DataFrame
    palabras = pregunta.split()
    subset = df.copy()
    for p in palabras:
        subset = subset[
            subset.apply(lambda row: row.astype(str).str.contains(p, case=False, na=False).any(), axis=1)
        ]
        if len(subset) > 200:  # límite
            subset = subset.sample(200)  # muestreo

    if subset.empty:
        contexto = df.head(50).to_string()
    else:
        contexto = subset.to_string()

    prompt = f"""
    Tengo un archivo Excel con muchos datos.
    Aquí te paso una parte relevante:
    {contexto}

    El usuario pregunta: {pregunta}

    Responde de forma clara y concisa, basándote SOLO en estos datos.
    """

    respuesta = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Eres un analista experto en datos en Excel."},
            {"role": "user", "content": prompt}
        ]
    )

    st.write("### Respuesta:")
    st.write(respuesta.choices[0].message["content"])