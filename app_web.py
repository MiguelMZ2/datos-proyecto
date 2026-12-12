from flask import Flask, render_template_string, request, redirect, url_for, flash
import pyodbc

app = Flask(__name__)
app.secret_key = "clave_secreta_crud"

conn_str = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost,1433;"
    "DATABASE=Escuela;"
    "UID=sa;"
    "PWD=PracticaSQL2026!;"
    "TrustServerCertificate=yes;"
)


def get_conn():
    return pyodbc.connect(conn_str)


PLANTILLA = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>CRUD Clientes</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f8; margin: 0; padding: 20px; }
        .contenedor { max-width: 900px; margin: auto; background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,.1); }
        h1 { color: #2c3e50; text-align: center; }
        h2 { color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 5px; }
        form { display: grid; grid-template-columns: 1fr 1fr auto; gap: 10px; margin-bottom: 20px; }
        input { padding: 10px; border: 1px solid #ccc; border-radius: 6px; font-size: 14px; }
        button { padding: 10px 18px; border: none; border-radius: 6px; cursor: pointer; font-size: 14px; color: white; }
        .btn-crear { background: #27ae60; }
        .btn-crear:hover { background: #219150; }
        .btn-editar { background: #f39c12; padding: 6px 10px; font-size: 12px; }
        .btn-eliminar { background: #e74c3c; padding: 6px 10px; font-size: 12px; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        th, td { padding: 10px; border-bottom: 1px solid #eee; text-align: left; }
        th { background: #3498db; color: white; }
        tr:hover { background: #f9f9f9; }
        .mensaje { padding: 10px; border-radius: 6px; margin-bottom: 15px; }
        .ok { background: #d4edda; color: #155724; }
        .error { background: #f8d7da; color: #721c24; }
        .acciones { display: flex; gap: 6px; }
        a { text-decoration: none; }
        .editando { background: #fff3cd; }
        .cancelar { color: #e74c3c; font-size: 13px; margin-left: 10px; }
    </style>
</head>
<body>
<div class="contenedor">
    <h1>CRUD de Clientes</h1>

    {% with msgs = get_flashed_messages(with_categories=true) %}
        {% for cat, msg in msgs %}
            <div class="mensaje {{ cat }}">{{ msg }}</div>
        {% endfor %}
    {% endwith %}

    <h2>{{ 'Editar cliente' if editar else 'Nuevo cliente' }}</h2>
    <form method="POST" action="{{ url_for('guardar') }}">
        {% if editar %}
            <input type="hidden" name="id_cliente" value="{{ editar[0] }}">
        {% endif %}
        <input type="text" name="nombre" placeholder="Nombre del cliente" value="{{ editar[1] if editar else '' }}" required>
        <input type="email" name="correo" placeholder="Correo electrónico" value="{{ editar[2] if editar else '' }}">
        <button type="submit" class="btn-crear">
            {{ 'Guardar cambios' if editar else 'Agregar' }}
        </button>
    </form>
    {% if editar %}
        <a class="cancelar" href="{{ url_for('index') }}">Cancelar edición</a>
    {% endif %}

    <h2>Lista de clientes</h2>
    <table>
        <thead>
            <tr>
                <th>ID</th><th>Nombre</th><th>Correo</th><th>Acciones</th>
            </tr>
        </thead>
        <tbody>
            {% for c in clientes %}
            <tr class="{{ 'editando' if editar and editar[0] == c[0] else '' }}">
                <td>{{ c[0] }}</td>
                <td>{{ c[1] }}</td>
                <td>{{ c[2] or '-' }}</td>
                <td class="acciones">
                    <a href="{{ url_for('editar', id_cliente=c[0]) }}">
                        <button type="button" class="btn-editar">Editar</button>
                    </a>
                    <a href="{{ url_for('eliminar', id_cliente=c[0]) }}" onclick="return confirm('¿Eliminar a {{ c[1] }}?')">
                        <button type="button" class="btn-eliminar">Eliminar</button>
                    </a>
                </td>
            </tr>
            {% else %}
            <tr><td colspan="4" style="text-align:center; color:#888;">No hay clientes registrados</td></tr>
            {% endfor %}
        </tbody>
    </table>
</div>
</body>
</html>
"""


@app.route("/")
def index():
    editar = None
    if request.args.get("editar"):
        try:
            conn = get_conn()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id_cliente, nombre, correo FROM CLIENTES WHERE id_cliente = ?",
                (int(request.args["editar"]),),
            )
            editar = cursor.fetchone()
            conn.close()
        except Exception as e:
            flash(f"Error al cargar: {e}", "error")

    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT id_cliente, nombre, correo FROM CLIENTES ORDER BY id_cliente")
        clientes = cursor.fetchall()
        conn.close()
    except Exception as e:
        clientes = []
        flash(f"Error de conexión: {e}", "error")

    return render_template_string(PLANTILLA, clientes=clientes, editar=editar)


@app.route("/guardar", methods=["POST"])
def guardar():
    id_cliente = request.form.get("id_cliente")
    nombre = request.form.get("nombre", "").strip()
    correo = request.form.get("correo", "").strip() or None

    if not nombre:
        flash("El nombre es obligatorio", "error")
        return redirect(url_for("index"))

    try:
        conn = get_conn()
        cursor = conn.cursor()
        if id_cliente:
            cursor.execute(
                "UPDATE CLIENTES SET nombre = ?, correo = ? WHERE id_cliente = ?",
                (nombre, correo, int(id_cliente)),
            )
            flash("Cliente actualizado correctamente", "ok")
        else:
            cursor.execute(
                "INSERT INTO CLIENTES (nombre, correo) VALUES (?, ?)",
                (nombre, correo),
            )
            flash("Cliente agregado correctamente", "ok")
        conn.commit()
        conn.close()
    except Exception as e:
        flash(f"Error al guardar: {e}", "error")

    return redirect(url_for("index"))


@app.route("/editar/<int:id_cliente>")
def editar(id_cliente):
    return redirect(url_for("index", editar=id_cliente))


@app.route("/eliminar/<int:id_cliente>")
def eliminar(id_cliente):
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM CLIENTES WHERE id_cliente = ?", (id_cliente,))
        conn.commit()
        conn.close()
        flash("Cliente eliminado", "ok")
    except Exception as e:
        flash(f"Error al eliminar: {e}", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)