from flask import Flask, render_template, request, jsonify, send_file
from agents.listen_agent import ListenAgent
from agents.detection_agent import DetectionAgent
from agents.selection_agent import SelectionAgent
from agents.recommend_agent import RecommendAgent

# PDF generation imports (required for download)
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

app = Flask(__name__)

# Initialize agents
listen_agent = ListenAgent()
detection_agent = DetectionAgent()
selection_agent = SelectionAgent()
recommend_agent = RecommendAgent()


# ---------------------- MAIN PIPELINE ---------------------- #
def generate_poem(data: dict) -> dict:
    """ Pipeline:
        1. ListenAgent → read questionnaire
        2. DetectionAgent → normalize emotion
        3. SelectionAgent → choose tone/style/length
        4. RecommendAgent → returns final + variants
    """

    # 1) extract answers
    user_profile = listen_agent.process_answers(data)

    # 2) emotion
    emotion_label = data.get("emotion_label")
    emotion_confidence = data.get("emotion_confidence", 0.0)
    emotion_info = detection_agent.process_emotion(emotion_label, emotion_confidence)

    # 3) planning stage
    poem_plan = selection_agent.create_plan(user_profile, emotion_info)

    # 4) poem generation
    result = recommend_agent.generate_poems(poem_plan, user_profile, emotion_info)

    return result


# ---------------------- ROUTES ---------------------- #
@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/generate_poem", methods=["POST"])
def api_generate_poem():
    try:
        data = request.get_json(force=True)
        output = generate_poem(data)
        return jsonify(output), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- PDF EXPORT FEATURE ---------------- #
@app.route("/download_pdf", methods=["POST"])
def download_pdf():
    """ Create and return poem as PDF """
    try:
        data = request.get_json(force=True)
        title = data.get("title", "Your Poem")
        poem_text = data.get("poem", "")

        pdf_io = io.BytesIO()
        pdf = canvas.Canvas(pdf_io, pagesize=letter)

        pdf.setFont("Helvetica-Bold", 18)
        pdf.drawString(50, 760, title)

        y = 730
        pdf.setFont("Helvetica", 12)

        for line in poem_text.split("\n"):
            if y < 60:           # new page if page ends
                pdf.showPage()
                y = 760
                pdf.setFont("Helvetica", 12)

            pdf.drawString(50, y, line)
            y -= 18

        pdf.save()
        pdf_io.seek(0)

        filename = title.replace(" ", "_") + ".pdf"

        return send_file(pdf_io,
                         as_attachment=True,
                         download_name=filename,
                         mimetype="application/pdf")

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- RUN APP ---------------- #
if __name__ == "__main__":
    app.run(debug=True)
