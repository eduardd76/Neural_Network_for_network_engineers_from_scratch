"""
Visualization Generators - Create educational visualizations
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch
import seaborn as sns
import io
import base64
from typing import List, Dict, Any, Optional, Tuple


class VizGenerator:
    """Generate educational visualizations for neural network concepts"""

    def __init__(self):
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("husl")

    @staticmethod
    def _fig_to_base64(fig) -> str:
        """Convert matplotlib figure to base64 string"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        buf.close()
        plt.close(fig)
        return f"data:image/png;base64,{img_base64}"

    def activation_functions(self) -> str:
        """Visualize common activation functions"""
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        x = np.linspace(-5, 5, 200)

        # ReLU
        relu = np.maximum(0, x)
        axes[0, 0].plot(x, relu, linewidth=3, color='#e74c3c')
        axes[0, 0].set_title('ReLU: max(0, x)', fontsize=14, fontweight='bold')
        axes[0, 0].axhline(0, color='black', linewidth=0.5)
        axes[0, 0].axvline(0, color='black', linewidth=0.5)
        axes[0, 0].grid(True, alpha=0.3)
        axes[0, 0].set_ylabel('Output', fontsize=12)

        # Sigmoid
        sigmoid = 1 / (1 + np.exp(-x))
        axes[0, 1].plot(x, sigmoid, linewidth=3, color='#3498db')
        axes[0, 1].set_title('Sigmoid: 1/(1+e^-x)', fontsize=14, fontweight='bold')
        axes[0, 1].axhline(0.5, color='red', linestyle='--', alpha=0.5)
        axes[0, 1].grid(True, alpha=0.3)

        # Tanh
        tanh = np.tanh(x)
        axes[1, 0].plot(x, tanh, linewidth=3, color='#2ecc71')
        axes[1, 0].set_title('Tanh: (e^x - e^-x)/(e^x + e^-x)', fontsize=14, fontweight='bold')
        axes[1, 0].axhline(0, color='black', linewidth=0.5)
        axes[1, 0].axvline(0, color='black', linewidth=0.5)
        axes[1, 0].grid(True, alpha=0.3)
        axes[1, 0].set_xlabel('Input', fontsize=12)
        axes[1, 0].set_ylabel('Output', fontsize=12)

        # Leaky ReLU
        leaky_relu = np.where(x > 0, x, 0.01 * x)
        axes[1, 1].plot(x, leaky_relu, linewidth=3, color='#9b59b6')
        axes[1, 1].set_title('Leaky ReLU: max(0.01x, x)', fontsize=14, fontweight='bold')
        axes[1, 1].axhline(0, color='black', linewidth=0.5)
        axes[1, 1].axvline(0, color='black', linewidth=0.5)
        axes[1, 1].grid(True, alpha=0.3)
        axes[1, 1].set_xlabel('Input', fontsize=12)

        plt.tight_layout()
        return self._fig_to_base64(fig)

    def network_architecture(
        self,
        layer_sizes: List[int],
        layer_names: Optional[List[str]] = None
    ) -> str:
        """Visualize neural network architecture"""
        fig, ax = plt.subplots(figsize=(14, 8))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis('off')

        n_layers = len(layer_sizes)
        layer_x = np.linspace(1, 9, n_layers)

        if layer_names is None:
            layer_names = [f'Layer {i+1}' for i in range(n_layers)]

        colors = ['#3498db', '#e74c3c', '#e74c3c', '#2ecc71']
        max_neurons_display = 8

        for i, (x, size, name) in enumerate(zip(layer_x, layer_sizes, layer_names)):
            neurons_to_draw = min(size, max_neurons_display)
            spacing = 6 / (neurons_to_draw + 1)

            for j in range(neurons_to_draw):
                y = 2 + (j + 1) * spacing
                color = colors[min(i, len(colors) - 1)]
                circle = plt.Circle((x, y), 0.2, color=color, ec='black',
                                   linewidth=2, zorder=3, alpha=0.8)
                ax.add_patch(circle)

                # Draw connections
                if i < n_layers - 1:
                    next_neurons = min(layer_sizes[i + 1], max_neurons_display)
                    next_spacing = 6 / (next_neurons + 1)
                    for k in range(next_neurons):
                        next_y = 2 + (k + 1) * next_spacing
                        ax.plot([x + 0.2, layer_x[i + 1] - 0.2], [y, next_y],
                               'gray', alpha=0.2, linewidth=0.5, zorder=1)

            if size > max_neurons_display:
                ax.text(x, 1.5, '...', fontsize=24, ha='center')

            # Label
            ax.text(x, 0.5, f'{name}\n({size})', fontsize=11, ha='center',
                   fontweight='bold', bbox=dict(boxstyle='round,pad=0.5',
                   facecolor='white', alpha=0.8, edgecolor='black'))

        ax.text(5, 9.5, 'Neural Network Architecture', fontsize=16,
               ha='center', fontweight='bold')

        return self._fig_to_base64(fig)

    def loss_curve(
        self,
        train_losses: List[float],
        val_losses: Optional[List[float]] = None,
        title: str = "Training Progress"
    ) -> str:
        """Visualize training and validation loss"""
        fig, ax = plt.subplots(figsize=(10, 6))

        epochs = list(range(1, len(train_losses) + 1))

        ax.plot(epochs, train_losses, linewidth=3, marker='o',
               markersize=6, label='Training Loss', color='#e74c3c')

        if val_losses:
            ax.plot(epochs, val_losses, linewidth=3, marker='s',
                   markersize=6, label='Validation Loss', color='#3498db')

        ax.set_xlabel('Epoch', fontsize=14, fontweight='bold')
        ax.set_ylabel('Loss', fontsize=14, fontweight='bold')
        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.legend(fontsize=12, loc='best')
        ax.grid(True, alpha=0.3)

        return self._fig_to_base64(fig)

    def decision_boundary(
        self,
        X: np.ndarray,
        y: np.ndarray,
        model_predict_fn: callable,
        feature_names: Tuple[str, str] = ("Feature 1", "Feature 2")
    ) -> str:
        """Visualize decision boundary for 2D classification"""
        fig, ax = plt.subplots(figsize=(10, 8))

        # Create mesh
        x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
        y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
        xx, yy = np.meshgrid(np.linspace(x_min, x_max, 200),
                            np.linspace(y_min, y_max, 200))

        # Predict on mesh
        Z = model_predict_fn(np.c_[xx.ravel(), yy.ravel()])
        Z = Z.reshape(xx.shape)

        # Plot decision boundary
        ax.contourf(xx, yy, Z, alpha=0.3, levels=20, cmap='RdYlBu')
        ax.contour(xx, yy, Z, levels=[0.5], linewidths=3, colors='black')

        # Plot data points
        scatter = ax.scatter(X[:, 0], X[:, 1], c=y, cmap='RdYlBu',
                            s=100, edgecolors='black', linewidth=1.5,
                            alpha=0.8)

        ax.set_xlabel(feature_names[0], fontsize=14, fontweight='bold')
        ax.set_ylabel(feature_names[1], fontsize=14, fontweight='bold')
        ax.set_title('Decision Boundary', fontsize=16, fontweight='bold')

        plt.colorbar(scatter, ax=ax, label='Class')

        return self._fig_to_base64(fig)

    def weight_heatmap(
        self,
        weights: np.ndarray,
        title: str = "Weight Matrix"
    ) -> str:
        """Visualize weight matrix as heatmap"""
        fig, ax = plt.subplots(figsize=(10, 8))

        sns.heatmap(weights, annot=False, fmt='.2f', cmap='coolwarm',
                   center=0, ax=ax, cbar_kws={'label': 'Weight Value'})

        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.set_xlabel('Output Neurons', fontsize=12)
        ax.set_ylabel('Input Neurons', fontsize=12)

        return self._fig_to_base64(fig)

    def gradient_flow(
        self,
        layer_names: List[str],
        gradient_magnitudes: List[float]
    ) -> str:
        """Visualize gradient flow through network"""
        fig, ax = plt.subplots(figsize=(12, 6))

        layers = list(range(len(layer_names)))
        colors = ['#2ecc71' if g > 0.01 else '#e74c3c' if g > 0.001 else '#95a5a6'
                 for g in gradient_magnitudes]

        bars = ax.bar(layers, gradient_magnitudes, color=colors,
                     edgecolor='black', linewidth=2, alpha=0.8)

        ax.set_xlabel('Layer', fontsize=14, fontweight='bold')
        ax.set_ylabel('Gradient Magnitude', fontsize=14, fontweight='bold')
        ax.set_title('Gradient Flow Through Network', fontsize=16, fontweight='bold')
        ax.set_xticks(layers)
        ax.set_xticklabels(layer_names, rotation=45, ha='right')
        ax.grid(True, alpha=0.3, axis='y')

        # Add threshold lines
        ax.axhline(0.01, color='green', linestyle='--', alpha=0.5,
                  label='Healthy (> 0.01)')
        ax.axhline(0.001, color='orange', linestyle='--', alpha=0.5,
                  label='Vanishing (< 0.001)')

        ax.legend(fontsize=10)

        return self._fig_to_base64(fig)

    def learning_rate_comparison(
        self,
        experiments: Dict[str, List[float]]
    ) -> str:
        """Compare learning rates side by side"""
        fig, ax = plt.subplots(figsize=(12, 7))

        for lr, losses in experiments.items():
            epochs = list(range(1, len(losses) + 1))
            ax.plot(epochs, losses, linewidth=3, marker='o',
                   label=f'LR = {lr}', markersize=6)

        ax.set_xlabel('Epoch', fontsize=14, fontweight='bold')
        ax.set_ylabel('Loss', fontsize=14, fontweight='bold')
        ax.set_title('Learning Rate Comparison', fontsize=16, fontweight='bold')
        ax.legend(fontsize=12, loc='best')
        ax.grid(True, alpha=0.3)
        ax.set_yscale('log')

        return self._fig_to_base64(fig)

    def confusion_matrix(
        self,
        cm: np.ndarray,
        class_names: List[str] = None
    ) -> str:
        """Visualize confusion matrix"""
        fig, ax = plt.subplots(figsize=(8, 7))

        if class_names is None:
            class_names = ['Negative', 'Positive']

        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
                   xticklabels=class_names, yticklabels=class_names,
                   cbar_kws={'label': 'Count'})

        ax.set_xlabel('Predicted', fontsize=14, fontweight='bold')
        ax.set_ylabel('Actual', fontsize=14, fontweight='bold')
        ax.set_title('Confusion Matrix', fontsize=16, fontweight='bold')

        return self._fig_to_base64(fig)

    def forward_pass_animation_frame(
        self,
        layer_sizes: List[int],
        active_layer: int,
        values: Optional[List[float]] = None
    ) -> str:
        """Generate a single frame of forward pass animation"""
        fig, ax = plt.subplots(figsize=(14, 8))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis('off')

        n_layers = len(layer_sizes)
        layer_x = np.linspace(1, 9, n_layers)
        max_neurons_display = 6

        for i, (x, size) in enumerate(zip(layer_x, layer_sizes)):
            neurons_to_draw = min(size, max_neurons_display)
            spacing = 6 / (neurons_to_draw + 1)

            for j in range(neurons_to_draw):
                y = 2 + (j + 1) * spacing

                # Highlight active layer
                if i == active_layer:
                    color = '#2ecc71'
                    alpha = 1.0
                    linewidth = 3
                elif i < active_layer:
                    color = '#95a5a6'
                    alpha = 0.5
                    linewidth = 2
                else:
                    color = '#ecf0f1'
                    alpha = 0.3
                    linewidth = 1

                circle = plt.Circle((x, y), 0.2, color=color, ec='black',
                                   linewidth=linewidth, zorder=3, alpha=alpha)
                ax.add_patch(circle)

        ax.text(5, 9.5, f'Forward Pass - Layer {active_layer + 1}/{n_layers}',
               fontsize=16, ha='center', fontweight='bold')

        return self._fig_to_base64(fig)
