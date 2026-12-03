import os
from flask import Flask, request, render_template_string

app = Flask(__name__)
IVA = 0.16

PAGINA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cotizador - Empresa X</title>
<style>
  body{font-family:Arial,sans-serif;max-width:640px;margin:24px auto;padding:0 12px;color:#222}
  h1{font-size:22px} table{width:100%;border-collapse:collapse;margin:12px 0}
  th,td{border-bottom:1px solid #ddd;padding:6px;text-align:left}
  input{padding:6px;width:100%;box-sizing:border-box}
  button{padding:8px 14px;margin:4px 4px 4px 0;cursor:pointer}
  .total{font-size:18px;text-align:right}
  @media print{form,.no-print{display:none}}
</style>
</head>
<body>
<h1>Cotizador - Empresa X</h1>
<form method="post">
  <label>Cliente</label>
  <input name="cliente" value="{{ cliente }}" placeholder="Nombre del cliente" required>
  <table>
    <thead><tr><th>Producto</th><th>Cant.</th><th>Precio</th></tr></thead>
    <tbody id="filas">
    {% for f in filas %}
      <tr>
        <td><input name="producto" value="{{ f.producto }}"></td>
        <td><input name="cantidad" type="number" min="0" step="any" value="{{ f.cantidad }}"></td>
        <td><input name="precio" type="number" min="0" step="any" value="{{ f.precio }}"></td>
      </tr>
    {% endfor %}
    </tbody>
  </table>
  <button type="button" onclick="agregar()">+ Agregar producto</button>
  <button type="submit">Cotizar</button>
</form>

{% if resultado %}
<h2>Cotización para {{ cliente }}</h2>
<table>
  <tr><th>Producto</th><th>Cant.</th><th>Precio</th><th>Importe</th></tr>
  {% for r in resultado %}
  <tr><td>{{ r.producto }}</td><td>{{ r.cantidad }}</td><td>${{ '%.2f'|format(r.precio) }}</td><td>${{ '%.2f'|format(r.importe) }}</td></tr>
  {% endfor %}
</table>
<p class="total">Subtotal: ${{ '%.2f'|format(subtotal) }}<br>
IVA (16%): ${{ '%.2f'|format(iva) }}<br>
<strong>Total: ${{ '%.2f'|format(total) }}</strong></p>
<button class="no-print" onclick="window.print()">Imprimir / Guardar PDF</button>
{% endif %}

<script>
function agregar(){
  const t=document.getElementById('filas');
  const tr=document.createElement('tr');
  tr.innerHTML='<td><input name="producto"></td><td><input name="cantidad" type="number" min="0" step="any"></td><td><input name="precio" type="number" min="0" step="any"></td>';
  t.appendChild(tr);
}
</script>
</body>
</html>"""


def numero(texto):
    try:
        return float(texto)
    except (TypeError, ValueError):
        return 0.0


@app.route("/", methods=["GET", "POST"])
def inicio():
    cliente = ""
    filas = [{"producto": "", "cantidad": "", "precio": ""} for _ in range(3)]
    resultado, subtotal, iva, total = [], 0.0, 0.0, 0.0

    if request.method == "POST":
        cliente = request.form.get("cliente", "").strip()
        productos = request.form.getlist("producto")
        cantidades = request.form.getlist("cantidad")
        precios = request.form.getlist("precio")
        filas = []
        for p, c, pr in zip(productos, cantidades, precios):
            filas.append({"producto": p, "cantidad": c, "precio": pr})
            if p.strip():
                cant, precio = numero(c), numero(pr)
                resultado.append({"producto": p.strip(), "cantidad": cant,
                                  "precio": precio, "importe": cant * precio})
        subtotal = sum(r["importe"] for r in resultado)
        iva = subtotal * IVA
        total = subtotal + iva

    return render_template_string(PAGINA, cliente=cliente, filas=filas,
                                  resultado=resultado, subtotal=subtotal,
                                  iva=iva, total=total)


@app.route("/salud")
def salud():
    return "ok"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
