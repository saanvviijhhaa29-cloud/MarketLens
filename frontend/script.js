
const API = {
    market: "/api/market",
    technical: "/api/technical",
    risk: "/api/risk",
    probability: "/api/probability",
    performance: "/api/performance",
    prediction: "/api/prediction",
    evaluation: "/api/evaluation",
    historical: "/api/historical-prediction"
};

const charts = {};


/* FETCH API DATA */

async function fetchJSON(url) {

    const response = await fetch(url);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.error || `${url} returned HTTP ${response.status}`
        );
    }

    return data;
}


/* FORMAT NUMBERS */

function formatNumber(value, digits = 2) {

    const number = Number(value);

    return Number.isFinite(number)
        ? number.toLocaleString("en-IN", {
            maximumFractionDigits: digits,
            minimumFractionDigits: digits
        })
        : "—";
}


/* UPDATE METRIC */

function setMetric(id, value, className = "") {

    const element = document.getElementById(id);

    if (!element) return;

    element.textContent = value;

    element.classList.remove("positive", "negative");

    if (className) {
        element.classList.add(className);
    }
}


/* CREATE METRIC CARD */

function metricCard(label, value, note = "") {

    return `
        <article class="metric-card">
            <p>${label}</p>
            <strong>${value}</strong>
            <small>${note}</small>
        </article>
    `;
}


/* CREATE OR UPDATE CHART */

function createChart(id, config) {

    const canvas = document.getElementById(id);

    if (!canvas) return;

    if (charts[id]) {
        charts[id].destroy();
    }

    charts[id] = new Chart(canvas, config);
}


/* COMMON CHART OPTIONS */

function commonChartOptions(yLabel = "%") {

    return {

        responsive: true,

        maintainAspectRatio: false,

        plugins: {
            legend: {
                position: "bottom"
            }
        },

        scales: {

            x: {
                grid: {
                    display: false
                }
            },

            y: {
                ticks: {
                    callback: value => `${value}${yLabel}`
                },
                grid: {
                    color: "#edf0eb"
                }
            }

        }

    };
}


/* 1. MARKET OVERVIEW */

async function loadMarket() {

    const data = await fetchJSON(API.market);

    setMetric("market-close", formatNumber(data.close));

    setMetric(
        "daily-change",
        formatNumber(data.daily_change),
        Number(data.daily_change) >= 0 ? "positive" : "negative"
    );

    setMetric(
        "daily-change-percent",
        `${formatNumber(data.daily_change_percent)}% latest session`,
        Number(data.daily_change_percent) >= 0 ? "positive" : "negative"
    );

    setMetric(
        "total-return",
        `${formatNumber(data.total_return)}%`,
        Number(data.total_return) >= 0 ? "positive" : "negative"
    );

    setMetric(
        "market-cagr",
        `${formatNumber(data.cagr)}%`
    );

    document.getElementById("market-date").textContent =
        `Latest data: ${data.date}`;
}


/* 2. TECHNICAL ANALYSIS */

async function loadTechnical() {

    const data = await fetchJSON(API.technical);

    const preferred = [

        ["SMA_20", "SMA 20"],
        ["SMA_50", "SMA 50"],
        ["SMA_100", "SMA 100"],
        ["SMA_200", "SMA 200"],

        ["EMA_20", "EMA 20"],
        ["EMA_50", "EMA 50"],

        ["RSI", "RSI (14)"],

        ["MACD", "MACD"],
        ["MACD_Signal", "MACD Signal"],
        ["MACD_Histogram", "MACD Histogram"],

        ["Volatility_20D", "20-day volatility"],
        ["Volatility_50D", "50-day volatility"],

        ["BB_Upper", "Bollinger Upper"],
        ["BB_Middle", "Bollinger Middle"],
        ["BB_Lower", "Bollinger Lower"]

    ];

    const available = preferred.filter(([key]) =>
        data[key] !== undefined &&
        data[key] !== null &&
        Number.isFinite(Number(data[key]))
    );

    document.getElementById("technical-grid").innerHTML =

        available.length

            ? available.map(([key, label]) =>
                metricCard(
                    label,
                    formatNumber(data[key]),
                    `As of ${data.date || "latest session"}`
                )
            ).join("")

            : '<p class="loading">No technical indicators returned.</p>';
}


/* 3. RISK ANALYSIS */

async function loadRisk() {

    const data = await fetchJSON(API.risk);

    const cards = [

        ["Daily Volatility", `${formatNumber(data.daily_volatility)}%`],

        ["Annualised Volatility", `${formatNumber(data.annual_volatility)}%`],

        ["Maximum Drawdown", `${formatNumber(data.maximum_drawdown)}%`],

        ["Downside Deviation", `${formatNumber(data.downside_deviation)}%`],

        ["Sharpe Ratio", formatNumber(data.sharpe_ratio, 4)],

        ["Sortino Ratio", formatNumber(data.sortino_ratio, 4)],

        ["Best Trading Day", `${formatNumber(data.best_day)}%`],

        ["Worst Trading Day", `${formatNumber(data.worst_day)}%`]

    ];

    document.getElementById("risk-grid").innerHTML =

        cards.map(([label, value]) =>
            metricCard(label, value, "Historical dataset")
        ).join("");


    createChart("riskChart", {

        type: "bar",

        data: {

            labels: [
                "Daily Volatility",
                "Annualised Volatility",
                "Maximum Drawdown",
                "Downside Deviation"
            ],

            datasets: [{

                label: "Risk measurement",

                data: [
                    data.daily_volatility,
                    data.annualised_volatility,
                    Math.abs(data.maximum_drawdown),
                    data.downside_deviation
                ],

                backgroundColor: [
                    "#77a98a",
                    "#27835b",
                    "#b65353",
                    "#d29a58"
                ],

                borderRadius: 5

            }]

        },

        options: commonChartOptions("%")

    });

}


/* 4. HISTORICAL PROBABILITY ANALYSIS */

async function loadProbability() {

    const data = await fetchJSON(API.probability);

    const cards = [

        [
            "Positive Day Probability",
            `${formatNumber(data.positive_day_probability)}%`
        ],

        [
            "Negative Day Probability",
            `${formatNumber(data.negative_day_probability)}%`
        ],

        [
            "Positive 5-Day Probability",
            `${formatNumber(data.positive_5d_probability)}%`
        ],

        [
            "Positive 20-Day Probability",
            `${formatNumber(data.positive_20d_probability)}%`
        ],

        [
            "Return Above +1%",
            `${formatNumber(data.probability_above_one)}%`
        ],

        [
            "Return Below -1%",
            `${formatNumber(data.probability_below_minus_one)}%`
        ],

        [
            "Positive Day After Negative",
            `${formatNumber(data.positive_after_negative)}%`
        ],

        [
            "Expected Daily Return",
            `${formatNumber(data.expected_daily_return, 4)}%`
        ],

        [
            "Expected 5-Day Return",
            `${formatNumber(data.expected_5d_return, 4)}%`
        ],

        [
            "Expected 20-Day Return",
            `${formatNumber(data.expected_20d_return, 4)}%`
        ]

    ];

    document.getElementById("probability-grid").innerHTML =

        cards.map(([label, value]) =>
            metricCard(label, value, "Historical estimate")
        ).join("");


    createChart("probabilityChart", {

        type: "bar",

        data: {

            labels: [
                "Positive Day",
                "Negative Day",
                "Return > +1%",
                "Return < -1%",
                "Positive 5-Day",
                "Positive 20-Day",
                "Positive After Negative"
            ],

            datasets: [{

                label: "Historical Probability",

                data: [
                    data.positive_day_probability,
                    data.negative_day_probability,
                    data.probability_above_one,
                    data.probability_below_minus_one,
                    data.positive_5d_probability,
                    data.positive_20d_probability,
                    data.positive_after_negative
                ],

                backgroundColor: [
                    "#27835b",
                    "#b65353",
                    "#77a98a",
                    "#d47b7b",
                    "#27835b",
                    "#27835b",
                    "#d29a58"
                ],

                borderRadius: 5

            }]

        },

        options: {

            ...commonChartOptions("%"),

            indexAxis: "y",

            scales: {

                x: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: value => `${value}%`
                    },
                    grid: {
                        color: "#edf0eb"
                    }
                },

                y: {
                    grid: {
                        display: false
                    }
                }

            }

        }

    });

}


/* 5. MARKET PERFORMANCE */

async function loadPerformance() {

    const data = await fetchJSON(API.performance);

    const monthly = data.monthly_returns || [];
    const yearly = data.yearly_returns || [];


    document.getElementById("yearly-performance").innerHTML =

        yearly.length

            ? yearly.map(item => {

                const value = Number(item.return);

                const cls = value >= 0 ? "positive" : "negative";

                return `
                    <div class="year-card">
                        <span>${item.period}</span>

                        <strong class="${cls}">
                            ${value >= 0 ? "+" : ""}
                            ${formatNumber(value)}%
                        </strong>
                    </div>
                `;

            }).join("")

            : '<p class="loading">No yearly data returned.</p>';


    createChart("monthlyChart", {

        type: "bar",

        data: {

            labels: monthly.map(item => item.period),

            datasets: [{

                label: "Monthly Return",

                data: monthly.map(item => Number(item.return)),

                backgroundColor: monthly.map(item =>
                    Number(item.return) >= 0
                        ? "rgba(39,131,91,.72)"
                        : "rgba(182,83,83,.72)"
                ),

                borderRadius: 3

            }]

        },

        options: {

            ...commonChartOptions("%"),

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {

                x: {
                    ticks: {
                        maxTicksLimit: 12,
                        maxRotation: 0
                    },
                    grid: {
                        display: false
                    }
                },

                y: {
                    ticks: {
                        callback: value => `${value}%`
                    },
                    grid: {
                        color: "#edf0eb"
                    }
                }

            }

        }

    });

}


/* 6. ML PREDICTION */

async function loadPrediction() {

    const data = await fetchJSON(API.prediction);

    const positive =
        Number(data.positive_probability) * 100;

    const nonPositive =
        Number(data.non_positive_probability) * 100;

    const direction = Number(data.prediction) === 1
        ? "Positive Direction"
        : "Non-Positive Direction";


    document.getElementById("prediction-direction").textContent =
        direction;

    document.getElementById("prediction-date").textContent =
        `Latest input data: ${data.date} · Next 5 trading sessions`;


    document.getElementById("positive-probability").textContent =
        `${positive.toFixed(2)}%`;

    document.getElementById("nonpositive-probability").textContent =
        `${nonPositive.toFixed(2)}%`;


    document.getElementById("positive-bar").style.width =
        `${Math.max(0, Math.min(100, positive))}%`;

    document.getElementById("nonpositive-bar").style.width =
        `${Math.max(0, Math.min(100, nonPositive))}%`;

}


/* 7. MODEL EVALUATION */

async function loadEvaluation() {

    const data = await fetchJSON(API.evaluation);

    const model = data.logistic_regression;
    const baseline = data.majority_baseline;


    document.getElementById("evaluation-samples").textContent =
        `Test records: ${data.sample_count} · Classification threshold: ${data.threshold}`;


    const metrics = [

        ["Accuracy", model.accuracy],
        ["Precision", model.precision],
        ["Recall", model.recall],
        ["F1 Score", model.f1_score],
        ["Balanced Accuracy", model.balanced_accuracy]

    ];

    document.getElementById("evaluation-grid").innerHTML =

        metrics.map(([label, value]) =>

            metricCard(
                label,
                `${(Number(value) * 100).toFixed(2)}%`,
                "Logistic Regression"
            )

        ).join("");


    createChart("evaluationChart", {

        type: "bar",

        data: {

            labels: [
                "Accuracy",
                "Precision",
                "Recall",
                "F1 Score",
                "Balanced Accuracy"
            ],

            datasets: [

                {
                    label: "Logistic Regression",

                    data: [
                        model.accuracy * 100,
                        model.precision * 100,
                        model.recall * 100,
                        model.f1_score * 100,
                        model.balanced_accuracy * 100
                    ],

                    backgroundColor: "#27835b",
                    borderRadius: 4
                },

                {
                    label: "Majority Baseline",

                    data: [
                        baseline.accuracy * 100,
                        baseline.precision * 100,
                        baseline.recall * 100,
                        baseline.f1_score * 100,
                        baseline.balanced_accuracy * 100
                    ],

                    backgroundColor: "#aab4ac",
                    borderRadius: 4
                }

            ]

        },

        options: {

            ...commonChartOptions("%"),

            scales: {

                x: {
                    grid: {
                        display: false
                    }
                },

                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: value => `${value}%`
                    },
                    grid: {
                        color: "#edf0eb"
                    }
                }

            }

        }

    });


    const matrix = model.confusion_matrix;

    const tn = matrix[0][0];
    const fp = matrix[0][1];
    const fn = matrix[1][0];
    const tp = matrix[1][1];

    document.getElementById("confusion-matrix").innerHTML = `

        <div class="matrix-labels">
            <span></span>
            <strong>Predicted 0</strong>
            <strong>Predicted 1</strong>
        </div>

        <div class="matrix-row">
            <strong>Actual 0</strong>
            <div class="matrix-cell">${tn}</div>
            <div class="matrix-cell">${fp}</div>
        </div>

        <div class="matrix-row">
            <strong>Actual 1</strong>
            <div class="matrix-cell">${fn}</div>
            <div class="matrix-cell">${tp}</div>
        </div>

        <div class="matrix-explanation">
            <span>TN: ${tn}</span>
            <span>FP: ${fp}</span>
            <span>FN: ${fn}</span>
            <span>TP: ${tp}</span>
        </div>

    `;

}


/* 8. HISTORICAL INTELLIGENCE */

async function predictHistoricalDate() {

    const dateInput = document.getElementById("historical-date");
    const button = document.getElementById("historical-predict-btn");
    const status = document.getElementById("historical-status");
    const results = document.getElementById("historical-results");

    if (!dateInput || !button || !status || !results) {
        console.error("Historical Intelligence HTML elements are missing.");
        return;
    }

    const selectedDate = dateInput.value;

    if (!selectedDate) {
        status.textContent = "Please select a date first.";
        return;
    }

    button.disabled = true;
    status.textContent = "Analysing historical market data...";
    results.hidden = true;

    try {

        const data = await fetchJSON(
            `${API.historical}?date=${encodeURIComponent(selectedDate)}`
        );

        const positive =
            Number(data.positive_probability) * 100;

        const nonPositive =
            Number(data.non_positive_probability) * 100;


        // Overall prediction
        document.getElementById("historical-direction").textContent =
            data.direction;

        document.getElementById("historical-positive-probability").textContent =
            `${positive.toFixed(2)}%`;

        document.getElementById("historical-nonpositive-probability").textContent =
            `${nonPositive.toFixed(2)}%`;

        document.getElementById("historical-training-records").textContent =
            data.training_records;


        // Actual five-day result
        document.getElementById("historical-actual-return").textContent =
            data.actual_return_5d !== null
                ? `${formatNumber(data.actual_return_5d)}%`
                : "Not available";


        let actualDirection = "Not available";

        if (data.actual_direction !== null) {

            actualDirection =
                Number(data.actual_direction) === 1
                    ? "Positive"
                    : "Non-Positive";

        }

        document.getElementById("historical-actual-direction").textContent =
            actualDirection;


        // Individual model predictions
        const models = data.individual_models;

        const modelContainer = document.getElementById(
            "historical-model-results"
        );

        if (models && modelContainer) {

            modelContainer.innerHTML = Object.entries(models).map(
                ([name, model]) => {

                    const modelPositive =
                        Number(model.positive_probability) * 100;

                    const modelNonPositive =
                        Number(model.non_positive_probability) * 100;

                    const predictionClass =
                        Number(model.prediction) === 1
                            ? "positive"
                            : "negative";

                    return `
                        <article class="metric-card">

                            <p>${name}</p>

                            <strong class="${predictionClass}">
                                ${model.direction}
                            </strong>

                            <small>
                                Positive: ${modelPositive.toFixed(2)}%
                            </small>

                            <small>
                                Non-Positive: ${modelNonPositive.toFixed(2)}%
                            </small>

                        </article>
                    `;

                }

            ).join("");

        }


        // Model agreement
        const agreementElement = document.getElementById(
            "historical-model-agreement"
        );

        if (agreementElement) {

            agreementElement.textContent =
                `${data.positive_votes}/3 positive votes · ` +
                `${data.non_positive_votes}/3 non-positive votes · ` +
                data.agreement;

        }


        results.hidden = false;

        status.textContent =
            `Analysis completed for ${data.date}.`;

    } catch (error) {

        console.error("Historical prediction error:", error);

        status.textContent =
            error.message || "Unable to generate prediction.";

    } finally {

        button.disabled = false;

    }

}


/* INITIALIZE HISTORICAL INTELLIGENCE */

function initializeHistoricalPrediction() {

    const button = document.getElementById("historical-predict-btn");

    if (button) {
        button.addEventListener("click", predictHistoricalDate);
    }

}


/* ERROR HANDLING */

async function loadSection(name, loader, targetId) {

    try {

        await loader();

    } catch (error) {

        console.error(`Failed to load ${name}:`, error);

        const element = document.getElementById(targetId);

        if (element) {
            element.textContent =
                `Could not load ${name}. Check the Flask terminal.`;
        }

    }

}


/* LOAD DASHBOARD */

async function loadDashboard() {

    await Promise.all([

        loadSection("market", loadMarket, "market-date"),

        loadSection("technical", loadTechnical, "technical-grid"),

        loadSection("risk", loadRisk, "risk-grid"),

        loadSection("probability", loadProbability, "probability-grid"),

        loadSection("performance", loadPerformance, "yearly-performance"),

        loadSection("prediction", loadPrediction, "prediction-direction"),

        loadSection("evaluation", loadEvaluation, "evaluation-grid")

    ]);

}


/* INITIALIZE */

document.addEventListener("DOMContentLoaded", () => {

    loadDashboard();

    initializeHistoricalPrediction();

});
