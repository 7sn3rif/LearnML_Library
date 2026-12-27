import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.patheffects as pe
from matplotlib.path import Path



class KMeans:
    def __init__(self, n_clusters=3, max_iters=100, plot_steps=False):
        self.n_clusters = n_clusters
        self.max_iters = max_iters
        self.plot_steps = plot_steps

        #list of samples indices for each cluster
        self.clusters = [[]for _ in range(self.n_clusters)]

        #the centroids (mean feature vector) for each cluster
        self.centroids = []

        self.history = []


    def predict(self, X , algorithm_plot=True):
        self.X = np.asarray(X, dtype=float)
        self.n_samples, self.n_features = X.shape

        if self.n_clusters > self.n_samples:
            raise ValueError("n_clusters cannot exceed the number of samples")

        if self.n_features != 2 and algorithm_plot:
            print("Algorithm visualization requires a 2D dataset.")

        self.history = []

        #1. Initialize centroids, randomly select n_clusters samples from the dataset as initial centroids
        random_sample_indicies= np.random.choice(self.n_samples, self.n_clusters, replace=False)
        self.centroids = self.X[random_sample_indicies].copy()

        # Optimize Clusters
        for iteration in range(self.max_iters):
            #Assign smaples to closest centroids (create clusters)
            self.clusters=self._create_clusters(self.centroids)

            self.history.append({
                "iteration": iteration + 1,
                "clusters": [cluster.copy() for cluster in self.clusters],
                "centroids": self.centroids.copy()
            })

            if self.plot_steps:
                self.plot()

        #2. Calculate new centroids from the clusters
            centroids_old=self.centroids.copy()
            self.centroids=self._get_centroids(self.clusters)

        #3.Check if the centroids converged (if the centroids don't change meaningfully)
            if self._is_converged(centroids_old, self.centroids):
                break

            if self.plot_steps:
                self.plot()

        self.clusters = self._create_clusters(self.centroids)

        self.history.append({
            "iteration": iteration + 1,
            "clusters": [cluster.copy() for cluster in self.clusters],
            "centroids": self.centroids.copy()
        })

        if algorithm_plot:
            self.show_algorithm_steps_plot()

        #4. Classify samples as the index of thier clusters
        return self._get_cluster_labels(self.clusters)


#helper functions



    #this helper method creates clusters by assigning samples to the closest centroids , it works by calculating the distance between each sample and the centroids and assigning each sample to the closest centroid
    def _create_clusters(self, centroids): 
       #create an empty list of clusters, where each cluster is represented as a list of sample indices
        clusters = [[] for _ in range(self.n_clusters)]

        for idx, sample in enumerate(self.X):
            centroid_idx=self._closest_centroid(sample , centroids)
            clusters[centroid_idx].append(idx)

        return clusters


    #this helper method find the closest centroid to a sample by calculating the distance between the sample and each centroid , then returing the index of the closest centroid
    def _closest_centroid(self, sample, centroids):  
        distances = [self._euclidean_distance(sample,point) for point in centroids]
        closest_index = np.argmin(distances) #retun=rn the index of the closest centroid
        return closest_index

    def _euclidean_distance(self, sample1, sample2):
        return np.sqrt(np.sum((sample1-sample2)**2))

    #this helper method calculates the new centroids by taking the mean of the samples in each cluster, it works by iterating through each cluster and calculating the mean of the samples in that cluster
    def _get_centroids(self, clusters):  
        #assign each cluster's centroid as the mean of the samples in that cluster
        centroids = np.zeros((self.n_clusters, self.n_features))

        for cluster_idx, cluster in enumerate(clusters):

            if len(cluster) == 0:
                centroids[cluster_idx] = self.centroids[cluster_idx]
            else:
                cluster_mean = np.mean(self.X[cluster], axis=0)
                centroids[cluster_idx]=cluster_mean

        return centroids


    #this helper method checks if the centroids have converged by calculating the distance between the old and new centroids, if the distance is less than a small threshold (1e-6), we consider the algorithm to have converged
    def _is_converged(self, centroid_old, centroids):
        #check if the centroids have changed significantly, if the distance between the old and new centroids is less than a small threshold (1e-6), we consider the algorithm to have converged
        distances = [self._euclidean_distance(centroid_old[i], centroids[i]) for i in range(self.n_clusters)]
        return sum(distances) < 1e-6


    #this helper method assigns a label to each sample based on the cluster it belongs to, it works by iterating through each cluster and assigning the index of the cluster to each sample in that cluster
    def _get_cluster_labels(self, clusters):    
        #each sample will get the label of the cluster it was assigned to
        labels = np.empty(self.n_samples)

        for cluster_idx , cluster in enumerate(clusters):
            for sample_idx in cluster:
                labels[sample_idx]= cluster_idx

        return labels


    def plot(self):  
         
            fig, ax = plt.subplots(figsize=(7, 5))

            for i, index in enumerate(self.clusters):
                point = self.X[index].T
                ax.scatter(*point)

            for point in self.centroids:
                ax.scatter(*point, marker="X", color="black", linewidth=2)

            plt.show()


    def show_algorithm_steps_plot(self):

        if self.n_features != 2:
            print("Algorithm visualization requires a 2D dataset.")
            return

        history = self.history

        if len(history) > 9:
            indices = np.linspace(0, len(history) - 1, 9, dtype=int)
            history = [history[i] for i in indices]

        n_plots = len(history)

        cols = 3
        rows = int(np.ceil(n_plots / cols))

        fig, axes = plt.subplots(
            rows,
            cols,
            figsize=(16, 5 * rows)
        )

        axes = np.array(axes).flatten()

        fig.patch.set_facecolor("#0F172A")

        colors = plt.cm.tab10(
            np.linspace(0, 1, self.n_clusters)
        )

        for plot_idx, state in enumerate(history):

            ax = axes[plot_idx]

            ax.set_facecolor("#0F172A")

            clusters = state["clusters"]
            centroids = state["centroids"]

            for cluster_idx, cluster in enumerate(clusters):

                if len(cluster) > 0:

                    points = self.X[cluster]

                    ax.scatter(
                        points[:, 0],
                        points[:, 1],
                        color=colors[cluster_idx],
                        s=45,
                        alpha=0.8,
                        edgecolors="none",
                        label=f"Cluster {cluster_idx + 1}"
                    )

            ax.scatter(
                centroids[:, 0],
                centroids[:, 1],
                marker="X",
                color="white",
                edgecolors="#10B981",
                linewidths=2,
                s=200,
                label="Centroids",
                zorder=5
            )

            if plot_idx > 0:

                previous_centroids = history[plot_idx - 1]["centroids"]

                for cluster_idx in range(self.n_clusters):

                    ax.annotate(
                        "",
                        xy=centroids[cluster_idx],
                        xytext=previous_centroids[cluster_idx],
                        arrowprops=dict(
                            arrowstyle="-|>",
                            color=colors[cluster_idx],
                            lw=2,
                            mutation_scale=15
                        )
                    )

            ax.set_title(
                f"Iteration {state['iteration']}",
                fontsize=13,
                fontweight="bold",
                color="#F8FAFC"
            )

            ax.set_xlabel(
                "Feature 1",
                color="#94A3B8"
            )

            ax.set_ylabel(
                "Feature 2",
                color="#94A3B8"
            )

            ax.tick_params(colors="#94A3B8")

            ax.grid(
                color="#334155",
                alpha=0.5,
                linestyle="--"
            )

            for spine in ax.spines.values():
                spine.set_color("#475569")

            ax.legend(
                facecolor="#1E293B",
                edgecolor="#475569",
                labelcolor="#F8FAFC",
                fontsize=8
            )

        for i in range(n_plots, len(axes)):
            fig.delaxes(axes[i])

        fig.suptitle(
            "LEARNML | K-Means Clustering Training Process",
            fontsize=19,
            fontweight="bold",
            color="#F8FAFC",
            y=1.01
        )

        plt.tight_layout()

        plt.show()