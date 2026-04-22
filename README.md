# Proyecto final EDO - Modelado y Simulación del Vaciado de un Tanque

## Información del Proyecto

**Materia:** Ecuaciones Diferenciales 5.C
**Profesor:** Mtro. Alonso Guadalupe Hernández Mendoza

**Integrantes:**

* 243842 – González Abarca, Edy Jordan
* 243790 – Mazariegos Laguna, Carlos Andrés
* 243733 – Ramírez Trujillo, Karolina Guadalupe

---

## Descripción

Este proyecto desarrolla el modelado matemático del vaciado de un tanque cilíndrico utilizando la Ley de Torricelli.

Se formula una ecuación diferencial ordinaria (EDO) de primer orden, la cual se resuelve de forma:

* Analítica (expresión cerrada)
* Numérica (método RK45 con `scipy.integrate`)

Además, se implementa:

* Visualización del sistema
* Animación tipo GIF del vaciado
* Análisis de escenarios
* Modelo predictivo aplicado a consumo doméstico

---

## Requisitos

Instalar las siguientes librerías:

```bash
pip install numpy matplotlib scipy
```

---

## Ejecución

```bash
python src/modelo.py      # Genera datos y gráfica principal
python src/animacion.py   # Genera animación GIF
python src/escenarios.py  # Análisis de escenarios
```

---

## Salidas generadas

En la carpeta `output/`:

* `grafica_altura_tiempo.png`
* `grafica_escenarios.png`
* `grafica_tiempo_diametro.png`
* `animacion_tanque.gif`
* `t_sim.npy`, `h_sim.npy`

---

## Reporte

El reporte técnico fue elaborado en LaTeX y se encuentra en:

```
reporte/
```

Para compilar:

```bash
cd reporte/
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

---

## Supuestos del modelo

* Fluido ideal (sin viscosidad)
* Orificio pequeño respecto al tanque
* Tanque de sección constante (cilíndrico)
* Sin entrada de agua durante el vaciado
* Coeficiente de descarga constante

---

## Notas

El modelo presenta comportamiento no lineal debido a la relación:

dh/dt ∝ √h

Esto provoca un vaciado rápido al inicio y más lento conforme disminuye la altura del fluido.
