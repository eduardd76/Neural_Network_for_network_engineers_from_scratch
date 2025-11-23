# 🧠 Neural Networks from Scratch - Interactive Learning Platform

Transform Jupyter notebooks into an engaging, interactive learning experience for neural networks. This platform turns 6 educational notebooks into a modern web app with live code execution, visualizations, quizzes, and hands-on experiments.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 🌟 Features

### 🎓 **Interactive Learning**
- **Live Code Execution**: Write and run Python code directly in your browser
- **Real-time Feedback**: Instant results with stdout, plots, and metrics
- **Sandboxed Environment**: Safe execution with timeouts and resource limits

### 🎮 **Hands-on Experiments**
- **Parameter Sliders**: Adjust learning rate, batch size, epochs in real-time
- **Side-by-side Comparisons**: See how different parameters affect training
- **Immediate Visualization**: Watch loss curves and decision boundaries update live

### 📊 **Beautiful Visualizations**
- Activation function comparisons
- Network architecture diagrams
- Training loss curves
- Decision boundaries
- Weight heatmaps
- Gradient flow animations

### 🎯 **Smart Quiz System**
- Multiple choice questions
- Fill in the blank
- Coding challenges with auto-grading
- Instant feedback with explanations

### 📈 **Progress Tracking**
- Visual progress indicators
- Lesson unlock system
- Achievement badges
- Time tracking
- Completion certificates

## 🏗️ Architecture

```
nn-from-scratch-app/
├── apps/
│   ├── web/                    # Next.js 14 frontend
│   │   ├── src/
│   │   │   ├── app/           # Pages and layouts
│   │   │   ├── components/    # Interactive components
│   │   │   └── lib/           # Utilities
│   │   └── package.json
│   └── api/                   # FastAPI backend
│       ├── main.py            # API endpoints
│       └── requirements.txt
├── packages/
│   ├── notebook_ingestor/     # Parse .ipynb → lesson blocks
│   ├── lesson_runtime/        # Sandboxed code execution
│   ├── viz_components/        # Visualization generators
│   ├── quiz_engine/           # Quiz grading
│   └── pedagogy/              # Learning path & progress
├── lessons/                   # Parsed lesson data
├── infra/                     # Docker & deployment
└── tests/                     # Unit tests
```

## 🚀 Quick Start

### Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.11+
- **Docker** (optional, for containerized setup)

### Option 1: Local Development

```bash
# 1. Clone and navigate to the app directory
cd nn-from-scratch-app

# 2. Install dependencies
npm run setup

# 3. Start backend (in one terminal)
cd apps/api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py

# 4. Start frontend (in another terminal)
cd apps/web
npm install
npm run dev

# 5. Open your browser
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

### Option 2: Docker Setup (Recommended)

```bash
# 1. Navigate to app directory
cd nn-from-scratch-app

# 2. Start all services
docker-compose -f infra/docker-compose.yml up

# 3. Access the app
# Frontend: http://localhost:3000
# API: http://localhost:8000
```

## 📚 Course Curriculum

The platform includes 6 progressive lessons:

### 1. 📊 Problem Exploration
- Understand the network drop prediction problem
- Explore dataset features
- Build baseline models
- **Time**: 30 minutes | **Difficulty**: Beginner

### 2. 🔧 Data Preprocessing
- Normalize and scale features
- Split data for training
- Handle missing values
- **Time**: 25 minutes | **Difficulty**: Beginner

### 3. 🧠 Neural Network Architecture
- Build multi-layer networks
- Understand activation functions
- Design network topology
- **Time**: 45 minutes | **Difficulty**: Intermediate

### 4. ⚡ Training Process
- Master backpropagation
- Implement gradient descent
- Tune hyperparameters
- **Time**: 40 minutes | **Difficulty**: Intermediate

### 5. 📈 Model Evaluation
- Calculate accuracy metrics
- Interpret confusion matrices
- Validate model performance
- **Time**: 30 minutes | **Difficulty**: Intermediate

### 6. 🚀 Deployment
- Save and load models
- Optimize for production
- Monitor performance
- **Time**: 35 minutes | **Difficulty**: Advanced

## 🎨 Key Components

### Frontend (`apps/web`)

**Technology Stack:**
- Next.js 14 with App Router
- TypeScript for type safety
- Tailwind CSS for styling
- Framer Motion for animations
- Monaco Editor for code editing

**Key Components:**
- `ConceptBlock`: Markdown-based explanations
- `CodeBlock`: Interactive code editor with execution
- `ExperimentBlock`: Parameter sliders + visualizations
- `QuizBlock`: Interactive quizzes with grading
- `VisualizationBlock`: Matplotlib/Plotly charts

### Backend (`apps/api`)

**Technology Stack:**
- FastAPI for high-performance API
- Pydantic for data validation
- Asyncio for concurrent execution
- Matplotlib/Seaborn for visualizations

**Key Endpoints:**
```
GET  /api/lessons              # List all lessons
GET  /api/lessons/{id}         # Get lesson content
POST /api/execute              # Run code sandbox
POST /api/quiz/submit          # Grade quiz
GET  /api/progress/{user_id}   # Get user progress
```

### Packages

#### `notebook_ingestor`
Parses Jupyter notebooks into structured lesson blocks:
- Concept blocks (markdown)
- Code blocks (editable Python)
- Experiment blocks (interactive parameters)
- Quiz blocks (questions + grading)

#### `lesson_runtime`
Executes Python code safely:
- Sandboxed execution with restricted builtins
- Captures stdout, stderr, and plots
- Session management for stateful learning
- Result caching for performance

#### `quiz_engine`
Manages assessments:
- Multiple choice questions
- True/false questions
- Fill in the blank
- Code completion challenges
- Auto-grading with unit tests

#### `viz_components`
Generates educational visualizations:
- Activation function plots
- Network architecture diagrams
- Training loss curves
- Decision boundaries
- Weight heatmaps

#### `pedagogy`
Tracks learning progress:
- Lesson dependency graph
- Completion tracking
- Achievement system
- Adaptive difficulty

## 🧪 Testing

```bash
# Run all tests
cd nn-from-scratch-app
pytest tests/ -v

# Run specific test file
pytest tests/test_sandbox.py -v

# Run with coverage
pytest tests/ --cov=packages --cov-report=html
```

## 🔒 Security

The platform implements multiple security layers:

1. **Sandboxed Execution**: Restricted Python environment
2. **Timeout Protection**: 30-second execution limit
3. **Resource Limits**: Memory and CPU constraints
4. **No File/Network Access**: Isolated from system
5. **Input Validation**: Pydantic models for all API inputs

## 🎯 Usage Examples

### Adding a New Lesson

1. Place your `.ipynb` file in the root directory
2. Update `lesson_mapping` in `packages/notebook_ingestor/parser.py`
3. Add quiz questions in `packages/quiz_engine/grader.py`
4. Restart the backend

### Customizing Experiments

Edit `_extract_experiments()` in `notebook_ingestor/parser.py`:

```python
experiments_map = {
    "lesson04_training": [
        {
            "id": "learning_rate_exp",
            "title": "Learning Rate Effect",
            "parameters": ["learning_rate"],
            "visualization": "loss_curve"
        }
    ]
}
```

### Creating Quiz Questions

In `quiz_engine/grader.py`:

```python
Question(
    id="q4_1",
    type=QuestionType.MULTIPLE_CHOICE,
    question="What does the learning rate control?",
    options=[
        "How fast the network predicts",
        "How big the weight update steps are",
        "The number of neurons",
        "The activation function"
    ],
    correct_answer=1,
    explanation="Learning rate controls the size of weight updates.",
    points=1.0
)
```

## 📦 Deployment

### Vercel (Frontend)

```bash
cd apps/web
vercel deploy
```

### Railway / Render (Backend)

```bash
# Dockerfile is ready at infra/Dockerfile.api
# Point to apps/api/main.py as entry
```

### Full Stack (Docker)

```bash
docker-compose -f infra/docker-compose.yml up -d
```

## 🛠️ Development

### Adding New Features

```bash
# Create feature branch
git checkout -b feature/new-viz

# Make changes, test locally
npm run dev  # frontend
python main.py  # backend

# Run tests
pytest tests/ -v

# Commit and push
git commit -m "Add new visualization"
git push origin feature/new-viz
```

### Code Style

- **Python**: Black formatter, isort for imports
- **TypeScript**: Prettier, ESLint
- **Commits**: Conventional commits format

## 📊 Performance

- **Code Execution**: < 5s for most notebooks
- **Page Load**: < 2s (Next.js optimized)
- **API Response**: < 100ms (cached)
- **Bundle Size**: 180KB (gzipped)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - feel free to use this for your own learning platform!

## 🙏 Acknowledgments

- Built with Next.js, FastAPI, and PyTorch
- Inspired by interactive learning platforms
- Notebooks originally created for network engineers

## 📞 Support

- **Issues**: Open a GitHub issue
- **Discussions**: Use GitHub Discussions
- **Email**: support@nn-learning.com

## 🎓 Educational Use

This platform is perfect for:
- University courses on machine learning
- Corporate training programs
- Self-paced online learning
- Bootcamp curricula
- Workshop materials

---

**Built with ❤️ for learners who want to truly understand neural networks**

## 🚦 Status

- ✅ MVP Complete
- ✅ Core Features Implemented
- ✅ Documentation Complete
- 🔄 Deployment Guides Available
- 📈 Ready for Production

Start your neural networks journey today! 🚀
