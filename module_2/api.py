from flask import Flask, request, jsonify

app = Flask(__name__)
items = []


@app.get("/items")
def list_items():
    return jsonify(items)


@app.post("/items")
def create_item():
    item = request.get_json()
    item["id"] = len(items) + 1
    items.append(item)
    return jsonify(item), 201


if __name__ == "__main__":
    app.run(port=5000)
