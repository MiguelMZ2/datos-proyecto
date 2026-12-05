from flask import Flask, jsonify
import pyodbc

app = Flask(__name__)

# CONFIGURACIÓN DE LA CONEXIÓN
conn_str = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost,1433;"
    "DATABASE=Escuela;"
    "UID=sa;"
    "PWD=PracticaSQL2026!;"
    "TrustServerCertificate=yes;"
)


@app.route("/")
def inicio():
    return (
        "<h1>App Web conectada a SQL Server</h1>"
        "<p>Ve a la ruta <b>/ticket</b> para ver la consulta.</p>"
    )


@app.route("/ticket")
def mostrar_ticket():
    try:
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()

        query = """
        SELECT
            p.id_pedido,
            c.nombre,
            pr.nombre,
            d.cantidad,
            pr.precio,
            (d.cantidad * pr.precio) AS subtotal
        FROM DETALLE_PEDIDO d
        JOIN PEDIDOS p ON d.id_pedido = p.id_pedido
        JOIN CLIENTES c ON p.id_cliente = c.id_cliente
        JOIN PRODUCTOS pr ON d.id_producto = pr.id_producto;
        """

        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()

        resultado = []
        for r in rows:
            resultado.append({
                "Ticket": r[0],
                "Cliente": r[1],
                "Producto": r[2],
                "Cantidad": r[3],
                "Precio Unitario": float(r[4]),
                "Subtotal": float(r[5]),
            })

        return jsonify(resultado)
    except Exception as e:
        return jsonify({"Error de conexión": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)