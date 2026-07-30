# ============================================================
#  Basic Classification Model — Iris Dataset
#  Skills: data loading, EDA, train/test split, model training,
#          evaluation, visualisation
# ============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, classification_report,
    confusion_matrix, ConfusionMatrixDisplay
)

# ── Palette & style ────────────────────────────────────────
COLORS   = ["#6C63FF", "#FF6584", "#43E97B"]
BG       = "#0F0F1A"
PANEL    = "#1A1A2E"
TEXT     = "#E0E0FF"
SUBTEXT  = "#9090BB"
ACCENT   = "#6C63FF"

plt.rcParams.update({
    "figure.facecolor":  BG,
    "axes.facecolor":    PANEL,
    "axes.edgecolor":    SUBTEXT,
    "axes.labelcolor":   TEXT,
    "xtick.color":       SUBTEXT,
    "ytick.color":       SUBTEXT,
    "text.color":        TEXT,
    "grid.color":        "#2A2A4A",
    "grid.linewidth":    0.6,
    "font.family":       "DejaVu Sans",
})

# ── 1. Load dataset ─────────────────────────────────────────
iris   = load_iris()
X      = pd.DataFrame(iris.data,   columns=iris.feature_names)
y      = pd.Series(iris.target,    name="species")
labels = iris.target_names          # ['setosa', 'versicolor', 'virginica']

print("=" * 55)
print("  IRIS DATASET — QUICK SUMMARY")
print("=" * 55)
print(f"  Samples   : {len(X)}")
print(f"  Features  : {list(X.columns)}")
print(f"  Classes   : {list(labels)}")
print(f"  Class dist: {dict(y.value_counts().sort_index())}\n")
print(X.describe().round(2))

# ── 2. Train / Test split ───────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)
print(f"\n  Train size : {len(X_train)}  |  Test size : {len(X_test)}")

# ── 3. Feature scaling ──────────────────────────────────────
scaler   = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)

# ── 4. Train three classifiers ──────────────────────────────
models = {
    "Logistic Regression": LogisticRegression(max_iter=200, random_state=42),
    "K-Nearest Neighbours": KNeighborsClassifier(n_neighbors=5),
    "Decision Tree":       DecisionTreeClassifier(max_depth=4, random_state=42),
}

results = {}
for name, clf in models.items():
    clf.fit(X_train_s, y_train)
    preds = clf.predict(X_test_s)
    acc   = accuracy_score(y_test, preds)
    results[name] = {"clf": clf, "preds": preds, "acc": acc}
    print(f"\n{'─'*55}")
    print(f"  {name}  →  Accuracy: {acc*100:.1f}%")
    print(classification_report(y_test, preds, target_names=labels))

best_name = max(results, key=lambda k: results[k]["acc"])
best      = results[best_name]

# ── 5. Build the report figure ──────────────────────────────
fig = plt.figure(figsize=(18, 13), facecolor=BG)
fig.suptitle("Classification Model Report  ·  Iris Dataset",
             fontsize=18, fontweight="bold", color=TEXT, y=0.97)

gs = gridspec.GridSpec(3, 3, figure=fig,
                       hspace=0.55, wspace=0.38,
                       left=0.06, right=0.97, top=0.91, bottom=0.06)

# ── Row 0-left : Dataset overview (pairplot-style scatter) ──
ax_pair = fig.add_subplot(gs[0, :2])
feat_x, feat_y = iris.feature_names[0], iris.feature_names[2]
for idx, sp in enumerate(labels):
    mask = y == idx
    ax_pair.scatter(X.loc[mask, feat_x], X.loc[mask, feat_y],
                    color=COLORS[idx], label=sp, alpha=0.8, s=45, edgecolors="none")
ax_pair.set_xlabel(feat_x, fontsize=10)
ax_pair.set_ylabel(feat_y, fontsize=10)
ax_pair.set_title("Feature Scatter (sepal length vs petal length)", fontsize=11, color=TEXT)
ax_pair.legend(framealpha=0.2, edgecolor=SUBTEXT, labelcolor=TEXT)
ax_pair.grid(True)

# ── Row 0-right : Accuracy bar ──────────────────────────────
ax_acc = fig.add_subplot(gs[0, 2])
names  = list(results.keys())
accs   = [results[n]["acc"] * 100 for n in names]
short  = ["LogReg", "KNN", "DTree"]
bars   = ax_acc.barh(short, accs, color=COLORS, edgecolor="none", height=0.5)
ax_acc.set_xlim(80, 102)
ax_acc.set_xlabel("Accuracy (%)", fontsize=10)
ax_acc.set_title("Model Accuracy Comparison", fontsize=11, color=TEXT)
for bar, v in zip(bars, accs):
    ax_acc.text(v + 0.2, bar.get_y() + bar.get_height()/2,
                f"{v:.1f}%", va="center", fontsize=10, color=TEXT)
ax_acc.grid(True, axis="x")

# ── Row 1 : Confusion matrices for all three models ─────────
for col, (name, res) in enumerate(results.items()):
    ax_cm = fig.add_subplot(gs[1, col])
    cm    = confusion_matrix(y_test, res["preds"])
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=labels, yticklabels=labels,
                ax=ax_cm, cbar=False,
                linewidths=0.5, linecolor="#2A2A4A",
                annot_kws={"size": 12, "color": "#0A0A1A"})
    ax_cm.set_title(f"{['LogReg','KNN','DTree'][col]}  ({res['acc']*100:.0f}%)",
                    fontsize=11, color=TEXT)
    ax_cm.set_xlabel("Predicted", fontsize=9)
    ax_cm.set_ylabel("Actual", fontsize=9)
    ax_cm.tick_params(axis="x", rotation=30, labelsize=8)
    ax_cm.tick_params(axis="y", rotation=0,  labelsize=8)

# ── Row 2-left : Per-class precision/recall for best model ──
ax_pr = fig.add_subplot(gs[2, :2])
from sklearn.metrics import precision_recall_fscore_support
p, r, f, _ = precision_recall_fscore_support(y_test, best["preds"], labels=[0,1,2])
x = np.arange(len(labels));  w = 0.25
ax_pr.bar(x - w, p, width=w, label="Precision", color=COLORS[0], edgecolor="none")
ax_pr.bar(x,     r, width=w, label="Recall",    color=COLORS[1], edgecolor="none")
ax_pr.bar(x + w, f, width=w, label="F1-Score",  color=COLORS[2], edgecolor="none")
ax_pr.set_xticks(x); ax_pr.set_xticklabels(labels, fontsize=10)
ax_pr.set_ylim(0, 1.15); ax_pr.set_ylabel("Score", fontsize=10)
ax_pr.set_title(f"Per-class Metrics — Best Model: {best_name}", fontsize=11, color=TEXT)
ax_pr.legend(framealpha=0.2, edgecolor=SUBTEXT, labelcolor=TEXT)
ax_pr.grid(True, axis="y")

# ── Row 2-right : Feature importance (Decision Tree) ────────
ax_fi = fig.add_subplot(gs[2, 2])
dt    = results["Decision Tree"]["clf"]
fi    = dt.feature_importances_
feat_short = ["SepalLen","SepalWid","PetalLen","PetalWid"]
sorted_idx = np.argsort(fi)
ax_fi.barh([feat_short[i] for i in sorted_idx],
           fi[sorted_idx], color=ACCENT, edgecolor="none", height=0.5)
ax_fi.set_title("Feature Importances\n(Decision Tree)", fontsize=11, color=TEXT)
ax_fi.set_xlabel("Importance", fontsize=10)
ax_fi.grid(True, axis="x")

# ── Save ────────────────────────────────────────────────────
out = r"C:\Users\jainm\decodelabs_internship\classification_report.png"
fig.savefig(out, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"\n  ✓  Report saved → {out}")
print(f"  ✓  Best model   : {best_name}  ({best['acc']*100:.1f}% accuracy)")