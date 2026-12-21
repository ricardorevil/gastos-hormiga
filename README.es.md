# gastos-hormiga

Registra tus gastos hormiga desde la terminal, con un solo comando corto,
sin cuentas y sin dependencias.

*English version: [README.md](README.md)*

## Por qué existe

Los **gastos hormiga** son esas compras chicas de todos los días — un café
aquí, unas papas allá, un refresco que no planeabas — que una por una
parecen inofensivas, pero juntas se comen una cantidad sorprendente al final
de la semana o del mes.

La mayoría de las apps de presupuesto son pesadas: cuentas, conexión con el
banco, categorías, gráficas. Pero el hábito que de verdad funciona es
chiquito: anotar el gasto en el momento en que pasa, en unos segundos, y
ver tu total semanal contra un presupuesto que tú elegiste. Eso es todo lo
que hace esta herramienta.

- Anota un gasto con un comando corto: `gastos.py add 45 cafe`
- Ve tu semana (de lunes a domingo) y cuánto te queda de tu presupuesto
- Tus datos se quedan en tu computadora, en un archivo JSON simple que es tuyo
- Solo usa la biblioteca estándar de Python 3: no hay nada que instalar

## Requisitos

- Python 3.10 o más nuevo

## Instalación

Clona el repositorio y corre el script directamente:

```bash
git clone https://github.com/<tu-usuario>/gastos-hormiga.git
cd gastos-hormiga
python3 gastos.py --help
```

Si quieres, crea un alias para usarlo desde cualquier carpeta:

```bash
alias gastos="python3 /ruta/a/gastos-hormiga/gastos.py"
```

## Uso

### Agregar un gasto

```bash
python3 gastos.py add 45 cafe
python3 gastos.py add 120.50 "tacos con amigos"
python3 gastos.py add 60 refresco --date 2026-12-20   # gasto de otro día
```

### Poner tu presupuesto semanal

```bash
python3 gastos.py budget 1200
python3 gastos.py budget        # ver el presupuesto actual
```

### Ver los gastos de la semana

```bash
python3 gastos.py list
python3 gastos.py list --weeks-ago 1   # la semana pasada
```

### Resumen semanal

```bash
python3 gastos.py summary
```

Ejemplo de salida:

```
Week of 2026-12-21 to 2026-12-27
  #1    2026-12-21     $45.00  cafe
  #2    2026-12-22    $120.50  tacos con amigos
Total: $165.50 in 2 expense(s)
Budget: $1,200.00 — $1,034.50 left
```

### Borrar un gasto

Usa el id que muestra `list`:

```bash
python3 gastos.py delete 2
```

### Exportar a CSV

```bash
python3 gastos.py export gastos.csv
```

## ¿Dónde se guardan mis datos?

Por defecto, los gastos se guardan en `~/.gastos-hormiga.json`. Puedes
cambiar la ruta con la variable de entorno `GASTOS_HORMIGA_FILE` o con la
opción `--file`:

```bash
GASTOS_HORMIGA_FILE=~/Documentos/gastos.json python3 gastos.py list
python3 gastos.py --file ~/Documentos/gastos.json list
```

El archivo es JSON simple: lo puedes leer, respaldar o procesar con
cualquier otra herramienta.

## Correr los tests

```bash
python3 -m unittest discover -s tests -v
```

## Contribuir

Issues y pull requests son bienvenidos. Manténlo simple: la meta del
proyecto es una herramienta tan chica que de verdad la uses todos los días.

## Licencia

MIT — ver [LICENSE](LICENSE).
