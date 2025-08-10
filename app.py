from flask import Flask, render_template, request, jsonify
import pandas as pd
import os
import google.generativeai as genai

app = Flask(__name__)

# Configure Google Generative AI
genai.configure(api_key="AIzaSyDL597KzoNj2P5n-aU-5znC3U14ApKAA78")
model = genai.GenerativeModel("gemini-2.5-flash")

# Load CSV data
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "sample_warehouse_inventory.csv")
df = pd.read_csv(csv_path)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    question = request.json.get("question", "")
    if not question.strip():
        return jsonify({"answer": "Please enter a question."})

    context = f"""
    You are a warehouse assistant. Use the following inventory data to answer.

    Data:
    {df.to_csv(index=False)}

    Question: {question}
    Only answer based on the data.
    """
    response = model.generate_content(context)
    return jsonify({"answer": response.text})

@app.route("/getrid", methods=["POST"])
def get_rid():
    try:
        result = Get_Rid_Material(df.to_csv(index=False))
        return jsonify({"result": result})
    except Exception as e:
        return jsonify({"result": f"Error: {str(e)}"})

def Get_Rid_Material(data):
    prompt = f"""
You are a warehouse inventory and waste management expert.

Below is a table showing items stored in a warehouse. For each item:
- Analyze the name to infer the material type (e.g., metal, plastic, chemical, electronic, organic, unknown)
- Consider how long it's been stored (Days Stored)
- Use expert judgment to decide whether the item should be disposed of or kept
- Explain the reason for disposal, if applicable
- Suggest an appropriate, environmentally responsible disposal method

Respond ONLY with a markdown table using this format:
Material | Days Stored | Material Type | Should Dispose | Reason | Disposal Method

Here is the data:
{data}
"""
    response = model.generate_content(prompt)
    return response.text

if __name__ == "__main__":
    app.run(debug=True)
