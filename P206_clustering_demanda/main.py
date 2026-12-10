import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import (
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)


def raiz_proyecto():
    try:
        base = Path(__file__).resolve().parent
    except NameError:
        base = Path.cwd().resolve()
    for candidata in (base, base.parent):
        if (candidata / "tests").is_dir():
            return candidata
    return base


BASE = raiz_proyecto()
SALIDA = BASE / "submission"
NOMBRE_DATOS = "demanda_comercial.csv.gz"
HORAS = [f"H{h:02d}" for h in range(1, 25)]
COLUMNAS_PERFIL = [f"P{h:02d}" for h in range(1, 25)]
DIAS_SEMANA = np.array(
    ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
)
K_MIN = 2
K_MAX = 10
K_MIN_SELECCION = 3
SEMILLA = 42
MUESTRA_POR_CLUSTER = 15
COLORES = plt.get_cmap("tab10").colors


def localizar_datos():
    if len(sys.argv) > 1 and Path(sys.argv[1]).is_file():
        return Path(sys.argv[1])
    candidatos = [
        BASE / NOMBRE_DATOS,
        BASE / "data" / NOMBRE_DATOS,
        BASE / "datos" / NOMBRE_DATOS,
        BASE.parent / NOMBRE_DATOS,
        BASE.parent / "data" / NOMBRE_DATOS,
        Path.cwd() / NOMBRE_DATOS,
        Path.cwd() / "data" / NOMBRE_DATOS,
    ]
    for ruta in candidatos:
        if ruta.is_file():
            return ruta
    for raiz in (BASE, Path.cwd()):
        for ruta in raiz.rglob(NOMBRE_DATOS):
            return ruta
    raise FileNotFoundError(f"No se encontró {NOMBRE_DATOS}")


def cargar_datos():
    df = pd.read_csv(localizar_datos(), parse_dates=["Fecha"])
    df = df.drop_duplicates(subset="Fecha").sort_values("Fecha").set_index("Fecha")
    df = df[HORAS].apply(pd.to_numeric, errors="coerce")
    df = df.interpolate(limit_direction="both")
    return df.dropna()


def normalizar_perfiles(datos):
    perfiles = datos.div(datos.mean(axis=1), axis=0)
    perfiles.columns = COLUMNAS_PERFIL
    return perfiles


def graficar_demanda(totales):
    gwh = totales / 1e6
    fig, ax = plt.subplots(figsize=(12, 5), constrained_layout=True)
    ax.plot(gwh.index, gwh.to_numpy(), color=COLORES[0], linewidth=0.6, alpha=0.6, label="Diaria")
    ax.plot(
        gwh.index,
        gwh.rolling(30, center=True, min_periods=1).mean().to_numpy(),
        color=COLORES[3],
        linewidth=1.8,
        label="Media móvil 30 días",
    )
    ax.set_title("Demanda comercial diaria")
    ax.set_xlabel("Fecha")
    ax.set_ylabel("Demanda diaria (GWh)")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.savefig(SALIDA / "demanda-comercial.png", dpi=150)
    plt.close(fig)


def evaluar_k(perfiles):
    matriz = perfiles.to_numpy()
    filas = []
    for k in range(K_MIN, K_MAX + 1):
        modelo = KMeans(n_clusters=k, n_init=20, random_state=SEMILLA).fit(matriz)
        filas.append(
            {
                "k": k,
                "inercia": modelo.inertia_,
                "silhouette": silhouette_score(matriz, modelo.labels_),
                "calinski_harabasz": calinski_harabasz_score(matriz, modelo.labels_),
                "davies_bouldin": davies_bouldin_score(matriz, modelo.labels_),
            }
        )
    tabla = pd.DataFrame(filas)
    elegibles = tabla[tabla["k"] >= K_MIN_SELECCION]
    k_optimo = int(elegibles.loc[elegibles["silhouette"].idxmax(), "k"])
    tabla["seleccionado"] = tabla["k"] == k_optimo
    tabla.to_csv(SALIDA / "cluster-selection.csv", index=False, float_format="%.6f")
    return k_optimo


def asignar_clusters(perfiles, totales, k):
    modelo = KMeans(n_clusters=k, n_init=50, random_state=SEMILLA).fit(perfiles.to_numpy())
    crudas = pd.Series(modelo.labels_, index=perfiles.index)
    orden = totales.groupby(crudas).mean().sort_values(ascending=False).index
    mapa = {antiguo: nuevo for nuevo, antiguo in enumerate(orden, start=1)}
    return crudas.map(mapa)


def guardar_dias(perfiles, totales, etiquetas):
    tabla = pd.DataFrame(index=perfiles.index)
    tabla["dia_semana"] = DIAS_SEMANA[perfiles.index.dayofweek.to_numpy()]
    tabla["demanda_total"] = totales
    tabla["cluster"] = etiquetas
    tabla = pd.concat([tabla, perfiles], axis=1)
    tabla.to_csv(SALIDA / "demanda-comercial-dias.csv", index_label="Fecha", float_format="%.6f")


def guardar_clusters(perfiles, totales, etiquetas):
    centroides = perfiles.groupby(etiquetas).mean()
    dias = pd.Series(DIAS_SEMANA[perfiles.index.dayofweek.to_numpy()], index=perfiles.index)
    resumen = pd.DataFrame(
        {
            "n_dias": etiquetas.value_counts().sort_index(),
            "proporcion": etiquetas.value_counts(normalize=True).sort_index(),
            "demanda_media_diaria": totales.groupby(etiquetas).mean(),
            "dia_dominante": dias.groupby(etiquetas).agg(lambda s: s.value_counts().idxmax()),
        }
    )
    tabla = pd.concat([resumen, centroides], axis=1)
    tabla.to_csv(SALIDA / "demanda-comercial-clusters.csv", index_label="cluster", float_format="%.6f")
    return tabla


def graficar_perfiles(perfiles, etiquetas, resumen):
    horas = np.arange(1, 25)
    centroides = perfiles.groupby(etiquetas).mean()
    desviaciones = perfiles.groupby(etiquetas).std()
    fig, ax = plt.subplots(figsize=(10, 5.5), constrained_layout=True)
    for cluster, centroide in centroides.iterrows():
        color = COLORES[(cluster - 1) % len(COLORES)]
        fila = resumen.loc[cluster]
        etiqueta = f"Cluster {cluster} - {int(fila['n_dias'])} días ({fila['dia_dominante']})"
        ax.plot(horas, centroide.to_numpy(), color=color, linewidth=2.2, label=etiqueta)
        ax.fill_between(
            horas,
            (centroide - desviaciones.loc[cluster]).to_numpy(),
            (centroide + desviaciones.loc[cluster]).to_numpy(),
            color=color,
            alpha=0.15,
        )
    ax.set_title("Perfiles típicos de demanda comercial por cluster")
    ax.set_xlabel("Hora del día")
    ax.set_ylabel("Demanda relativa (media diaria = 1)")
    ax.set_xticks(horas)
    ax.grid(alpha=0.3)
    ax.legend()
    fig.savefig(SALIDA / "demanda-comercial-perfiles.png", dpi=150)
    plt.close(fig)


def graficar_patrones(perfiles, etiquetas):
    horas = np.arange(1, 25)
    centroides = perfiles.groupby(etiquetas).mean()
    k = len(centroides)
    columnas = min(k, 3)
    filas = int(np.ceil(k / columnas))
    rng = np.random.default_rng(SEMILLA)
    fig, ejes = plt.subplots(
        filas,
        columnas,
        figsize=(4.8 * columnas, 4.2 * filas),
        sharex=True,
        sharey=True,
        constrained_layout=True,
        squeeze=False,
    )
    ejes = ejes.ravel()
    valores = etiquetas.to_numpy()
    for ax, (cluster, centroide) in zip(ejes, centroides.iterrows()):
        posiciones = np.flatnonzero(valores == cluster)
        tamano = min(MUESTRA_POR_CLUSTER, len(posiciones))
        for posicion in rng.choice(posiciones, size=tamano, replace=False):
            ax.plot(horas, perfiles.iloc[posicion].to_numpy(), color="0.7", linewidth=0.8)
        ax.plot(
            horas,
            centroide.to_numpy(),
            color=COLORES[(cluster - 1) % len(COLORES)],
            linewidth=2.8,
        )
        ax.set_title(f"Cluster {cluster}")
        ax.set_xticks(horas[::3])
        ax.grid(alpha=0.3)
    for ax in ejes[k:]:
        ax.set_visible(False)
    fig.supxlabel("Hora del día")
    fig.supylabel("Demanda relativa (media diaria = 1)")
    fig.suptitle("Ejemplos de días por cluster y su perfil típico")
    fig.savefig(SALIDA / "demanda-comercial-patrones-ejemplo.png", dpi=150)
    plt.close(fig)


def guardar_perfil_recibido(datos, perfiles, etiquetas):
    centroides = perfiles.groupby(etiquetas).mean()
    perfil = perfiles.iloc[-1].to_numpy()
    distancias = np.linalg.norm(centroides.to_numpy() - perfil, axis=1)
    cluster = centroides.index[distancias.argmin()]
    tabla = pd.DataFrame(
        {
            "Fecha": datos.index[-1],
            "hora": np.arange(1, 25),
            "demanda": datos.iloc[-1].to_numpy(),
            "perfil": perfil,
            "centroide": centroides.loc[cluster].to_numpy(),
            "cluster": cluster,
            "distancia": distancias.min(),
        }
    )
    tabla.to_csv(SALIDA / "perfil-recibido.csv", index=False, float_format="%.6f")


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    datos = cargar_datos()
    totales = datos.sum(axis=1)
    perfiles = normalizar_perfiles(datos)
    graficar_demanda(totales)
    k = evaluar_k(perfiles)
    etiquetas = asignar_clusters(perfiles, totales, k)
    guardar_dias(perfiles, totales, etiquetas)
    resumen = guardar_clusters(perfiles, totales, etiquetas)
    graficar_perfiles(perfiles, etiquetas, resumen)
    graficar_patrones(perfiles, etiquetas)
    guardar_perfil_recibido(datos, perfiles, etiquetas)


if __name__ == "__main__":
    main()