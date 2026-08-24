import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt


def numeric_columns(df: pd.DataFrame):
    return df.select_dtypes(include=["number"]).columns.tolist()


def categorical_columns(df: pd.DataFrame, max_unique=20):
    cols = []
    for c in df.columns:
        if df[c].dtype == "object" or str(df[c].dtype).startswith("category"):
            if df[c].nunique(dropna=True) <= max_unique:
                cols.append(c)
    return cols


def auto_dashboard_figure(df: pd.DataFrame, target_col=None):
    fig = plt.Figure(figsize=(12, 7), dpi=100)
    axs = fig.subplots(2, 3)

    num_cols = numeric_columns(df)
    cat_cols = categorical_columns(df)

    # Bar
    ax = axs[0, 0]
    if cat_cols:
        col = cat_cols[0]
        vc = df[col].value_counts(dropna=True).head(10)
        ax.bar(vc.index.astype(str), vc.values, color="#3a86ff")
        ax.set_title(f"Bar: {col}")
        ax.tick_params(axis='x', rotation=40)
    else:
        ax.text(0.5, 0.5, "No categorical column", ha="center", va="center")
        ax.set_axis_off()

    # Pie
    ax = axs[0, 1]
    pie_col = target_col if (target_col in df.columns) else (cat_cols[0] if cat_cols else None)
    if pie_col:
        vc = df[pie_col].value_counts(dropna=True).head(6)
        ax.pie(vc.values, labels=vc.index.astype(str), autopct="%1.1f%%", startangle=90)
        ax.set_title(f"Pie: {pie_col}")
    else:
        ax.text(0.5, 0.5, "No column for pie", ha="center", va="center")
        ax.set_axis_off()

    # Histogram
    ax = axs[0, 2]
    if num_cols:
        col = num_cols[0]
        ax.hist(df[col].dropna(), bins=18, color="#2ec4b6", edgecolor="#111")
        ax.set_title(f"Histogram: {col}")
    else:
        ax.text(0.5, 0.5, "No numeric column", ha="center", va="center")
        ax.set_axis_off()

    # Scatter
    ax = axs[1, 0]
    if len(num_cols) >= 2:
        x, y = num_cols[0], num_cols[1]
        ax.scatter(df[x], df[y], s=18, alpha=0.65, color="#ff595e")
        ax.set_title(f"Scatter: {x} vs {y}")
        ax.set_xlabel(x)
        ax.set_ylabel(y)
    else:
        ax.text(0.5, 0.5, "Need 2 numeric columns", ha="center", va="center")
        ax.set_axis_off()

    # Heatmap
    ax = axs[1, 1]
    if len(num_cols) >= 2:
        corr = df[num_cols].corr(numeric_only=True)
        sns.heatmap(corr, ax=ax, cmap="coolwarm", center=0, cbar=False)
        ax.set_title("Correlation Heatmap")
    else:
        ax.text(0.5, 0.5, "Need numeric columns", ha="center", va="center")
        ax.set_axis_off()

    # Box (bonus)
    ax = axs[1, 2]
    if num_cols:
        col = num_cols[0]
        try:
            sns.boxplot(y=df[col], ax=ax, color="#3a86ff")
            ax.set_title(f"Box: {col}")
        except Exception:
            ax.text(0.5, 0.5, "Box plot failed", ha="center", va="center")
            ax.set_axis_off()
    else:
        ax.text(0.5, 0.5, "No numeric column", ha="center", va="center")
        ax.set_axis_off()

    fig.tight_layout()
    return fig


def single_plot_figure(df: pd.DataFrame, plot_type: str, xcol=None, ycol=None, target_col=None):
    fig = plt.Figure(figsize=(7.0, 4.6), dpi=100)
    ax = fig.add_subplot(111)

    num_cols = numeric_columns(df)
    cat_cols = categorical_columns(df)

    if plot_type == "Bar":
        col = xcol or (cat_cols[0] if cat_cols else None)
        if not col:
            ax.text(0.5, 0.5, "Select a categorical column", ha="center", va="center")
        else:
            vc = df[col].value_counts(dropna=True).head(12)
            ax.bar(vc.index.astype(str), vc.values, color="#3a86ff")
            ax.set_title(f"Bar: {col}")
            ax.tick_params(axis='x', rotation=40)

    elif plot_type == "Pie":
        col = xcol or (target_col if target_col in df.columns else (cat_cols[0] if cat_cols else None))
        if not col:
            ax.text(0.5, 0.5, "Select a column", ha="center", va="center")
        else:
            vc = df[col].value_counts(dropna=True).head(6)
            ax.pie(vc.values, labels=vc.index.astype(str), autopct="%1.1f%%", startangle=90)
            ax.set_title(f"Pie: {col}")

    elif plot_type == "Histogram":
        col = xcol or (num_cols[0] if num_cols else None)
        if not col:
            ax.text(0.5, 0.5, "Select a numeric column", ha="center", va="center")
        else:
            ax.hist(df[col].dropna(), bins=18, color="#2ec4b6", edgecolor="#111")
            ax.set_title(f"Histogram: {col}")

    elif plot_type == "Scatter":
        x = xcol or (num_cols[0] if len(num_cols) >= 1 else None)
        y = ycol or (num_cols[1] if len(num_cols) >= 2 else None)
        if not x or not y:
            ax.text(0.5, 0.5, "Select X and Y numeric columns", ha="center", va="center")
        else:
            ax.scatter(df[x], df[y], s=18, alpha=0.65, color="#ff595e")
            ax.set_title(f"Scatter: {x} vs {y}")
            ax.set_xlabel(x)
            ax.set_ylabel(y)

    elif plot_type == "Heatmap":
        if len(num_cols) < 2:
            ax.text(0.5, 0.5, "Need numeric columns", ha="center", va="center")
        else:
            corr = df[num_cols].corr(numeric_only=True)
            sns.heatmap(corr, ax=ax, cmap="coolwarm", center=0)
            ax.set_title("Correlation Heatmap")

    fig.tight_layout()
    return fig
