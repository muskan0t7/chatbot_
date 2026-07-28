from flask import Flask, render_template, request, jsonify
import chatbot as chatbot

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json()

    question = data.get("message", "").strip()

    if not question:
        return jsonify({
            "reply": "Please enter a question."
        })
    try:
        result = chatbot.search_answer(question)

        return jsonify({
            "title": result["title"],
            "reply": result["content"]
        })

    except Exception as e:
        print("CHATBOT ERROR:", e)

        return jsonify({
            "title": "Error",
            "reply": str(e)
        }), 500



if __name__ == "__main__":
    app.run(debug=True)
