# Modelado y Simulación del Vaciado de un Tanque

## Cómo ejecutar

```bash
python src/modelo.py      # Paso 1: genera datos y gráfica principal
python src/animacion.py   # Paso 2: GIF animado (requiere paso 1)
python src/escenarios.py  # Paso 3: análisis de escenarios
```

## Compilar reporte LaTeX

```bash
cd reporte/
# Copiar cys.cls y cys.bst de la plantilla del profesor aquí
pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
```

## Ramas Git

| Rama | Integrante | Issues |
|---|---|---|
| feature/modelo-sim | Integrante 1 | #1 #2 #3 #4 |
| feature/gif-animacion | Integrante 2 | #5 #6 #7 #8 |
| feature/reporte-latex | Integrante 3 | #9 #10 #11 #12 |
