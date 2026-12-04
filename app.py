import os
from flask import Flask, request, render_template_string

app = Flask(__name__)
IVA = 0.16


@app.template_filter("dinero")
def dinero(valor):
    return "${:,.2f}".format(valor)


@app.template_filter("cantidad")
def cantidad(valor):
    return str(int(valor)) if float(valor).is_integer() else str(valor)


PAGINA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cotizador - Empresa MONDONGUERA</title>
<style>
  :root{--azul:#2563eb;--azul-osc:#1d4ed8;--texto:#1f2937;--suave:#6b7280;--borde:#e5e7eb;--fondo:#f3f4f8}
  *{box-sizing:border-box}
  body{margin:0;background:var(--fondo);color:var(--texto);
       font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
  header{background:var(--azul);color:#fff;padding:22px 16px}
  header div{max-width:760px;margin:0 auto}
  header h1{margin:0;font-size:22px}
  header p{margin:4px 0 0;opacity:.85;font-size:14px}
  main{max-width:760px;margin:-16px auto 40px;padding:0 16px}
  .tarjeta{background:#fff;border-radius:14px;padding:20px;margin-bottom:18px;
           box-shadow:0 2px 10px rgba(17,24,39,.07)}
  h2{margin:0 0 14px;font-size:17px}
  label{display:block;font-size:13px;color:var(--suave);margin-bottom:6px}
  input{width:100%;padding:11px 12px;border:1px solid var(--borde);border-radius:9px;
        font-size:15px;background:#fff;color:var(--texto)}
  input:focus{outline:none;border-color:var(--azul);box-shadow:0 0 0 3px rgba(37,99,235,.15)}
  .fila{display:grid;grid-template-columns:2fr 1fr 1fr;gap:10px;margin-bottom:10px}
  .encabezado{font-size:12px;color:var(--suave);text-transform:uppercase;letter-spacing:.04em}
  .botones{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
  button{padding:11px 18px;border-radius:9px;border:1px solid var(--borde);background:#fff;
         color:var(--texto);font-size:15px;cursor:pointer}
  button.principal{background:var(--azul);border-color:var(--azul);color:#fff;font-weight:600}
  button.principal:hover{background:var(--azul-osc)}
  button:hover{border-color:#cbd5e1}
  table{width:100%;border-collapse:collapse;font-size:15px}
  th{text-align:left;font-size:12px;color:var(--suave);text-transform:uppercase;
     letter-spacing:.04em;padding:8px 6px;border-bottom:2px solid var(--borde)}
  td{padding:11px 6px;border-bottom:1px solid var(--borde)}
  .der{text-align:right}
  .totales{margin-top:16px;margin-left:auto;max-width:280px}
  .totales div{display:flex;justify-content:space-between;padding:4px 0;color:var(--suave)}
  .totales .total{color:var(--texto);font-size:22px;font-weight:700;border-top:2px solid var(--borde);
                  margin-top:6px;padding-top:10px}
  .meta{display:flex;justify-content:space-between;color:var(--suave);font-size:14px;margin-bottom:12px}
  @media (max-width:520px){.fila{grid-template-columns:1fr 1fr}.fila input:first-child{grid-column:1/-1}.encabezado{display:none}}
  @media print{body{background:#fff}header,.formulario,.no-print{display:none}
               main{margin:0}.tarjeta{box-shadow:none;padding:0}}
</style>
</head>
<body>
<header><div><h1>Cotizador - Empresa X</h1><p>Genera cotizaciones con IVA en segundos</p></div></header>
<main>
<form method="post" class="tarjeta formulario">
  <h2>Nueva cotización</h2>
  <label for="cliente">Cliente</label>
  <input id="cliente" name="cliente" value="{{ cliente }}" placeholder="Nombre del cliente" required>
  <div class="fila encabezado" style="margin:16px 0 6px"><span>Producto</span><span>Cantidad</span><span>Precio</span></div>
  <div id="filas">
  {% for f in filas %}
    <div class="fila">
      <input name="producto" value="{{ f.producto }}" placeholder="Producto">
      <input name="cantidad" type="number" min="0" step="any" value="{{ f.cantidad }}" placeholder="Cant.">
      <input name="precio" type="number" min="0" step="any" value="{{ f.precio }}" placeholder="Precio">
    </div>
  {% endfor %}
  </div>
  <div class="botones">
    <button type="button" onclick="agregar()">+ Agregar producto</button>
    <button type="submit" class="principal">Cotizar</button>
  </div>
</form>

{% if resultado %}
<section class="tarjeta">
  <div class="meta"><span>Cotización para <strong>{{ cliente }}</strong></span><span id="fecha"></span></div>
  <table>
    <tr><th>Producto</th><th class="der">Cant.</th><th class="der">Precio</th><th class="der">Importe</th></tr>
    {% for r in resultado %}
    <tr><td>{{ r.producto }}</td><td class="der">{{ r.cantidad|cantidad }}</td>
        <td class="der">{{ r.precio|dinero }}</td><td class="der">{{ r.importe|dinero }}</td></tr>
    {% endfor %}
  </table>
  <div class="totales">
    <div><span>Subtotal</span><span>{{ subtotal|dinero }}</span></div>
    <div><span>IVA (16%)</span><span>{{ iva|dinero }}</span></div>
    <div class="total"><span>Total</span><span>{{ total|dinero }}</span></div>
  </div>
  <div class="botones no-print"><button class="principal" onclick="window.print()">Imprimir / Guardar PDF</button></div>
</section>
{% endif %}
</main>
<script>
function agregar(){
  const d=document.createElement('div');
  d.className='fila';
  d.innerHTML='<input name="producto" placeholder="Producto"><input name="cantidad" type="number" min="0" step="any" placeholder="Cant."><input name="precio" type="number" min="0" step="any" placeholder="Precio">';
  document.getElementById('filas').appendChild(d);
}
const f=document.getElementById('fecha');
if(f){f.textContent=new Date().toLocaleDateString('es-MX',{day:'numeric',month:'long',year:'numeric'});}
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
