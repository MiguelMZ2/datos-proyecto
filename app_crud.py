from flask import Flask, jsonify, request
import pyodbc

app = Flask(__name__)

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


@app.route("/")
def inicio():
    return """
    <h1>CRUD de CLIENTES</h1>
    <ul>
        <li><b>GET</b> /clientes - listar todos</li>
        <li><b>GET</b> /clientes/&lt;id&gt; - ver uno</li>
        <li><b>POST</b> /clientes - crear (JSON)</li>
        <li><b>PUT</b> /clientes/&lt;id&gt; - actualizar (JSON)</li>
        <li><b>DELETE</b> /clientes/&lt;id&gt; - eliminar</li>
    </ul>
    """


@app.route("/clientes", methods=["GET"])
def listar_clientes():
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT id_cliente, nombre, correo FROM CLIENTES")
        rows = cursor.fetchall()
        conn.close()
        data = [
            {"id_cliente": r[0], "nombre": r[1], "correo": r[2]}
            for r in rows
        ]
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/clientes/<int:id_cliente>", methods=["GET"])
def obtener_cliente(id_cliente):
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id_cliente, nombre, correo FROM CLIENTES WHERE id_cliente = ?",
            (id_cliente,),
        )
        r = cursor.fetchone()
        conn.close()
        if not r:
            return jsonify({"error": "Cliente no encontrado"}), 404
        return jsonify({"id_cliente": r[0], "nombre": r[1], "correo": r[2]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/clientes", methods=["POST"])
def crear_cliente():
    try:
        datos = request.get_json()
        if not datos or "nombre" not in datos:
            return jsonify({"error": "Falta el campo 'nombre'"}), 400
        correo = datos.get("correo") or datos.get("email")
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO CLIENTES (nombre, correo) OUTPUT INSERTED.id_cliente VALUES (?, ?)",
            (datos["nombre"], correo),
        )
        nuevo_id = cursor.fetchone()[0]
        conn.commit()
        conn.close()
        return jsonify({"mensaje": "Cliente creado", "id_cliente": nuevo_id}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/clientes/<int:id_cliente>", methods=["PUT"])
def actualizar_cliente(id_cliente):
    try:
        datos = request.get_json()
        if not datos:
            return jsonify({"error": "Body vacío"}), 400
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM CLIENTES WHERE id_cliente = ?", (id_cliente,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({"error": "Cliente no encontrado"}), 404

        campos = []
        valores = []
        if "nombre" in datos:
            campos.append("nombre = ?")
            valores.append(datos["nombre"])
        if "correo" in datos:
            campos.append("correo = ?")
            valores.append(datos["correo"])
        elif "email" in datos:
            campos.append("correo = ?")
            valores.append(datos["email"])

        if not campos:
            conn.close()
            return jsonify({"error": "No hay campos para actualizar"}), 400

        valores.append(id_cliente)
        cursor.execute(
            f"UPDATE CLIENTES SET {', '.join(campos)} WHERE id_cliente = ?",
            valores,
        )
        conn.commit()
        conn.close()
        return jsonify({"mensaje": "Cliente actualizado"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/clientes/<int:id_cliente>", methods=["DELETE"])
def eliminar_cliente(id_cliente):
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM CLIENTES WHERE id_cliente = ?", (id_cliente,))
        filas = cursor.rowcount
        conn.commit()
        conn.close()
        if filas == 0:
            return jsonify({"error": "Cliente no encontrado"}), 404
        return jsonify({"mensaje": "Cliente eliminado"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)