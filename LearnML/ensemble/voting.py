import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.patheffects as pe
from matplotlib.path import Path
from matplotlib.patches import Arc
from collections import Counter
import textwrap

#this classifier only uses hard voting , i will add soft voting later
class VotingClassifier:
    def __init__(self, classifiers , weights=None):
        self.classifiers = classifiers
        self.weights = weights

        self.classes_ = None

    def fit(self, X, y, plot= True):
        self.classes_= np.unique(y) #extract unique labels from y
        for classifier in self.classifiers:
            classifier.fit(X,y,plot=False)

        if plot:
            self.show_training_plot()    

    def predict(self, X):
        predictions = [np.asarray(clf.predict(X)) for clf in self.classifiers]
        weights = self.weights if self.weights is not None else [1] * len(self.classifiers)

        if len(weights) != len(self.classifiers):
            raise ValueError("weights must have the same length as classifiers")

        final_predictions = []
        for sample_preds in zip(*predictions):
            votes = Counter()
            for clf_idx, pred in enumerate(sample_preds):
                votes[pred] += weights[clf_idx]
            final_predictions.append(votes.most_common(1)[0][0])

        return np.array(final_predictions)

    def show_training_plot(self):
       
    

        estimator_names = [
            classifier.__class__.__name__
            for classifier in self.classifiers
        ]
    
        estimator_text = ", ".join(estimator_names)
        estimator_text = textwrap.fill(estimator_text, width=65)
    
        fig, ax = plt.subplots(figsize=(9, 12))
    
        fig.patch.set_facecolor("#0F172A")
        ax.set_facecolor("#0F172A")
    
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
    
        # Header
        header = mpatches.FancyBboxPatch(
            (0.12, 0.918), 0.76, 0.062,
            boxstyle="round,pad=0.012",
            facecolor="#1E293B",
            edgecolor="#10B981",
            linewidth=1.8,
            zorder=2
        )
    
        ax.add_patch(header)
    
        ax.text(
            0.5, 0.949,
            "LEARNML  |  Voting Classifier Pipeline",
            ha="center",
            va="center",
            fontsize=13,
            fontweight="bold",
            color="#F8FAFC",
            fontfamily="monospace",
            zorder=3
        )
    
        # Training pipeline steps
        steps = [
    
            {
                "y": 0.830,
                "title": "1. Initialize Voting Classifier",
                "sub": f"Number of estimators = {len(self.classifiers)}",
                "color": "#38BDF8",
                "edge": "#0284C7"
            },
    
            {
                "y": 0.660,
                "title": "2. Select Estimators",
                "sub": estimator_text,
                "color": "#A855F7",
                "edge": "#7E22CE"
            },
    
            {
                "y": 0.490,
                "title": "3. Train All Classifiers",
                "sub": "classifier.fit(X, y)  |  each estimator learns independently",
                "color": "#EC4899",
                "edge": "#BE185D"
            },
    
            {
                "y": 0.320,
                "title": "4. Collect Predictions",
                "sub": "predictions = [classifier.predict(X) for classifier in estimators]",
                "color": "#F59E0B",
                "edge": "#B45309"
            },
    
            {
                "y": 0.150,
                "title": "5. Hard Voting",
                "sub": "Count votes → Select class with highest weighted votes",
                "color": "#10B981",
                "edge": "#059669"
            }
    
        ]
    
        card_w = 0.68
        card_h = 0.105
        gap = 0.012
    
        # Draw pipeline cards
        for step in steps:
    
            cy = step["y"]
    
            x0 = 0.5 - card_w / 2
            y0 = cy - card_h / 2
    
            # Shadow
            shadow = mpatches.FancyBboxPatch(
                (x0 + 0.006, y0 - 0.006),
                card_w,
                card_h,
                boxstyle="round,pad=0.012",
                facecolor="#000000",
                edgecolor="none",
                alpha=0.35,
                zorder=2
            )
    
            ax.add_patch(shadow)
    
            # Main card
            card = mpatches.FancyBboxPatch(
                (x0, y0),
                card_w,
                card_h,
                boxstyle="round,pad=0.012",
                facecolor="#1E293B",
                edgecolor=step["edge"],
                linewidth=2,
                zorder=3
            )
    
            ax.add_patch(card)
    
            # Accent bar
            accent = mpatches.FancyBboxPatch(
                (x0, y0),
                0.013,
                card_h,
                boxstyle="round,pad=0.0",
                facecolor=step["color"],
                edgecolor="none",
                zorder=4
            )
    
            ax.add_patch(accent)
    
            # Title
            ax.text(
                0.5,
                cy + 0.025,
                step["title"],
                ha="center",
                va="center",
                fontsize=11.5,
                fontweight="bold",
                color=step["color"],
                fontfamily="sans-serif",
                zorder=5
            )
    
            # Subtitle
            ax.text(
                0.5,
                cy - 0.020,
                step["sub"],
                ha="center",
                va="center",
                fontsize=8,
                color="#94A3B8",
                fontfamily="monospace",
                zorder=5
            )
    
        # Vertical arrows
        for i in range(len(steps) - 1):
    
            y_start = steps[i]["y"] - card_h / 2 - gap
            y_end = steps[i + 1]["y"] + card_h / 2 + gap
    
            ax.annotate(
                "",
                xy=(0.5, y_end),
                xytext=(0.5, y_start),
                arrowprops=dict(
                    arrowstyle="-|>",
                    color="#475569",
                    lw=1.8,
                    mutation_scale=16
                ),
                zorder=3
            )
    
        # Estimator annotation
        ax.text(
            0.115,
            steps[1]["y"],
            "MODELS",
            ha="center",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#A855F7",
            fontfamily="monospace",
            zorder=5
        )
    
        # Prediction annotation
        ax.text(
            0.115,
            steps[3]["y"],
            "PREDICTIONS",
            ha="center",
            va="center",
            fontsize=8,
            fontweight="bold",
            color="#F59E0B",
            fontfamily="monospace",
            zorder=5
        )
    
        # Voting annotation
        ax.text(
            0.115,
            steps[4]["y"],
            "MAJORITY",
            ha="center",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#10B981",
            fontfamily="monospace",
            zorder=5
        )
    
        # Final output arrow
        ax.annotate(
            "",
            xy=(0.5, 0.015),
            xytext=(0.5, steps[4]["y"] - card_h / 2 - 0.01),
            arrowprops=dict(
                arrowstyle="-|>",
                color="#10B981",
                lw=1.8,
                mutation_scale=15
            ),
            zorder=3
        )
    
        ax.text(
            0.5,
            -0.015,
            "FINAL CLASS PREDICTION",
            ha="center",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#10B981",
            fontfamily="monospace",
            zorder=5
        )
    
        plt.tight_layout()
    
        plt.savefig(
            "voting_classifier_pipeline.png",
            dpi=150,
            bbox_inches="tight",
            facecolor="#0F172A"
        )
    
        plt.show()
    
    
    
    
    
    
    
    
    
    
    
    
    
















       
           

       