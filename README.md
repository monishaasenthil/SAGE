# 🎓 SAGE - Adaptive GATE Preparation System

**S**mart **A**daptive **G**ATE **E**ducation System

An intelligent, multi-agent reinforcement learning system for personalized GATE (Graduate Aptitude Test in Engineering) preparation with adaptive question selection, real-time mastery tracking, and AI-powered study plan generation.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.0+-61dafb.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🌟 Features

### 🧠 **Multi-Agent Reinforcement Learning**
- **Thompson Sampling** for intelligent topic selection
- **Gap-weighted targeting** of weak areas
- **Adaptive difficulty** based on current mastery
- **Phase-based progression** (Diagnostic → Reinforcement → Readiness)

### 📊 **Advanced NMCI Tracking**
- **NMCI Formula**: `NMCI = 0.5M + 0.3R + 0.2S`
  - **M** (Mastery): Exponential moving average of performance
  - **R** (Recency): Current effective score
  - **S** (Stability): Historical variance-based consistency

### 🎯 **Intelligent Features**
- **Guessing Detection**: Multi-indicator penalty system
  - Fast response detection
  - Low confidence on correct answers
  - High confidence on wrong answers
  - Overconfidence penalties

- **Historical Stability Tracking**: Variance-based consistency measurement
- **Automatic Phase Transitions**: Based on NMCI thresholds
- **Real-time Analytics Dashboard**: Topic-wise NMCI, readiness vs gap analysis

### 🤖 **AI-Powered Study Plans**
- **RAG (Retrieval Augmented Generation)** system
- **Chroma vector database** for syllabus retrieval
- **Ollama local LLM** for personalized recommendations
- **Completely offline** AI tutor

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│         SAGE Multi-Agent System             │
├─────────────────────────────────────────────┤
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │   BoostAssistAgent                   │  │
│  │   - Initial diagnostic               │  │
│  │   - Broad topic sampling             │  │
│  └──────────────────────────────────────┘  │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │   AssistAnalysisAgent                │  │
│  │   - NMCI calculation (M+R+S)         │  │
│  │   - Guessing detection               │  │
│  │   - Stability tracking               │  │
│  └──────────────────────────────────────┘  │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │   ReinforceAdaptationAgent           │  │
│  │   - Thompson Sampling                │  │
│  │   - Gap-weighted targeting           │  │
│  │   - Difficulty adaptation            │  │
│  └──────────────────────────────────────┘  │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │   SessionController                  │  │
│  │   - Phase tracking                   │  │
│  │   - Question counting                │  │
│  │   - Transition logic                 │  │
│  └──────────────────────────────────────┘  │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 14+
- npm or yarn

### Installation

#### 1. Clone the Repository
```bash
git clone https://github.com/monishaasenthil/SAGE_.git
cd SAGE_
```

#### 2. Backend Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Create demo user
python create_demo_user.py

# Start backend server (port 8000)
python run_backend.py
```

#### 3. Frontend Setup
```bash
# Navigate to frontend directory
cd sage-frontend

# Install dependencies
npm install

# Start frontend (port 3000)
npm start
```

#### 4. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Demo Credentials
```
Email: demo@sage.com
Password: demo123
```

---

## 📁 Project Structure

```
SAGE/
├── backend/                    # FastAPI backend
│   ├── agents/                # Multi-agent system
│   │   ├── orchestrator.py   # Central coordinator
│   │   ├── assist_analysis/  # NMCI calculation agent
│   │   ├── reinforce_adaptation/  # Thompson Sampling agent
│   │   ├── boost_assist/     # Diagnostic agent
│   │   └── session_controller.py  # Phase management
│   ├── data/                 # Question bank & syllabus
│   │   ├── questions.xlsx    # GATE questions
│   │   └── syllabus.xlsx     # GATE syllabus
│   ├── rag/                  # RAG system for study plans
│   ├── main.py               # FastAPI application
│   ├── models.py             # Database models
│   └── database.py           # Database connection
│
├── sage-frontend/            # React frontend
│   ├── src/
│   │   ├── pages/           # Main pages
│   │   │   ├── Login.jsx    # Authentication
│   │   │   ├── Dashboard.jsx # Analytics
│   │   │   ├── Test.jsx     # Question interface
│   │   │   └── Improvement.jsx # Study plans
│   │   ├── components/      # Reusable components
│   │   └── api/            # Backend communication
│   └── public/             # Static assets
│
├── notebooks/               # Jupyter notebooks for analysis
├── run_backend.py          # Backend startup script
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

---

## 🎯 How It Works

### Learning Lifecycle

```
User Registration
    ↓
Diagnostic Phase (25 Questions)
    ├─ Broad topic sampling
    ├─ Baseline NMCI establishment
    └─ Initial α, β parameters for Thompson Sampling
    ↓
Reinforcement Phase (10 Questions)
    ├─ Gap-weighted Thompson Sampling activates
    ├─ Targets topics with highest gap
    ├─ Adaptive difficulty based on NMCI
    └─ Guessing detection prevents false mastery
    ↓
Readiness Phase (15 Questions)
    ├─ Mixed difficulty testing
    ├─ Stability verification
    └─ Consistency checking
    ↓
AI-Generated Study Plan
    ├─ RAG system analyzes weak areas
    ├─ Retrieves relevant syllabus content
    └─ Generates personalized recommendations
```

### NMCI Calculation

**Formula**: `NMCI = 0.5M + 0.3R + 0.2S`

**Components**:
1. **Mastery (M)**: `M_new = (1 - λ)M_old + λE`
   - λ = 0.4 (learning rate)
   - E = Effective Score

2. **Effective Score (E)**: `E = Correctness × Confidence × (1 - GuessPenalty)`

3. **Recency (R)**: Current effective score

4. **Stability (S)**: `S = 1 - normalized_variance(last_5_scores)`

### Thompson Sampling

**Algorithm**:
```python
for each topic:
    θ ~ Beta(α, β)  # Sample success probability
    gap_weight = 1 + (gap × 2)  # Amplify weak areas
    weighted_sample = θ × gap_weight
    
select topic with max(weighted_sample)
```

**Benefits**:
- Probabilistic exploration/exploitation balance
- Actively targets weak areas (high gap)
- Adapts as user improves

---

## 🔧 API Endpoints

### Authentication
- `POST /login-simple` - User login
- `POST /register-simple` - User registration

### Questions
- `GET /next-question-simple/{user_id}` - Get adaptive question
- `POST /submit-answer-simple` - Submit answer with NMCI update

### Analytics
- `GET /global-nmci/{user_id}` - Overall NMCI score
- `GET /topic-nmci/{user_id}` - Topic-wise NMCI
- `GET /readiness-gap/{user_id}` - Readiness vs Gap analysis
- `GET /nmci-history/{user_id}` - NMCI growth over sessions

### Study Plans
- `GET /improvement-plan-simple/{user_id}` - AI-generated study plan

---

## 📊 Database Schema

### Core Tables
- **`users`** - User accounts and learning phase
- **`questions`** - Question bank with topics, difficulty, solutions
- **`user_responses`** - All user answers with timestamps
- **`nmci_state`** - Topic-wise NMCI, α, β parameters
- **`nmci_history`** - Historical NMCI tracking
- **`syllabus`** - GATE syllabus structure

---

## 🧪 Testing

### Run Tests
```bash
# Test login endpoint
python test_login.py

# Test backend connection
python test_backend_connection.py

# Test answer comparison logic
python test_answer_comparison.py

# Test RAG system
python test_rag.py
```

### Create Demo User
```bash
python create_demo_user.py
```

---

## 📈 Performance Metrics

### System Capabilities
- ✅ **Adaptive Question Selection** - Thompson Sampling with gap-weighting
- ✅ **Guessing Detection** - 4 indicator penalty system
- ✅ **Stability Tracking** - Historical variance calculation
- ✅ **Phase Transitions** - Automatic progression
- ✅ **Real-time Analytics** - Live NMCI updates
- ✅ **Offline AI** - Local LLM for study plans

### Learning Phases
- **Diagnostic**: 25 questions, baseline establishment
- **Reinforcement**: 10 questions, weak area targeting
- **Readiness**: 15 questions, stability verification

---

## 🛠️ Technologies Used

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for database management
- **SQLite** - Lightweight database
- **NumPy** - Numerical computations
- **Pandas** - Data manipulation

### Frontend
- **React** - UI framework
- **Axios** - HTTP client
- **React Router** - Navigation
- **Chart.js** - Data visualization

### AI/ML
- **Thompson Sampling** - Bayesian bandit algorithm
- **Chroma** - Vector database
- **Ollama** - Local LLM
- **RAG** - Retrieval Augmented Generation

---

## 📚 Documentation

- **[START_APPLICATION.md](START_APPLICATION.md)** - Detailed startup guide
- **[REINFORCEMENT_SYSTEM_ENHANCED.md](REINFORCEMENT_SYSTEM_ENHANCED.md)** - Complete system architecture
- **[TESTING_GUIDE.md](TESTING_GUIDE.md)** - Testing procedures
- **[FIXES_APPLIED.md](FIXES_APPLIED.md)** - All fixes documentation

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Setup
1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👥 Authors

- **SAGE Development Team**

---

## 🙏 Acknowledgments

- GATE syllabus and question patterns
- Thompson Sampling research
- FastAPI and React communities
- Open-source AI/ML libraries

---

## 📞 Support

For support, email sage@example.com or open an issue on GitHub.

---

## 🔮 Future Enhancements

- [ ] Mobile application (React Native)
- [ ] Advanced analytics dashboard
- [ ] Peer comparison features
- [ ] Video explanations integration
- [ ] Mock test simulator
- [ ] Performance prediction models
- [ ] Multi-language support

---

## ⭐ Star History

If you find this project useful, please consider giving it a star on GitHub!

---

**Built with ❤️ for GATE aspirants**

🚀 **Start your adaptive learning journey today!**
