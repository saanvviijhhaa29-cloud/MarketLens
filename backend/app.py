
from flask import Flask, jsonify, send_from_directory, request
from ml.historical_predict import predict_for_historical_date

from backend.dashboard_service import (
    get_market_data,
    get_technical_data,
    get_risk_data,
    get_probability_data,
    get_performance_data,
    get_prediction_data,
    get_evaluation_data
)

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_FOLDER = PROJECT_ROOT / "frontend"


app = Flask(
    __name__,
    static_folder=str(FRONTEND_FOLDER),
    static_url_path=""
)


@app.route("/")
def home():

    return send_from_directory(
        FRONTEND_FOLDER,
        "index.html"
    )


@app.route("/api/health")
def health():

    return jsonify({
        "status": "success",
        "message": "MarketLens API is running"
    })


@app.route("/api/market")
def market():

    return jsonify(get_market_data())


@app.route("/api/technical")
def technical():

    return jsonify(get_technical_data())


@app.route("/api/risk")
def risk():

    return jsonify(get_risk_data())


@app.route("/api/probability")
def probability():

    return jsonify(get_probability_data())


@app.route("/api/performance")
def performance():

    return jsonify(get_performance_data())


@app.route("/api/prediction")
def prediction():

    return jsonify(get_prediction_data())


@app.route("/api/evaluation")
def evaluation():

    return jsonify(get_evaluation_data())


@app.route("/api/historical-prediction", methods=["GET"])
def historical_prediction():

    selected_date = request.args.get("date")

    if not selected_date:
        return jsonify({
            "error": "Please select a date."
        }), 400

    try:

        result = predict_for_historical_date(selected_date)

        return jsonify(result), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:

        print("Historical prediction error:", error)

        return jsonify({
            "error": "Unable to generate historical prediction."
        }), 500



if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
