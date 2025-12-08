import os

# Use non-GUI backend so Matplotlib works inside Flask
import matplotlib
matplotlib.use("Agg")  # IMPORTANT: must be before importing pyplot

from flask import Flask, render_template, request, url_for
import pandas as pd
import matplotlib.pyplot as plt

app = Flask(__name__)

# Folders
UPLOAD_FOLDER = "uploads"
CHART_FOLDER = os.path.join("static", "charts")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CHART_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["CHART_FOLDER"] = CHART_FOLDER


@app.route("/", methods=["GET", "POST"])
def index():
    chart_url = None

    if request.method == "POST":
        file = request.files.get("data_file")
        chart_type = request.form.get("chart_type")

        if file and file.filename != "":
            # 1) Save uploaded file
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(filepath)

            # 2) Read CSV uploaded by user
            df = pd.read_csv(filepath)

            # 3) Create chart based on selected type
            #    For most charts we use the uploaded df.
            #    For the dashboard we will additionally load other CSVs.

            # DASHBOARD uses subplots, so handle figure differently
            if chart_type == "dashboard":
                fig, axs = plt.subplots(2, 2, figsize=(8, 8))

                # Top-left: bar chart from bar_pie_hist.csv
                df_bar = pd.read_csv("bar_pie_hist.csv")
                axs[0, 0].bar(df_bar["category"], df_bar["value"])
                axs[0, 0].set_title("Bar")

                # Top-right: line chart from line_scatter.csv
                df_line = pd.read_csv("line_scatter.csv")
                axs[0, 1].plot(df_line["x"], df_line["y"])
                axs[0, 1].set_title("Line")

                # Bottom-left: scatter from line_scatter.csv
                axs[1, 0].scatter(df_line["x"], df_line["y"])
                axs[1, 0].set_title("Scatter")

                # Bottom-right: histogram from bar_pie_hist.csv
                axs[1, 1].hist(df_bar["value"], bins=5)
                axs[1, 1].set_title("Histogram")

                for ax in axs.flat:
                    ax.tick_params(axis="both", labelsize=8)

                plt.tight_layout()
                filename = "dashboard.png"

            else:
                # Single-plot charts
                plt.figure()

                # BAR / PIE / HIST: expect columns -> category, value
                # LINE / SCATTER / AREA: expect columns -> x, y
                # BOX: expect column -> value
                # HEATMAP: expect columns -> x, y, value
                # BUBBLE: expect columns -> x, y, size

                if chart_type == "bar":
                    plt.bar(df["category"], df["value"])
                    plt.xlabel("Category")
                    plt.ylabel("Value")
                    plt.title("Bar Chart")
                    filename = "bar_chart.png"

                elif chart_type == "line":
                    plt.plot(df["x"], df["y"])
                    plt.xlabel("X")
                    plt.ylabel("Y")
                    plt.title("Line Chart")
                    filename = "line_chart.png"

                elif chart_type == "pie":
                    plt.pie(df["value"], labels=df["category"], autopct="%1.1f%%")
                    plt.title("Pie Chart")
                    filename = "pie_chart.png"

                elif chart_type == "hist":
                    plt.hist(df["value"], bins=5)
                    plt.xlabel("Value")
                    plt.ylabel("Frequency")
                    plt.title("Histogram")
                    filename = "histogram.png"

                elif chart_type == "scatter":
                    plt.scatter(df["x"], df["y"])
                    plt.xlabel("X")
                    plt.ylabel("Y")
                    plt.title("Scatter Plot")
                    filename = "scatter.png"

                elif chart_type == "box":
                    plt.boxplot(df["value"])
                    plt.ylabel("Value")
                    plt.title("Box Plot")
                    filename = "box_plot.png"

                elif chart_type == "area":
                    plt.fill_between(df["x"], df["y"])
                    plt.xlabel("X")
                    plt.ylabel("Y")
                    plt.title("Area Chart")
                    filename = "area_chart.png"

                elif chart_type == "heatmap":
                    # pivot x,y,value into matrix
                    pivot = df.pivot(index="y", columns="x", values="value")
                    plt.imshow(pivot.values, aspect="auto")
                    plt.colorbar(label="Value")
                    plt.xticks(
                        range(len(pivot.columns)),
                        pivot.columns,
                    )
                    plt.yticks(
                        range(len(pivot.index)),
                        pivot.index,
                    )
                    plt.title("Heatmap")
                    filename = "heatmap.png"

                elif chart_type == "bubble":
                    plt.scatter(df["x"], df["y"], s=df["size"] * 20, alpha=0.7)
                    plt.xlabel("X")
                    plt.ylabel("Y")
                    plt.title("Bubble Chart")
                    filename = "bubble_chart.png"

                else:
                    # fallback
                    plt.bar(df["category"], df["value"])
                    plt.xlabel("Category")
                    plt.ylabel("Value")
                    plt.title("Bar Chart (default)")
                    filename = "bar_chart_default.png"

            # 4) Save chart image
            chart_path = os.path.join(app.config["CHART_FOLDER"], filename)
            plt.savefig(chart_path, bbox_inches="tight")
            plt.close("all")

            # 5) URL for template
            chart_url = url_for("static", filename=f"charts/{filename}")

    return render_template("index.html", chart_url=chart_url)


if __name__ == "__main__":
    app.run(debug=False)
