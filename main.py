import requests
import pandas as pd
import matplotlib.pyplot as plt

# =========================
# CONFIGURACIÓN
# =========================

INDICADOR_EDUCACION = "SE.SEC.ENRR"      # Educación secundaria (mejor que alfabetización)
INDICADOR_PIB = "NY.GDP.PCAP.CD"        # PIB per cápita

PAISES = ["CO", "MX", "BR", "US", "AR"]  # Colombia, México, Brasil, USA, Argentina

BASE_URL = "http://api.worldbank.org/v2/country"

# =========================
# FUNCIONES
# =========================

def obtener_datos(indicador, pais):
    url = f"{BASE_URL}/{pais}/indicator/{indicador}?format=json&per_page=100"
    
    try:
        response = requests.get(url, timeout=10)

        # Validar respuesta HTTP
        if response.status_code != 200:
            print(f"⚠️ Error HTTP {response.status_code} en {pais}")
            return pd.DataFrame()

        # Intentar convertir a JSON
        data = response.json()

        if not data or len(data) < 2:
            print(f"⚠️ Sin datos para {pais}")
            return pd.DataFrame()

        records = data[1]

        df = pd.DataFrame(records)
        df = df[['date', 'value']]

        df['value'] = pd.to_numeric(df['value'], errors='coerce')
        df['pais'] = pais

        return df.rename(columns={'value': indicador})

    except Exception as e:
        print(f"❌ Error en {pais}: {e}")
        return pd.DataFrame()

def construir_dataset():
    dfs = []

    for pais in PAISES:
        print(f"📥 Descargando datos de {pais}...")

        educacion = obtener_datos(INDICADOR_EDUCACION, pais)
        pib = obtener_datos(INDICADOR_PIB, pais)

        if educacion.empty or pib.empty:
            continue

        df = pd.merge(educacion, pib, on=['date', 'pais'])
        dfs.append(df)

    df_final = pd.concat(dfs)
    df_final = df_final.sort_values(by=['pais', 'date'])

    return df_final


def analizar_datos(df):
    print("\n📊 COLUMNAS:")
    print(df.columns)

    print("\n📊 INFO:")
    print(df.info())

    print("\n📊 DESCRIPCIÓN:")
    print(df.describe())

    print("\n📊 CORRELACIÓN GLOBAL:")
    print(df.corr(numeric_only=True))


def analisis_por_pais(df):
    print("\n📊 PROMEDIO POR PAÍS:")
    print(df.groupby("pais").mean(numeric_only=True))


def graficar_pib(df):
    import matplotlib.pyplot as plt

    plt.figure()

    for pais in df['pais'].unique():
        subset = df[df['pais'] == pais]
        subset = subset.sort_values(by='date')

        plt.plot(subset['date'], subset['NY.GDP.PCAP.CD'], label=pais)

    plt.legend()
    plt.xticks(rotation=45)
    plt.title("PIB per cápita por país")
    plt.xlabel("Año")
    plt.ylabel("USD")

    plt.tight_layout()
    plt.savefig("outputs/pib_por_pais.png")
    plt.show()
    
def graficar_educacion(df):
    import matplotlib.pyplot as plt

    plt.figure()

    for pais in df['pais'].unique():
        subset = df[df['pais'] == pais]
        subset = subset.sort_values(by='date')

        plt.plot(subset['date'], subset['SE.SEC.ENRR'], label=pais)

    plt.legend()
    plt.xticks(rotation=45)
    plt.title("Educación secundaria por país")
    plt.xlabel("Año")
    plt.ylabel("% Matrícula")

    plt.tight_layout()
    plt.savefig("outputs/educacion_por_pais.png")
    plt.show()

def graficar_relacion(df):
    import matplotlib.pyplot as plt

    plt.figure()

    for pais in df['pais'].unique():
        subset = df[df['pais'] == pais]

        plt.scatter(
            subset['SE.SEC.ENRR'],
            subset['NY.GDP.PCAP.CD'],
            label=pais
        )

    plt.legend()
    plt.title("Relación Educación vs PIB")
    plt.xlabel("Educación (%)")
    plt.ylabel("PIB per cápita (USD)")

    plt.tight_layout()
    plt.savefig("outputs/relacion_educacion_pib.png")
    plt.show()

def guardar_datos(df):
    df.to_csv("data/datos_multipaís.csv", index=False)


# =========================
# MAIN
# =========================

def main():
    print("🚀 Iniciando análisis socioeconómico...")

    df = construir_dataset()

    if df.empty:
        print("❌ No se pudieron construir los datos")
        return

    # 🔥 LIMPIEZA DE DATOS (AQUÍ VA)
    df = df.dropna(subset=['SE.SEC.ENRR', 'NY.GDP.PCAP.CD'])

    guardar_datos(df)
    analizar_datos(df)
    analisis_por_pais(df)

    graficar_pib(df)
    graficar_educacion(df)
    graficar_relacion(df)  # 👈 agrega esta también

    print("\n✅ Análisis finalizado correctamente")
    
if __name__ == "__main__":
    main()