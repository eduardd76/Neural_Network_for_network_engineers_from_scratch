# 🏛️ Architecture Overview

## System Architecture

The Neural Networks Learning Platform is built as a modern full-stack application with clear separation of concerns.

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend                            │
│                  (Next.js 14 + TypeScript)                  │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Homepage   │  │ Lesson Page  │  │  Components  │     │
│  │              │  │              │  │              │     │
│  │ - Lesson     │  │ - Blocks     │  │ - CodeBlock  │     │
│  │   Cards      │  │ - Navigation │  │ - QuizBlock  │     │
│  │ - Progress   │  │ - Progress   │  │ - Experiment │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/REST API
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                         Backend                             │
│                     (FastAPI + Python)                      │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                   API Endpoints                      │  │
│  │  /api/lessons  /api/execute  /api/quiz  /api/progress │  │
│  └──────────────────────────────────────────────────────┘  │
│                              │                              │
│  ┌───────────────┬────────────┬─────────────┬───────────┐  │
│  │   Notebook    │  Lesson    │    Quiz     │ Progress  │  │
│  │   Parser      │  Runtime   │   Engine    │  Tracker  │  │
│  └───────────────┴────────────┴─────────────┴───────────┘  │
│                              │                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │               Python Sandbox                         │  │
│  │  - Restricted execution                              │  │
│  │  - Timeout protection                                │  │
│  │  - Plot capture                                      │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Frontend
- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State**: React Hooks + Zustand (for complex state)
- **Animations**: Framer Motion
- **Code Editor**: Monaco Editor (VS Code engine)
- **Markdown**: react-markdown with remark-gfm

### Backend
- **Framework**: FastAPI (async Python web framework)
- **Validation**: Pydantic
- **Execution**: Restricted Python with subprocess isolation
- **Visualization**: Matplotlib, Seaborn, Plotly
- **ML**: PyTorch, NumPy, scikit-learn

### Infrastructure
- **Containerization**: Docker + docker-compose
- **Development**: Hot reload for both frontend and backend
- **Production**: Vercel (frontend) + Railway/AWS (backend)

## Core Packages

### 1. notebook_ingestor

**Purpose**: Parse Jupyter notebooks into structured lesson blocks

**Flow**:
```python
.ipynb file
  ↓
NotebookParser.parse_lesson()
  ↓
Identify cell types (markdown, code, etc.)
  ↓
Extract metadata (title, description, difficulty)
  ↓
Detect interactive parameters
  ↓
Create LessonBlock objects
  ↓
Return Lesson object with all blocks
```

**Key Files**:
- `parser.py`: Main parsing logic
- `block_types.py`: Data models (Lesson, LessonBlock, Parameter)

### 2. lesson_runtime

**Purpose**: Execute Python code in a sandboxed environment

**Flow**:
```python
User code
  ↓
CodeExecutor.execute()
  ↓
PythonSandbox.execute()
  ↓
Prepare globals (safe builtins, numpy, torch, etc.)
  ↓
exec(code, globals)
  ↓
Capture stdout, stderr, plots
  ↓
Return ExecutionResult
  ↓
Cache result for future use
```

**Security Measures**:
- Restricted builtins (no file/network access)
- Timeout protection (30 seconds)
- Memory limits
- No access to __import__, eval, exec in user code

**Key Files**:
- `executor.py`: High-level execution interface
- `sandbox.py`: Low-level sandboxed execution

### 3. quiz_engine

**Purpose**: Create and grade quizzes

**Flow**:
```python
Quiz definition (questions + answers)
  ↓
User submits answers
  ↓
QuizGrader.grade_quiz()
  ↓
For each question:
  - Compare user answer to correct answer
  - For code: run test cases
  - Generate feedback
  ↓
Calculate score and pass/fail
  ↓
Return results with feedback
```

**Question Types**:
1. Multiple Choice
2. True/False
3. Fill in the Blank
4. Code Completion (with unit tests)

**Key Files**:
- `grader.py`: Grading logic
- `question_types.py`: Question models

### 4. viz_components

**Purpose**: Generate educational visualizations

**Capabilities**:
- Activation function plots
- Network architecture diagrams
- Loss curves (training/validation)
- Decision boundaries
- Weight heatmaps
- Gradient flow visualizations

**Output**: Base64-encoded PNG images

**Key Files**:
- `generators.py`: All visualization functions

### 5. pedagogy

**Purpose**: Manage learning path and track progress

**Features**:
- Lesson dependency graph
- Progress tracking per user
- Block completion tracking
- Quiz score recording
- Achievement system
- Time tracking

**Storage**: JSON files per user

**Key Files**:
- `progress.py`: Progress tracking
- `learning_path.py`: Lesson structure

## Data Flow

### Lesson Loading

```
User navigates to /lessons/lesson01_problem_exploration
  ↓
Frontend calls GET /api/lessons/lesson01_problem_exploration
  ↓
NotebookParser.parse_lesson("lesson01_problem_exploration")
  ↓
Read Rick_01_problem_exploration_ipynb.ipynb
  ↓
Parse cells into blocks
  ↓
Return Lesson object as JSON
  ↓
Frontend renders blocks sequentially
```

### Code Execution

```
User edits code and clicks "Run"
  ↓
Frontend calls POST /api/execute with {code, lesson_id, cell_id}
  ↓
CodeExecutor.execute()
  ↓
Check cache for previous execution
  ↓
If not cached:
  - PythonSandbox.execute(code)
  - Capture output and plots
  - Cache result
  ↓
Return {success, output, plots, metrics}
  ↓
Frontend displays output and plots
```

### Quiz Submission

```
User answers questions and clicks "Submit"
  ↓
Frontend calls POST /api/quiz/submit with {answers, lesson_id, quiz_id}
  ↓
QuizGrader.grade_quiz()
  ↓
For each question:
  - Grade answer
  - Generate feedback
  ↓
Calculate total score
  ↓
Determine pass/fail (70% threshold)
  ↓
Return {score, feedback, passed}
  ↓
Frontend shows results with feedback
```

## Component Hierarchy

### Frontend Components

```
app/
├── layout.tsx (root layout)
├── page.tsx (homepage)
└── lessons/[lessonId]/
    └── page.tsx (lesson page)
        ├── Sidebar
        │   ├── Learning Objectives
        │   └── Block Navigation
        └── Main Content
            ├── ConceptBlock
            ├── CodeBlock
            │   ├── Monaco Editor
            │   ├── Run/Reset buttons
            │   └── Output display
            ├── ExperimentBlock
            │   ├── Parameter Sliders
            │   └── CodeBlock
            ├── QuizBlock
            │   ├── Questions
            │   └── Submit button
            └── VisualizationBlock
                └── CodeBlock (with plots)
```

## API Design

### RESTful Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | /api/lessons | List all lessons |
| GET | /api/lessons/{id} | Get lesson content |
| POST | /api/execute | Execute code |
| POST | /api/quiz/submit | Grade quiz |
| POST | /api/progress/update | Update progress |
| GET | /api/progress/{user_id} | Get progress |
| GET | /api/experiments/{lesson_id} | Get experiments |
| GET | /api/health | Health check |

### Request/Response Models

All models use Pydantic for validation:

```python
# Execute Code
ExecuteCodeRequest:
  - code: str
  - lesson_id: str
  - cell_id: str
  - context: Optional[Dict]

ExecuteCodeResponse:
  - success: bool
  - output: str
  - plots: List[str]  # base64 images
  - metrics: Optional[Dict]
  - error: Optional[str]
```

## Performance Optimizations

1. **Caching**:
   - Code execution results cached
   - Lesson parsing cached
   - Plot generation cached

2. **Async Operations**:
   - FastAPI runs async by default
   - Code execution can be backgrounded

3. **Code Splitting**:
   - Next.js automatically splits code
   - Only load components when needed

4. **Image Optimization**:
   - Base64 images cached
   - DPI limited to 100 for plots

## Security Architecture

### Frontend Security
- No sensitive data stored client-side
- API keys in environment variables only
- XSS prevention via React escaping

### Backend Security
- Sandboxed code execution
- Timeout protection
- Resource limits
- Input validation (Pydantic)
- CORS configuration

### Sandbox Security
```python
Safe Builtins Only:
  ✓ print, len, range, sum, etc.
  ✗ open, eval, exec, __import__

Allowed Modules:
  ✓ numpy, pandas, matplotlib, torch
  ✗ os, sys, subprocess, socket

Protections:
  - 30 second timeout
  - No file system access
  - No network access
  - Memory limits
```

## Scalability Considerations

### Current Scale (MVP)
- Single server deployment
- In-memory caching
- File-based progress storage

### Future Scale
- Redis for distributed caching
- PostgreSQL for progress tracking
- Kubernetes for multi-region deployment
- Queue for code execution (Celery + RabbitMQ)
- CDN for static assets

## Development Workflow

```
Local Development:
  Frontend: npm run dev (port 3000)
  Backend: uvicorn main:app --reload (port 8000)

Docker Development:
  docker-compose up
  All services in containers

Testing:
  pytest tests/ -v
  npm test (if frontend tests added)

Deployment:
  Vercel: vercel deploy
  Railway: git push
  Docker: docker-compose -f docker-compose.prod.yml up
```

## Monitoring & Logging

### Current
- Console logs
- Error display to users

### Production Recommendations
- **Logging**: Structlog or Python logging
- **Monitoring**: Prometheus + Grafana
- **Error Tracking**: Sentry
- **Analytics**: PostHog or Mixpanel
- **Uptime**: Better Uptime or Pingdom

---

This architecture provides a solid foundation for an interactive learning platform that's both performant and maintainable. The modular design allows for easy extension and customization.
