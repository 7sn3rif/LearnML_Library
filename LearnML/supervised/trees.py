import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.patheffects as pe
from matplotlib.path import Path
from matplotlib.patches import Arc

#methods to calculate the impurity of a node in adecision trees
def entropy(y):
    if len(y) == 0:
        return 0.0
    # Get class proportions (p_1, p_2, ..., p_k)
    _, counts = np.unique(y, return_counts=True)
    probabilities = counts / len(y)
    # Adding 1e-9 (epsilon) prevents log2(0) without affecting precision
    return -np.sum(probabilities * np.log2(probabilities + 1e-9))


def gini(y):
    if len(y) == 0:
        return 0.0
    
    # Get class proportions (p_1, p_2, ..., p_k)
    _, counts = np.unique(y, return_counts=True)
    probabilities = counts / len(y)
    
    # Formula: 1 - sum(p_i^2)
    return 1.0 - np.sum(probabilities ** 2)



#helper class to represent a node in a decision tree
class Node:
  def __init__(self , feature=None , threshold=None, left=None, right=None,*, value=None):
    self.feature=feature
    self.threshold=threshold
    self.left=left
    self.right=right
    self.value=value
  def is_leaf_node(self):
    return self.value is not None
  



class DecisionTree:
  def __init__(self, min_samples_split=2, max_depth=100, n_features=None,criterion='gini'):
    self.min_samples_split=min_samples_split
    self.max_depth=max_depth
    self.n_features=n_features
    self.root=None
    self.criterion=criterion

  def _compute_impurity(self,y):
    #to choose which method to claculate the info gain
    if self.criterion=='gini':
      return gini(y)
    elif self.criterion=='entropy':
      return entropy(y)

#helper method to split the dataset based on a feature and a threshold, returning the indices of the left and right child nodes.
  def _split(self, X_column , split_threshold):
    left_idxs=np.argwhere(X_column<=split_threshold).flatten()
    right_idxs=np.argwhere(X_column>split_threshold).flatten()
    return left_idxs,right_idxs
  


  def _compute_gain(self,y,X_column,threshold):
    #parent impurity
    parent_impurity=self._compute_impurity(y)
    #create childrens
    left_idxs,right_idxs=self._split(X_column,threshold)
    #check if list are empty
    if len(left_idxs)==0 or len(right_idxs)==0:
      return 0
    #calculate wieghted average impurity of childern
    n_samp=len(y)
    n_left,n_right=len(left_idxs),len(right_idxs)
    impurity_l , impurity_r = self._compute_impurity(y[left_idxs]),self._compute_impurity(y[right_idxs])
    child_impurity=(n_left/n_samp)*impurity_l+(n_right/n_samp)*impurity_r
    #calculate the information gain
    information_gain=parent_impurity-child_impurity
    return information_gain

#helper method to find the most common label in a node, which is used to assign a class label to leaf nodes in the decision tree.
  def _most_common_label(self,y):
    labels, counts = np.unique(y, return_counts=True)
    return labels[np.argmax(counts)]

#helper method to find the best feature and threshold to split the data at a given node, based on maximizing information gain.
  def _best_split(self,X ,y,feature_idxs):
    best_gain=-1
    split_threshold=None
    split_feature=None
    for feat_idx in feature_idxs:
      X_column=X[:,feat_idx]#extract every feature column
      thresholds=np.unique(X_column)

      for threshold in thresholds:
        gain=self._compute_gain(y,X_column,threshold)
        if gain>best_gain:
          best_gain=gain
          split_threshold=threshold
          split_feature=feat_idx
    return split_feature,split_threshold,best_gain


#helper method to recursively grow the decision tree by splitting the data at each node based on the best feature and threshold, until stopping criteria are met (e.g., maximum depth or minimum samples per split).
  def _grow_tree(self,X,y,depth=0):
   n_labels=len(np.unique(y))
   n_samples,n_feats=X.shape
   #check stop crietira
   if (n_labels==1 or n_samples<self.min_samples_split or depth>=self.max_depth):
    #return the most common lablel on the leaf
     leaf_value=self._most_common_label(y)
     return Node(value=leaf_value)
     
   feature_idxs=np.random.choice(n_feats,self.n_features,replace=False)
   #find the best splits
   best_feature,best_threshold,best_gain=self._best_split(X,y,feature_idxs)
   
   if best_gain <= 0:
     leaf_value=self._most_common_label(y)
     return Node(value=leaf_value)
     
   #create child nodes 
   left_idxs,right_idxs=self._split(X[:,best_feature],best_threshold)
   left=self._grow_tree(X[left_idxs,:],y[left_idxs],depth+1)
   right=self._grow_tree(X[right_idxs,:],y[right_idxs],depth+1)
   return Node(best_feature,best_threshold,left,right)

  def fit(self, X, y, plot=True):
    #read the number of features
    self.n_features=X.shape[1] if not self.n_features else min(X.shape[1],self.n_features)
    self.root=self._grow_tree(X,y)
    if plot:
        self.show_training_plot()

#helper method to traverse the decision tree for a given input sample, returning the predicted value or class label based on the splits defined by the tree nodes.
  def _traverse_tree(self, x , node):
    if node.is_leaf_node():
      return node.value
    if x[node.feature]<=node.threshold:
      return self._traverse_tree(x,node.left)
    return self._traverse_tree(x,node.right)


  def predict (self , X):
    predictions = []
    for x in X:
        predictions.append(self._traverse_tree(x, self.root))
    return np.array(predictions)

  
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 

 #visulaizer of the trained decision tree model, providing a graphical representation of the tree structure, including decision nodes, leaf nodes, and the splits based on features and thresholds.
  def visualize(self, feature_names=None):

    if self.root is None:
        print("The tree has not been fitted yet.")
        return

    # ---------------------------------------------------------
    # Feature name
    # ---------------------------------------------------------
    def get_feature_name(feature_idx):
        if feature_names is not None:
            return feature_names[feature_idx]
        return f"Feature {feature_idx}"

    # ---------------------------------------------------------
    # Calculate tree depth
    # ---------------------------------------------------------
    def get_depth(node):
        if node is None:
            return 0

        if node.is_leaf_node():
            return 1

        return 1 + max(
            get_depth(node.left),
            get_depth(node.right)
        )

    # ---------------------------------------------------------
    # Count nodes
    # ---------------------------------------------------------
    def count_nodes(node):
        if node is None:
            return 0

        if node.is_leaf_node():
            return 1

        return (
            1
            + count_nodes(node.left)
            + count_nodes(node.right)
        )

    # ---------------------------------------------------------
    # Draw nodes recursively
    # ---------------------------------------------------------
    def draw_node(ax, node, x, y, dx, dy):

        # =====================================================
        # LEAF
        # =====================================================
        if node.is_leaf_node():

            box = FancyBboxPatch(
                (x - 0.055, y - 0.035),
                0.11,
                0.07,
                boxstyle="round,pad=0.01",
                facecolor="#064E3B",
                edgecolor="#10B981",
                linewidth=2
            )

            ax.add_patch(box)

            ax.text(
                x,
                y,
                f"Leaf\nClass = {node.value}",
                ha="center",
                va="center",
                fontsize=9,
                color="#F8FAFC",
                fontweight="bold",
                fontfamily="monospace"
            )

            return

        # =====================================================
        # DECISION NODE
        # =====================================================

        feature_name = get_feature_name(node.feature)

        box = FancyBboxPatch(
            (x - 0.075, y - 0.04),
            0.15,
            0.08,
            boxstyle="round,pad=0.01",
            facecolor="#1E293B",
            edgecolor="#38BDF8",
            linewidth=2
        )

        ax.add_patch(box)

        ax.text(
            x,
            y + 0.014,
            feature_name,
            ha="center",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#38BDF8"
        )

        ax.text(
            x,
            y - 0.016,
            f"≤ {node.threshold:.3f}",
            ha="center",
            va="center",
            fontsize=8.5,
            color="#CBD5E1",
            fontfamily="monospace"
        )

        # -----------------------------------------------------
        # Children
        # -----------------------------------------------------

        left_x = x - dx
        right_x = x + dx
        child_y = y - dy

        # -----------------------------------------------------
        # Arrows
        # -----------------------------------------------------

        ax.annotate(
            "",
            xy=(left_x, child_y + 0.04),
            xytext=(x - 0.035, y - 0.04),
            arrowprops=dict(
                arrowstyle="-|>",
                color="#10B981",
                lw=1.5
            )
        )

        ax.annotate(
            "",
            xy=(right_x, child_y + 0.04),
            xytext=(x + 0.035, y - 0.04),
            arrowprops=dict(
                arrowstyle="-|>",
                color="#F59E0B",
                lw=1.5
            )
        )

        # -----------------------------------------------------
        # Branch labels
        # -----------------------------------------------------

        ax.text(
            (x + left_x) / 2,
            (y + child_y) / 2 + 0.01,
            "True",
            ha="center",
            fontsize=8,
            color="#10B981",
            fontfamily="monospace"
        )

        ax.text(
            (x + right_x) / 2,
            (y + child_y) / 2 + 0.01,
            "False",
            ha="center",
            fontsize=8,
            color="#F59E0B",
            fontfamily="monospace"
        )

        # -----------------------------------------------------
        # Recursive children
        # -----------------------------------------------------

        draw_node(
            ax,
            node.left,
            left_x,
            child_y,
            dx / 2,
            dy
        )

        draw_node(
            ax,
            node.right,
            right_x,
            child_y,
            dx / 2,
            dy
        )

    # =========================================================
    # TREE INFORMATION
    # =========================================================

    tree_depth = get_depth(self.root) - 1
    total_nodes = count_nodes(self.root)

    # =========================================================
    # FIGURE
    # =========================================================

    fig_width = max(14, 2 ** min(tree_depth, 5))
    fig_height = max(9, tree_depth * 2.5)

    fig, ax = plt.subplots(
        figsize=(fig_width, fig_height)
    )

    fig.patch.set_facecolor("#0F172A")
    ax.set_facecolor("#0F172A")

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    ax.axis("off")

    # =========================================================
    # HEADER
    # =========================================================

    header = FancyBboxPatch(
        (0.20, 0.94),
        0.60,
        0.045,
        boxstyle="round,pad=0.01",
        facecolor="#1E293B",
        edgecolor="#38BDF8",
        linewidth=1.5
    )

    ax.add_patch(header)

    ax.text(
        0.5,
        0.962,
        "LEARNML  |  Trained Decision Tree",
        ha="center",
        va="center",
        fontsize=13,
        fontweight="bold",
        color="#F8FAFC",
        fontfamily="monospace"
    )

    # =========================================================
    # INFORMATION PANEL
    # =========================================================

    info = FancyBboxPatch(
        (0.18, 0.875),
        0.64,
        0.045,
        boxstyle="round,pad=0.008",
        facecolor="#1E293B",
        edgecolor="#475569",
        linewidth=1
    )

    ax.add_patch(info)

    ax.text(
        0.5,
        0.897,
        f"DEPTH  {tree_depth}     "
        f"NODES  {total_nodes}     "
        f"CRITERION  {self.criterion.upper()}     "
        f"MAX DEPTH  {self.max_depth}",
        ha="center",
        va="center",
        fontsize=8.5,
        color="#94A3B8",
        fontfamily="monospace"
    )

    # =========================================================
    # TREE
    # =========================================================

    draw_node(
        ax,
        self.root,
        x=0.5,
        y=0.80,
        dx=0.27,
        dy=0.16
    )

    # =========================================================
    # LEGEND
    # =========================================================

    ax.text(
        0.5,
        0.035,
        "True = feature ≤ threshold     |     "
        "False = feature > threshold",
        ha="center",
        va="center",
        fontsize=9,
        color="#64748B",
        fontfamily="monospace"
    )

    plt.tight_layout()

    plt.savefig(
        "decision_tree_actual.png",
        dpi=150,
        bbox_inches="tight",
        facecolor="#0F172A"
    )

    plt.show()

  def show_training_plot(self):
    # Graphical representation of the Decision Tree model training
    fig, ax = plt.subplots(figsize=(9, 11))
    fig.patch.set_facecolor("#0F172A")
    ax.set_facecolor("#0F172A")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    
    # ── Header ──────────────────────────────────────────────────────────
    header = FancyBboxPatch((0.12, 0.905), 0.76, 0.065,
        boxstyle="round,pad=0.01", facecolor="#1E293B",
        edgecolor="#38BDF8", linewidth=1.5, zorder=2)
    ax.add_patch(header)
    ax.text(0.5, 0.938, "LEARNML  |  CART Decision Tree Pipeline",
        ha="center", va="center", fontsize=13, fontweight="bold",
        color="#F8FAFC", fontfamily="monospace", zorder=3)
    
    # ── Step definitions ─────────────────────────────────────────────────
    steps = [
        {"y": 0.775, "title": "1. Check Stopping Criteria",
         "sub": "depth >= max_depth  |  n_samples < min_split",
         "color": "#38BDF8", "edge": "#0284C7"},
        {"y": 0.615, "title": "2. Evaluate Split Candidates",
         "sub": "Iterate feature columns & unique thresholds",
         "color": "#A855F7", "edge": "#7E22CE"},
        {"y": 0.455, "title": "3. Compute Impurity & Gain",
         "sub": "Gain = Impurity(y) − Σ (n_i/N) · Impurity(y_i)",
         "color": "#EC4899", "edge": "#BE185D"},
        {"y": 0.295, "title": "4. Split Data & Recurse",
         "sub": "left_child = _grow_tree(X_left, y_left)",
         "color": "#F59E0B", "edge": "#B45309"},
        {"y": 0.115, "title": "5. Return Leaf Node",
         "sub": "Predict majority class: _most_common_label(y)",
         "color": "#10B981", "edge": "#059669"},
    ]
    
    card_w, card_h = 0.60, 0.095
    
    for step in steps:
        cy = step["y"]
        x0 = 0.5 - card_w / 2
        y0 = cy - card_h / 2
    
        # Card shadow
        shadow = FancyBboxPatch((x0 + 0.006, y0 - 0.006), card_w, card_h,
            boxstyle="round,pad=0.012", facecolor="#000000",
            edgecolor="none", alpha=0.4, zorder=2)
        ax.add_patch(shadow)
    
        # Card body
        card = FancyBboxPatch((x0, y0), card_w, card_h,
            boxstyle="round,pad=0.012", facecolor="#1E293B",
            edgecolor=step["edge"], linewidth=2, zorder=3)
        ax.add_patch(card)
    
        # Colored left accent bar
        accent = FancyBboxPatch((x0, y0), 0.012, card_h,
            boxstyle="round,pad=0.0", facecolor=step["color"],
            edgecolor="none", zorder=4)
        ax.add_patch(accent)
    
        # Title
        ax.text(0.5, cy + 0.018, step["title"],
            ha="center", va="center", fontsize=11.5, fontweight="bold",
            color=step["color"], fontfamily="sans-serif", zorder=5)
    
        # Formula / subtitle
        ax.text(0.5, cy - 0.022, step["sub"],
            ha="center", va="center", fontsize=10,
            color="#94A3B8", fontfamily="monospace", zorder=5)
    
    # ── Vertical arrows ──────────────────────────────────────────────────
    gap = 0.012
    arrow_pairs = [
        (steps[i]["y"] - card_h / 2 - gap, steps[i+1]["y"] + card_h / 2 + gap)
        for i in range(len(steps) - 1)
    ]
    
    for y_start, y_end in arrow_pairs:
        ax.annotate("", xy=(0.5, y_end), xytext=(0.5, y_start),
            arrowprops=dict(arrowstyle="-|>", color="#64748B",
                            lw=1.8, mutation_scale=16),
            zorder=3)
    
    # ── Recursive loop arc (Step 4 → Step 1) ────────────────────────────
    
    # Dashed curved path via bezier control points
    loop_x = [0.81, 0.96, 0.81]
    loop_y = [steps[3]["y"], 0.535, steps[0]["y"]]
    
    verts = [
        (loop_x[0], loop_y[0]),
        (loop_x[1], loop_y[1]),
        (loop_x[2], loop_y[2]),
    ]
    codes = [Path.MOVETO, Path.CURVE3, Path.CURVE3]
    path = Path(verts, codes)
    patch = mpatches.PathPatch(path, facecolor="none",
        edgecolor="#F59E0B", linewidth=2,
        linestyle=(0, (5, 4)), zorder=3)
    ax.add_patch(patch)
    
    # Arrowhead at end of arc
    ax.annotate("", xy=(0.812, steps[0]["y"]), xytext=(0.83, steps[0]["y"] + 0.03),
        arrowprops=dict(arrowstyle="-|>", color="#F59E0B",
                        lw=1.5, mutation_scale=14), zorder=4)
    
    # Loop label
    ax.text(0.965, 0.535, "Recursive\nLoop",
        ha="left", va="center", fontsize=9.5, fontweight="bold",
        color="#F59E0B", fontfamily="monospace", zorder=5)
    ax.text(0.965, 0.495, "until leaf\nnode hit",
        ha="left", va="center", fontsize=8.5,
        color="#64748B", fontfamily="monospace", zorder=5)
    
    plt.tight_layout()
    plt.savefig("decision_tree_pipeline.png", dpi=150, bbox_inches="tight",
                facecolor="#0F172A")
    plt.show()























    #Regression Tree

class RegressionTree:

    def __init__(self, max_depth=10, min_samples_split=2, min_samples_leaf=1):

        # Maximum depth allowed for the tree
        self.max_depth = max_depth

        # Minimum number of samples required to split a node
        self.min_samples_split = min_samples_split

        # Minimum number of samples required in each child node
        self.min_samples_leaf = min_samples_leaf

        # Root node of the regression tree
        self.root = None

        # Number of input features
        self.n_features = None

        # Importance score assigned to each feature
        self.feature_importances_ = None

        # Store information about every accepted split
        self.training_history = []


    def fit(self, X, y, plot=True):

        # Convert the input data into NumPy arrays
        self.X = np.asarray(X, dtype=float)
        self.y = np.asarray(y, dtype=float)

        # Make sure X is a 2D array
        if self.X.ndim != 2:
            raise ValueError("X must be a 2D array")

        # Make sure y is a 1D array
        if self.y.ndim != 1:
            raise ValueError("y must be a 1D array")

        # Make sure each input sample has a corresponding target value
        if len(self.X) != len(self.y):
            raise ValueError("X and y must contain the same number of samples")

        # Get the number of samples and features
        self.n_samples, self.n_features = self.X.shape

        # Prevent training with an empty dataset
        if self.n_samples == 0:
            raise ValueError("Training data cannot be empty")

        # Initialize feature importance scores with zeros
        self.feature_importances_ = np.zeros(self.n_features)

        # Reset training history
        self.training_history = []

        # Build the regression tree starting from the root at depth 0
        self.root = self._build_tree(self.X, self.y, 0)

        # Normalize feature importance scores so they sum to 1
        if np.sum(self.feature_importances_) > 0:
            self.feature_importances_ /= np.sum(self.feature_importances_)

        # Display the training process
        if plot:
            self.show_training_plot()

        return self


    def predict(self, X):

        # Convert input data into a NumPy array
        X = np.asarray(X, dtype=float)

        # Check that prediction data has the same number of features as training data
        if X.ndim != 2 or X.shape[1] != self.n_features:
            raise ValueError("X must have the same number of features used during training")

        # Make sure the tree has been trained
        if self.root is None:
            raise ValueError("The tree must be fitted before making predictions")

        # Traverse the tree for each sample to obtain its predicted value
        predictions = [self._traverse_tree(sample, self.root) for sample in X]

        return np.array(predictions)


#helper functions


    def _build_tree(self, X, y, depth):

        # Get the number of samples in the current node
        n_samples = len(y)

        # Stop splitting when any stopping condition is reached
        if (
            depth >= self.max_depth
            or n_samples < self.min_samples_split
            or len(np.unique(y)) == 1
        ):

            # Create a leaf node that predicts the mean target value
            return self._create_leaf(y)

        # Find the feature and threshold that produce the best split
        best_split = self._best_split(X, y)

        # Stop if no split can reduce the prediction error
        if best_split["gain"] <= 0:
            return self._create_leaf(y)

        # Divide samples according to the selected feature and threshold
        left_indices = X[:, best_split["feature_idx"]] <= best_split["threshold"]
        right_indices = ~left_indices

        # Calculate the MSE after splitting the current node
        child_mse = (
            (np.sum(left_indices) / n_samples) *
            self._mean_squared_error(y[left_indices])
            +
            (np.sum(right_indices) / n_samples) *
            self._mean_squared_error(y[right_indices])
        )

        # Store information about the current split
        self.training_history.append({
            "depth": depth,
            "samples": n_samples,
            "feature": best_split["feature_idx"],
            "threshold": best_split["threshold"],
            "mse_before": self._mean_squared_error(y),
            "mse_after": child_mse,
            "gain": best_split["gain"]
        })

        # Recursively build the left subtree
        left_child = self._build_tree(
            X[left_indices],
            y[left_indices],
            depth + 1
        )

        # Recursively build the right subtree
        right_child = self._build_tree(
            X[right_indices],
            y[right_indices],
            depth + 1
        )

        # Add the weighted information gain to the selected feature's importance
        self.feature_importances_[best_split["feature_idx"]] += (
            best_split["gain"] * n_samples
        )

        # Return the current decision node and its two child nodes
        return {
            "feature_idx": best_split["feature_idx"],
            "threshold": best_split["threshold"],
            "left": left_child,
            "right": right_child,
            "value": None
        }


    def _best_split(self, X, y):

        # Store the best split found so far
        best_split = {
            "feature_idx": None,
            "threshold": None,
            "gain": -1
        }

        # Calculate the prediction error before splitting the current node
        parent_mse = self._mean_squared_error(y)

        # Get the number of samples in the current node
        n_samples = len(y)

        # Test every feature to find the best splitting feature
        for feature_idx in range(self.n_features):

            # Get the unique values of the current feature
            feature_values = np.unique(X[:, feature_idx])

            # Calculate candidate thresholds between consecutive feature values
            thresholds = (
                feature_values[:-1] + feature_values[1:]
            ) / 2

            # Evaluate every possible threshold
            for threshold in thresholds:

                # Separate samples into left and right groups
                left_indices = X[:, feature_idx] <= threshold
                right_indices = ~left_indices

                # Get the target values belonging to each group
                y_left = y[left_indices]
                y_right = y[right_indices]

                # Skip splits that produce child nodes with too few samples
                if (
                    len(y_left) < self.min_samples_leaf
                    or len(y_right) < self.min_samples_leaf
                ):
                    continue

                # Calculate the weighted MSE of the two child nodes
                child_mse = (
                    (len(y_left) / n_samples) * self._mean_squared_error(y_left)
                    +
                    (len(y_right) / n_samples) * self._mean_squared_error(y_right)
                )

                # Calculate the reduction in error caused by this split
                gain = parent_mse - child_mse

                # Update the best split if this split produces a larger gain
                if gain > best_split["gain"]:

                    best_split = {
                        "feature_idx": feature_idx,
                        "threshold": threshold,
                        "gain": gain
                    }

        return best_split


    def _mean_squared_error(self, y):

        # Calculate the mean squared difference between target values and their mean
        return np.mean((y - np.mean(y)) ** 2)


    def _create_leaf(self, y):

        # Create a leaf node that predicts the average target value of its samples
        return {
            "value": np.mean(y),
            "feature_idx": None,
            "threshold": None,
            "left": None,
            "right": None
        }


    def _traverse_tree(self, sample, node):

        # If the current node is a leaf, return its predicted value
        if node["value"] is not None:
            return node["value"]

        # Move to the left child if the feature value satisfies the condition
        if sample[node["feature_idx"]] <= node["threshold"]:

            return self._traverse_tree(sample, node["left"])

        # Otherwise, move to the right child
        return self._traverse_tree(sample, node["right"])


# visualization functions

 
    def show_training_plot(self):
     # Graphical representation of the Regression Tree model training
     fig, ax = plt.subplots(figsize=(9, 11))
     fig.patch.set_facecolor("#0F172A")
     ax.set_facecolor("#0F172A")
     ax.set_xlim(0, 1)
     ax.set_ylim(0, 1)
     ax.axis("off")
 
     # ── Header ──────────────────────────────────────────────────────────
     header = FancyBboxPatch((0.12, 0.905), 0.76, 0.065,
         boxstyle="round,pad=0.01", facecolor="#1E293B",
         edgecolor="#38BDF8", linewidth=1.5, zorder=2)
     ax.add_patch(header)
     ax.text(0.5, 0.938, "LEARNML  |  Regression Tree Pipeline",
         ha="center", va="center", fontsize=13, fontweight="bold",
         color="#F8FAFC", fontfamily="monospace", zorder=3)
 
     # ── Step definitions ─────────────────────────────────────────────────
     steps = [
         {"y": 0.775, "title": "1. Check Stopping Criteria",
          "sub": "depth >= max_depth  |  n_samples < min_samples_split",
          "color": "#38BDF8", "edge": "#0284C7"},
 
         {"y": 0.615, "title": "2. Evaluate Split Candidates",
          "sub": "Iterate features & calculate candidate thresholds",
          "color": "#A855F7", "edge": "#7E22CE"},
 
         {"y": 0.455, "title": "3. Calculate MSE & Information Gain",
          "sub": "Gain = MSE(parent) − Weighted MSE(children)",
          "color": "#EC4899", "edge": "#BE185D"},
 
         {"y": 0.295, "title": "4. Split Data & Recurse",
          "sub": "left_child = _build_tree(X_left, y_left, depth + 1)",
          "color": "#F59E0B", "edge": "#B45309"},
 
         {"y": 0.115, "title": "5. Create Leaf Node",
          "sub": "Predict mean target value: value = mean(y)",
          "color": "#10B981", "edge": "#059669"},
     ]
 
     card_w, card_h = 0.60, 0.095
 
     for step in steps:
         cy = step["y"]
         x0 = 0.5 - card_w / 2
         y0 = cy - card_h / 2
 
         # Card shadow
         shadow = FancyBboxPatch((x0 + 0.006, y0 - 0.006), card_w, card_h,
             boxstyle="round,pad=0.012", facecolor="#000000",
             edgecolor="none", alpha=0.4, zorder=2)
         ax.add_patch(shadow)
 
         # Card body
         card = FancyBboxPatch((x0, y0), card_w, card_h,
             boxstyle="round,pad=0.012", facecolor="#1E293B",
             edgecolor=step["edge"], linewidth=2, zorder=3)
         ax.add_patch(card)
 
         # Colored left accent bar
         accent = FancyBboxPatch((x0, y0), 0.012, card_h,
             boxstyle="round,pad=0.0", facecolor=step["color"],
             edgecolor="none", zorder=4)
         ax.add_patch(accent)
 
         # Title
         ax.text(0.5, cy + 0.018, step["title"],
             ha="center", va="center", fontsize=11.5, fontweight="bold",
             color=step["color"], fontfamily="sans-serif", zorder=5)
 
         # Formula / subtitle
         ax.text(0.5, cy - 0.022, step["sub"],
             ha="center", va="center", fontsize=9.5,
             color="#94A3B8", fontfamily="monospace", zorder=5)
 
     # ── Vertical arrows ──────────────────────────────────────────────────
     gap = 0.012
     arrow_pairs = [
         (steps[i]["y"] - card_h / 2 - gap, steps[i+1]["y"] + card_h / 2 + gap)
         for i in range(len(steps) - 1)
     ]
 
     for y_start, y_end in arrow_pairs:
         ax.annotate("", xy=(0.5, y_end), xytext=(0.5, y_start),
             arrowprops=dict(arrowstyle="-|>", color="#64748B",
                             lw=1.8, mutation_scale=16),
             zorder=3)
 
     # ── Recursive loop arc (Step 4 → Step 1) ────────────────────────────
 
     # Dashed curved path via bezier control points
     loop_x = [0.81, 0.96, 0.81]
     loop_y = [steps[3]["y"], 0.535, steps[0]["y"]]
 
     verts = [
         (loop_x[0], loop_y[0]),
         (loop_x[1], loop_y[1]),
         (loop_x[2], loop_y[2]),
     ]
     codes = [Path.MOVETO, Path.CURVE3, Path.CURVE3]
     path = Path(verts, codes)
     patch = mpatches.PathPatch(path, facecolor="none",
         edgecolor="#F59E0B", linewidth=2,
         linestyle=(0, (5, 4)), zorder=3)
     ax.add_patch(patch)
 
     # Arrowhead at end of arc
     ax.annotate("", xy=(0.812, steps[0]["y"]), xytext=(0.83, steps[0]["y"] + 0.03),
         arrowprops=dict(arrowstyle="-|>", color="#F59E0B",
                         lw=1.5, mutation_scale=14), zorder=4)
 
     # Loop label
     ax.text(0.965, 0.535, "Recursive\nLoop",
         ha="left", va="center", fontsize=9.5, fontweight="bold",
         color="#F59E0B", fontfamily="monospace", zorder=5)
     ax.text(0.965, 0.495, "until leaf\nnode hit",
         ha="left", va="center", fontsize=8.5,
         color="#64748B", fontfamily="monospace", zorder=5)
 
     plt.tight_layout()
     plt.savefig("regression_tree_pipeline.png", dpi=150, bbox_inches="tight",
                 facecolor="#0F172A")
     plt.show()


    def visualize(self):

        if self.root is None:
            raise ValueError("The tree must be fitted before plotting")

        # Calculate the maximum depth of the tree
        def get_depth(node):

            if node["value"] is not None:
                return 0

            return 1 + max(
                get_depth(node["left"]),
                get_depth(node["right"])
            )

        tree_depth = get_depth(self.root)

        # Calculate the number of leaf nodes
        def count_leaves(node):

            if node["value"] is not None:
                return 1

            return (
                count_leaves(node["left"])
                + count_leaves(node["right"])
            )

        n_leaves = count_leaves(self.root)

        fig, ax = plt.subplots(
            figsize=(max(12, n_leaves * 1.5), 8)
        )

        fig.patch.set_facecolor("#0F172A")
        ax.set_facecolor("#0F172A")

        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

        # Calculate the vertical distance between tree levels
        vertical_gap = 0.8 / max(tree_depth, 1)

        # Assign horizontal positions to leaf nodes
        leaf_positions = np.linspace(
            0.05,
            0.95,
            n_leaves
        )

        position_index = [0]

        def draw_node(node, x_start, x_end, level):

            # Calculate the vertical position of the current node
            y = 0.92 - level * vertical_gap

            if node["value"] is not None:

                # Position the leaf node
                x = leaf_positions[position_index[0]]
                position_index[0] += 1

                text = f"Predict\n{node['value']:.3f}"

                color = "#10B981"
                edge = "#059669"

            else:

                # Position the decision node between its two subtrees
                left_x = draw_node(
                    node["left"],
                    x_start,
                    (x_start + x_end) / 2,
                    level + 1
                )

                right_x = draw_node(
                    node["right"],
                    (x_start + x_end) / 2,
                    x_end,
                    level + 1
                )

                x = (left_x + right_x) / 2

                text = (
                    f"Feature {node['feature_idx']}\n"
                    f"<= {node['threshold']:.3f}"
                )

                color = "#38BDF8"
                edge = "#0284C7"

                # Connect the decision node to its children
                child_y = y - vertical_gap

                ax.plot(
                    [x, left_x],
                    [y - 0.035, child_y + 0.035],
                    color="#64748B",
                    linewidth=1.5
                )

                ax.plot(
                    [x, right_x],
                    [y - 0.035, child_y + 0.035],
                    color="#64748B",
                    linewidth=1.5
                )

            # Create the node box
            box = mpatches.FancyBboxPatch(
                (x - 0.055, y - 0.035),
                0.11,
                0.07,
                boxstyle="round,pad=0.012",
                facecolor="#1E293B",
                edgecolor=edge,
                linewidth=1.8
            )

            ax.add_patch(box)

            # Display node information
            ax.text(
                x, y, text,
                ha="center",
                va="center",
                fontsize=9,
                color=color,
                fontweight="bold"
            )

            return x

        # Start drawing from the root node
        draw_node(self.root, 0, 1, 0)

        plt.title(
            "LEARNML | Regression Tree",
            fontsize=16,
            fontweight="bold",
            color="white",
            pad=20
        )

        plt.tight_layout()
        plt.show()