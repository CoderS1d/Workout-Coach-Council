# 💪 Workout Coach Council

AI-powered personalized workout planning using a multi-agent architecture. Get customized fitness routines, nutrition plans, and recovery strategies tailored to your goals and preferences.

## 📸 Screenshots

### Login & Welcome Screen
![Login Page](screenshots/Screenshot%202026-02-27%20184712.png)

### Main Application Interface
![Main App](screenshots/image.png)

## 🌟 Features

- **Multi-Agent Planning**: Specialized AI agents (Strength Coach, Nutritionist, Recovery Coach, Planner) coordinated by a Judge agent for comprehensive fitness planning
- **User Authentication**: Secure login system with profile persistence and guest mode
- **Personalized Macros**: Calculate daily macro targets using Mifflin-St Jeor equation based on your goals, body composition, and activity level
- **Smart Grocery Lists**: Automatically generate categorized shopping lists from your meal plans
- **Printable Routines**: Export your complete workout plans as markdown files for easy reference
- **Feedback Loop**: Rate agent recommendations and track daily workout adherence
- **Plan History**: View and reload previous workout plans (logged-in users only)
- **Modern UI**: Premium dark-themed Streamlit interface with gradient cards, animations, and two-column layout
- **Coach Notes Panel**: Real-time plan summary, macros overview, and progress tracking in sticky side panel
- **Flexible LLM Backend**: Ollama integration with configurable models and temperature

## 🏗️ Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit UI Layer                      │
│  (Login, Profile Management, Plan Generation, Feedback)     │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                   Multi-Agent Council                        │
│  ┌───────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │ Strength  │  │Nutrition │  │ Recovery │  │ Planner  │  │
│  │  Coach    │  │   Coach  │  │  Coach   │  │          │  │
│  └─────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  │
│        │             │              │             │         │
│        └──────────┬──┴──────────────┴─────────────┘         │
│                   │                                          │
│              ┌────▼─────┐                                    │
│              │  Judge   │  (Synthesizes final plan)         │
│              └────┬─────┘                                    │
└────────────────────┼────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│                  LLM Abstraction Layer                       │
│              (Ollama / DeepSeek support)                     │
└─────────────────────────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│                 Persistence Layer                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Users   │  │ Profiles │  │   Runs   │  │ Feedback │   │
│  │  Table   │  │  Table   │  │  Table   │  │  Tables  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│                   SQLite Database                            │
└─────────────────────────────────────────────────────────────┘
```

### Project Structure

### Project Structure

```
workout-coach-council/
├── app/
│   ├── ui.py                    # Main Streamlit interface
│   ├── demo_seed.py             # Demo data seeder
│   ├── council/                 # Multi-agent orchestration
│   │   ├── schema.py           # Pydantic models (Message, LLMResult, AgentConfig)
│   │   ├── prompts.py          # Agent system prompts (5 agents)
│   │   ├── llm.py              # LLM abstraction layer (Ollama client)
│   │   └── orchestrator.py     # Agent coordination logic
│   ├── fitness/                 # Fitness domain logic
│   │   ├── macros.py           # Mifflin-St Jeor TDEE, macro calculators
│   │   ├── grocery.py          # Grocery list generator with categorization
│   │   └── templates.py        # Constants (goals, activity levels, equipment)
│   ├── feedback/                # User feedback system
│   │   ├── store.py            # SQLite storage (5 tables: users, user_profiles, runs, ratings, adherence)
│   │   └── dataset.py          # Dataset builder for ML training
│   ├── training/                # ML preference model (future enhancement)
│   │   ├── train_ranker.py     # Train ranking model from feedback
│   │   └── evaluate.py         # Model evaluation
│   └── utils/                   # Utility functions
│       └── text.py             # Text processing helpers
├── tests/
│   └── test_store.py           # Unit tests for database operations
├── data/
│   └── coach.db                # SQLite database (auto-created)
├── models/                      # Trained ML models (future)
├── reports/                     # Evaluation reports
├── screenshots/                 # UI screenshots
├── .streamlit/
│   └── config.toml             # UI theme configuration (dark theme, purple accent)
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules (.env, __pycache__, data/)
├── requirements.txt             # Python dependencies
├── Makefile                     # Build automation
└── README.md                    # This file
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.9+**
- **[Ollama](https://ollama.ai/)** installed and running locally
  - Install Ollama from https://ollama.ai/
  - Pull a model: `ollama pull llama3.1:8b`
  - Verify it's running: `ollama list`

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/workout-coach-council.git
   cd workout-coach-council
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   ```

3. **Activate virtual environment**
   - **Windows (PowerShell):**
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - **Linux/Mac:**
     ```bash
     source .venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` if needed:
   ```env
   OLLAMA_BASE_URL=http://localhost:11434
   DEFAULT_MODEL_OLLAMA=llama3.1:8b
   DEFAULT_TEMPERATURE=0.3
   ```

6. **Run the application**
   ```bash
   streamlit run app/ui.py
   ```
   
   The app will open automatically at `http://localhost:8501`

### Using Make (Optional)

```bash
make install   # Install dependencies
make run       # Start Streamlit app
make test      # Run unit tests
make seed      # Seed demo data
```

```bash
make install   # Install dependencies
make run       # Start Streamlit app
make test      # Run unit tests
make seed      # Seed demo data
```

## 🎯 Usage

### First Time Setup

1. **Create an Account** (recommended) or use **Guest Mode**
   - Guest mode: Full access but data is not saved
   - Logged-in users: Profile persistence + plan history

2. **Configure Your Profile** (sidebar)
   - Basic info: Sex, Age, Weight, Height
   - Goals: Cut (lose fat), Maintain (recomp), Bulk (gain muscle)
   - Activity level: Sedentary to Very Active
   - Preferences: Workout days, session duration, dietary restrictions, equipment

3. **Save Your Profile** (logged-in users only)
   - Click "💾 Save Profile as Default" to persist settings

### Generating a Plan

1. **Describe Yourself** (optional but recommended)
   - Add context: fitness level, experience, preferences
   - Mention injuries or limitations

2. **Click "🚀 Generate Weekly Plan"**
   - AI Council will consult 4 specialist agents
   - Takes 2-3 minutes to generate comprehensive plan
   - Judge synthesizes final personalized plan

3. **Review Your Plan**
   - **Judge's Final Plan**: Complete weekly workout + nutrition guide
   - **Smart Grocery List**: Auto-categorized shopping list
   - **Agent Contributions**: See detailed recommendations from each specialist
   - **Download**: Export as markdown for offline access

4. **Provide Feedback** (logged-in users only)
   - Rate each agent (1-5 stars)
   - Track daily workout adherence
   - Click "💾 Save Feedback & Adherence"

### Viewing History

- Sidebar: "📚 Plan History" shows your recent plans
- Click any plan to reload and review
- History only available for logged-in users

## 🧪 Testing & Demo Data

### Run Unit Tests

```bash
# Activate virtual environment first
pytest tests/test_store.py -v

# Or with coverage
pytest tests/test_store.py --cov=app/feedback --cov-report=term-missing
```

### Seed Demo Data

To explore the app without generating real plans:

```bash
python app/demo_seed.py
```

This creates:
- 2 demo user accounts
- 3 sample workout plans with realistic data
- Agent ratings and adherence tracking
- Login with `demo_user` / `password123` to see sample data

## 🎓 Training from Feedback (Future Enhancement)

The system collects feedback to train a preference model for personalized recommendations.

### How It Works

1. **Data Collection**: User ratings and adherence stored in SQLite
2. **Dataset Building**: `app/feedback/dataset.py` exports training data
3. **Model Training**: `app/training/train_ranker.py` trains ranking model
4. **Evaluation**: `app/training/evaluate.py` measures model performance

### Running Training (when implemented)

```bash
# Build dataset from feedback
python app/feedback/dataset.py

# Train preference model
python app/training/train_ranker.py

# Evaluate model
python app/training/evaluate.py
```

The trained model will personalize future agent selection and recommendations based on your historical feedback.

## 🔒 Privacy & Security

### Data Storage

- **Local Only**: All data stored in local SQLite database (`data/coach.db`)
- **No Cloud Sync**: Your workout plans and profiles stay on your machine
- **User Control**: Delete `data/coach.db` to wipe all data

### Authentication

- **Password Hashing**: SHA-256 hashed passwords (never stored in plaintext)
- **Session Management**: Streamlit session state for authentication
- **Guest Mode**: Use app without any data persistence

### Environment Variables

- **`.env` NOT committed**: Contains Ollama connection settings
- **No API Keys Required**: Ollama runs locally, no external API calls
- **Template Provided**: `.env.example` for easy setup

### Best Practices

- Keep `.env` file private (already in `.gitignore`)
- Use strong passwords for your account
- Regularly backup `data/coach.db` if desired

## 🔧 Configuration

### LLM Backend

Edit `.env` to configure your LLM backend:

```env
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL_OLLAMA=llama3.1:8b
DEFAULT_TEMPERATURE=0.3
```

### UI Theme

Customize the Streamlit theme in `.streamlit/config.toml`:

```toml
[theme]
base = "dark"
primaryColor = "#7C3AED"
backgroundColor = "#0B1220"
secondaryBackgroundColor = "#111A2E"
textColor = "#E5E7EB"
font = "sans serif"
```

## 🛣️ Roadmap

### ✅ Completed (v1.0)
- [x] Project structure and configuration
- [x] Multi-agent council architecture (4 specialists + Judge)
- [x] Ollama LLM integration with self-test
- [x] Mifflin-St Jeor TDEE and macro calculator
- [x] Smart grocery list generator with categorization
- [x] User authentication (login, signup, guest mode)
- [x] Profile persistence and auto-load
- [x] SQLite feedback storage (ratings + adherence)
- [x] Plan history for logged-in users
- [x] Markdown export functionality
- [x] Premium dark-themed UI with animations
- [x] Two-column layout with Coach Notes panel
- [x] Unit tests for database operations
- [x] Demo data seeder

### 🚧 In Progress (v1.1)
- [ ] Preference model training from feedback
- [ ] Advanced analytics dashboard
- [ ] Weekly progress charts

### 📅 Planned (v2.0)
- [ ] DeepSeek API integration (alternative to Ollama)
- [ ] Exercise database with video demonstrations
- [ ] Progressive overload tracking
- [ ] Rest timer and workout logger
- [ ] Meal prep calendar
- [ ] Body measurement tracking
- [ ] Photo progress gallery
- [ ] Export to PDF with charts

### 🔮 Future Enhancements (v3.0+)
- [ ] Mobile-responsive PWA
- [ ] Docker deployment
- [ ] Multi-user support with admin panel
- [ ] Integration with fitness trackers (Fitbit, Apple Health)
- [ ] Social features (share plans, follow coaches)
- [ ] Marketplace for custom workout templates
- [ ] Video form check with computer vision
- [ ] Voice-guided workouts

## 🔧 Configuration

### LLM Backend

Edit `.env` to configure your LLM settings:

```env
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL_OLLAMA=llama3.1:8b
DEFAULT_TEMPERATURE=0.3
```

**Supported Models:**
- `llama3.1:8b` (recommended - fast and accurate)
- `llama3.1:70b` (higher quality, slower)
- `mistral` (alternative model)
- `mixtral` (mixture of experts)

### UI Theme

Customize colors in `.streamlit/config.toml`:

```toml
[theme]
base = "dark"
primaryColor = "#7C3AED"           # Purple accent
backgroundColor = "#0B1220"        # Dark blue background
secondaryBackgroundColor = "#111A2E"  # Card background
textColor = "#E5E7EB"              # Light gray text
font = "sans serif"
```

## 🧪 Development

### Running Tests

```bash
# All tests
pytest -v

# Specific test file
pytest tests/test_store.py -v

# With coverage report
pytest --cov=app --cov-report=html
```

### Code Quality

```bash
# Format code
black app/ tests/

# Lint
flake8 app/ tests/

# Type checking
mypy app/
```

## 📝 License

MIT License - see LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Write unit tests for new features
- Follow PEP 8 style guide
- Update documentation for user-facing changes
- Use type hints for function signatures

## 💬 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/workout-coach-council/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/workout-coach-council/discussions)
- **Email**: your.email@example.com

## 🙏 Acknowledgments

- **Ollama** for local LLM inference
- **Streamlit** for rapid UI development
- **Pydantic** for data validation
- **SQLite** for lightweight persistence

---

Built with 💜 by fitness enthusiasts, for fitness enthusiasts

**Powered by Multi-Agent AI | Running 100% Locally with Ollama**
