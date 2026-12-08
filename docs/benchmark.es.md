# Comparación con textstat y textacy

Las fórmulas de legibilidad del español de esTS, [textstat](https://github.com/textstat/textstat) 0.7.13 (`set_lang("es")`) y [textacy](https://textacy.readthedocs.io/) 0.13 (modelo de spaCy `es_core_news_sm` 3.8) sobre los mismos textos: 856 ventanas de 500 palabras, hasta 8 de cada una de las 107 obras en prosa de [`SpanishLiterature`](datasets/spanishliterature.md). Las tres bibliotecas usan los mismos coeficientes, así que la comparación pone a prueba cómo cuentan las oraciones, las palabras y las sílabas.

## Concordancia

La ρ de Spearman es la concordancia con esTS en el orden de los textos; la diferencia es la mediana del valor de la biblioteca menos el de esTS.

| Fórmula | Biblioteca | ρ de Spearman con esTS | Diferencia mediana con esTS |
| :------ | :--------- | :--------------------- | :-------------------------- |
| Szigriszt-Pazos | textstat | 0,96 | +6,9 |
| Szigriszt-Pazos | textacy | 0,92 | +4,6 |
| Fernández Huerta | textstat | 0,96 | +6,6 |
| Fernández Huerta | textacy | 0,92 | +4,3 |
| Gutiérrez de Polini | textstat | 0,97 | -0,4 |
| Crawford | textstat | 0,97 | -0,6 |
| Legibilidad µ | textacy | 0,80 | -0,7 |

textstat y textacy cuentan las sílabas con el diccionario de guionado [pyphen](https://pyphen.org/), que encuentra menos (véase abajo), así que según su facilidad de lectura un texto es de 4 a 7 puntos más fácil y según la fórmula de Crawford medio curso más bajo. El índice de Gutiérrez de Polini cuenta letras en lugar de sílabas, y su fila solo difiere por el recuento de palabras y oraciones. textacy cuenta en la longitud de la palabra la raya del diálogo pegada a ella (`--No`) y el punto de una abreviatura (`Sr.`) y toma los números por palabras, lo que cambia la dispersión de las longitudes de las palabras en que se basa la Legibilidad µ.

## Sílabas

esTS y pyphen dividen de otro modo el 12 % de las 427 mil palabras de las ventanas (8836 de las 39 700 palabras distintas). Entre 100 de estas palabras, extraídas con su frecuencia como peso, esTS acierta en las 97 palabras reales; las otras tres son las letras `l` y `v` y el numeral romano `viii`. pyphen corta las palabras a final de línea, no en sílabas: no separa una letra sola (`a-bue-lo` - `abue-lo`, `u-na` - `una`), no separa un hiato (`dí-a`, `te-ní-a`, `to-re-ar`) y omite algunos cortes dentro de la palabra (`ve-ne-no` - `ve-neno`).

## Velocidad

Una pasada por las 856 ventanas (2,5 millones de caracteres) en un Apple M3 Pro con Python 3.11; para textacy incluye el análisis de spaCy, sin el cual sus fórmulas no se calculan. La tabla da la mediana de tres ejecuciones, que difieren hasta en un 25 %.

| Biblioteca | Tiempo, s | Miles de caracteres por segundo |
| :--------- | :-------- | :------------------------------ |
| esTS | 1,1 | 2229 |
| textstat | 1,1 | 2318 |
| textacy | 35,6 | 70 |

## Reproducción

El script [`scripts/benchmark.py`](https://github.com/SergeyShk/esTS/blob/master/scripts/benchmark.py) se ejecuta en un clon del repositorio, en la primera ejecución descarga el conjunto de datos `SpanishLiterature` (19 MB) en la carpeta indicada e imprime también la muestra de palabras con las sílabas de esTS y de pyphen:

``` bash
uv run --with textstat==0.7.13 --with textacy==0.13.0 \
    --with "es_core_news_sm @ https://github.com/explosion/spacy-models/releases/download/es_core_news_sm-3.8.0/es_core_news_sm-3.8.0-py3-none-any.whl" \
    python scripts/benchmark.py benchmark_data
```
