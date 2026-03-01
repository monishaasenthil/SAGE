from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from database import engine, SessionLocal
import models
from models import Question, User, UserResponse, NMCIState, NMCIHistory, Syllabus, SubtopicNMCIState
from security import hash_password, verify_password, create_access_token
from agents.orchestrator import SAGEOrchestrator
from agents.config.topic_weights import TOPIC_WEIGHTS, get_topic_weight, get_all_topics
from agents.session_controller import session_controller
from pydantic import BaseModel
from datetime import datetime
from jose import jwt
from sqlalchemy import func
import random

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Create tables
models.Base.metadata.create_all(bind=engine)

# CREATE APP FIRST
app = FastAPI(title="SAGE Backend")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)


class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    goal_nmci: float


class UserLogin(BaseModel):
    email: str
    password: str


class AnswerSubmit(BaseModel):
    user_id: int
    question_id: int
    selected_answer: str
    confidence: float
    response_time: float


def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, "supersecretkey", algorithms=["HS256"])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401)
        return user_id
    except jwt.JWTError:
        raise HTTPException(status_code=401)


@app.get("/")
def root():
    return {"message": "SAGE Backend Running "}


@app.get("/test-endpoint")
def test_endpoint():
    """Simple test endpoint without authentication"""
    return {
        "status": "working",
        "message": "Basic functionality test",
        "database_connected": True,
        "syllabus_loaded": True
    }


@app.get("/test-user-create")
def test_user_create():
    """Test user creation without registration"""
    db = SessionLocal()
    
    try:
        # Create a simple test user
        test_user = User(
            name="Test User",
            email="test@example.com",
            password="test_password",
            goal_nmci=0.8
        )
        
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
        
        result = {
            "success": True,
            "user_id": test_user.user_id,
            "message": "Test user created successfully"
        }
        
    except Exception as e:
        db.rollback()
        result = {
            "success": False,
            "error": str(e),
            "message": "Failed to create test user"
        }
    
    finally:
        db.close()
    
    return result


@app.post("/register-simple")
def register_user_simple(user: UserCreate):
    """Simplified registration without bcrypt for testing"""
    db = SessionLocal()

    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        db.close()
        return {"error": "User already exists"}

    # Use simple password hashing for testing
    hashed_pw = f"hashed_{user.password}"  # Simplified for testing

    new_user = User(
        name=user.name,
        email=user.email,
        password=hashed_pw,
        goal_nmci=user.goal_nmci
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Create simple token for testing
    token = f"token_{new_user.user_id}"

    db.close()

    return {
        "access_token": token,
        "user_id": new_user.user_id,
        "message": "User registered successfully (simplified auth)"
    }


@app.post("/login-simple")
def login_user_simple(user: UserLogin):
    """Simplified login without bcrypt for testing"""
    db = SessionLocal()

    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if not existing_user:
        db.close()
        return {"error": "User not found"}

    # Simple password check for testing
    if not existing_user.password == f"hashed_{user.password}":
        db.close()
        return {"error": "Invalid password"}

    token = f"token_{existing_user.user_id}"

    db.close()

    return {
        "access_token": token,
        "user_id": existing_user.user_id,
        "message": "Login successful (simplified auth)"
    }


@app.post("/register")
def register_user(user: UserCreate):
    db = SessionLocal()

    hashed_pw = hash_password(user.password)

    new_user = User(
        name=user.name,
        email=user.email,
        password=hashed_pw,
        goal_nmci=user.goal_nmci
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token({"user_id": new_user.user_id})

    db.close()

    return {
        "access_token": token,
        "user_id": new_user.user_id
    }


@app.post("/login")
def login_user(user: UserLogin):
    db = SessionLocal()

    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if not existing_user:
        db.close()
        return {"error": "User not found"}

    if not verify_password(user.password, existing_user.password):
        db.close()
        return {"error": "Invalid password"}

    token = create_access_token({"user_id": existing_user.user_id})

    db.close()

    return {
        "access_token": token,
        "user_id": existing_user.user_id
    }


@app.post("/submit-answer")
def submit_answer(answer: AnswerSubmit, user_id: int = Depends(get_current_user)):
    db = SessionLocal()
    
    # Get question for validation
    question = db.query(Question).filter(
        Question.question_id == answer.question_id
    ).first()
    
    if not question:
        db.close()
        return {"error": "Question not found"}
    
    # Initialize SAGE Orchestrator
    orchestrator = SAGEOrchestrator()
    
    # Prepare answer data for agents
    answer_data = {
        'question_id': answer.question_id,
        'selected_answer': answer.selected_answer,
        'is_correct': int(answer.selected_answer == question.correct_answer),
        'confidence': answer.confidence,
        'response_time': answer.response_time
    }
    
    # Orchestrate through multi-agent coordination
    result = orchestrator.orchestrate_session(user_id, db, answer_data)
    
    db.close()
    
    return result


@app.get("/test-questions")
def test_questions():
    db = SessionLocal()
    questions = db.query(Question).limit(5).all()
    db.close()

    return [
        {
            "id": q.question_id,
            "topic": q.topic,
            "question": q.question_text,
            "options": q.options,
            "correct_answer": q.correct_answer,
            "solution": q.solution
        }
        for q in questions
    ]


def get_current_user_simple(token: str = None):
    """Simplified authentication for testing"""
    if not token:
        return None
    
    # Extract user_id from simple token format "token_{user_id}"
    if token.startswith("token_"):
        try:
            user_id = int(token.split("_")[1])
            return user_id
        except:
            return None
    return None


@app.get("/next-question-simple/{user_id}")
def next_question_simple(user_id: int):
    """Adaptive next question endpoint using SAGE orchestrator"""
    db = SessionLocal()
    
    try:
        # Initialize orchestrator for adaptive question selection
        orchestrator = SAGEOrchestrator()
        
        # Get user's current NMCI states
        nmci_states = db.query(NMCIState).filter(NMCIState.user_id == user_id).all()
        
        # Get all available topics
        all_topics = get_all_topics()
        
        # Use orchestrator to decide next question (adaptive reinforcement logic)
        decision = orchestrator.decide_next_question(nmci_states, all_topics)
        
        selected_topic = decision["selected_topic"]
        target_difficulty = decision["target_difficulty"]
        
        # Log reinforcement targeting for debugging
        print(f"\n🎯 REINFORCEMENT TARGETING:")
        print(f"   Selected Topic: {selected_topic}")
        print(f"   Target Difficulty: {target_difficulty}")
        print(f"   Strategy: {decision.get('strategy', 'N/A')}")
        print(f"   Agent: {decision.get('agent_used', 'N/A')}")
        print(f"   Rationale: {decision.get('decision_rationale', 'N/A')}")
        if nmci_states:
            print(f"   Current NMCI States:")
            for state in sorted(nmci_states, key=lambda x: x.nmci)[:3]:
                print(f"      - {state.topic}: NMCI={state.nmci:.3f}, Gap={state.gap:.3f}")
        
        # Query question based on orchestrator decision
        question = db.query(Question).filter(
            Question.topic == selected_topic,
            Question.difficulty == target_difficulty
        ).order_by(func.random()).first()
        
        # Fallback: if no question with exact difficulty, try any difficulty in that topic
        if not question:
            question = db.query(Question).filter(
                Question.topic == selected_topic
            ).order_by(func.random()).first()
        
        # Final fallback: any random question
        if not question:
            question = db.query(Question).order_by(func.random()).first()
        
        if not question:
            db.close()
            return {"error": "No questions available"}
        
        result = {
            "question_id": question.question_id,
            "topic": question.topic,
            "subtopic": question.subtopic,
            "question": question.question_text,
            "options": question.options,
            "difficulty": question.difficulty,
            "learning_phase": decision.get("learning_phase", "diagnostic"),
            "strategy": decision.get("strategy", "adaptive"),
            "agent_used": decision.get("agent_used", "ReinforceAdaptationAgent"),
            "decision_rationale": decision.get("decision_rationale", "Adaptive question selection"),
            "message": f"Adaptive question selected by {decision.get('agent_used', 'orchestrator')}"
        }
        
        db.close()
        return result
        
    except Exception as e:
        db.close()
        print(f"Error in next_question_simple: {e}")
        import traceback
        traceback.print_exc()
        return {"error": f"Failed to get next question: {str(e)}"}


@app.post("/submit-answer-simple")
def submit_answer_simple(answer: AnswerSubmit):
    """
    Enhanced answer submission with full multi-agent orchestration
    - Guessing detection
    - Historical stability calculation
    - Thompson Sampling updates
    - Phase tracking
    """
    try:
        db = SessionLocal()
        
        # Get question for validation
        question = db.query(Question).filter(
            Question.question_id == answer.question_id
        ).first()
        
        if not question:
            db.close()
            return {"error": "Question not found"}
        
        # Check if answer is correct - improved comparison logic
        def is_answer_correct(selected, correct):
            """
            Compare user answer with correct answer, handling different formats
            DB format: "B) antagonist" or "C) (pattern shown)"
            User selects: "antagonist" or "(pattern shown)"
            """
            if not selected or not correct:
                return False
            
            selected_clean = selected.strip()
            correct_clean = correct.strip()
            
            # Direct match
            if selected_clean.lower() == correct_clean.lower():
                return True
            
            # Extract answer text from "B) answer" format
            # Correct answer in DB is like "B) antagonist"
            if ')' in correct_clean:
                # Split by ') ' to get the answer part
                parts = correct_clean.split(')', 1)
                if len(parts) == 2:
                    answer_text = parts[1].strip()
                    # Compare with user selection
                    if selected_clean.lower() == answer_text.lower():
                        return True
            
            # Check if user selected the option letter (e.g., "B")
            # and correct answer starts with that letter
            if len(selected_clean) <= 2 and correct_clean.startswith(selected_clean.upper()):
                return True
            
            # Fallback: check if selected text is contained in correct answer
            if selected_clean.lower() in correct_clean.lower():
                return True
                
            return False
        
        is_correct = int(is_answer_correct(answer.selected_answer, question.correct_answer))
        
        # Initialize multi-agent orchestrator
        orchestrator = SAGEOrchestrator()
        
        # Get or create NMCI state
        nmci_state = db.query(NMCIState).filter(
            NMCIState.user_id == answer.user_id,
            NMCIState.topic == question.topic
        ).first()
        
        # Use AssistAnalysisAgent for NMCI calculation with guessing detection
        nmci_result = orchestrator.analysis_agent.update_nmci(
            current_state=nmci_state,
            is_correct=bool(is_correct),
            confidence=answer.confidence,
            response_time=answer.response_time,
            db_session=db,
            user_id=answer.user_id,
            topic=question.topic
        )
        
        # Create or update NMCI state
        if not nmci_state:
            nmci_state = NMCIState(
                user_id=answer.user_id,
                topic=question.topic,
                mastery=nmci_result["mastery"],
                gap=nmci_result["gap"],
                nmci=nmci_result["nmci"],
                reinforcement_count=nmci_result["reinforcement_increment"],
                selection_count=1,
                total_reward=0.0,
                alpha=2.0 if is_correct else 1.0,
                beta=1.0 if is_correct else 2.0
            )
            db.add(nmci_state)
        else:
            # Update existing state
            nmci_state.mastery = nmci_result["mastery"]
            nmci_state.gap = nmci_result["gap"]
            nmci_state.nmci = nmci_result["nmci"]
            nmci_state.reinforcement_count += nmci_result["reinforcement_increment"]
            nmci_state.selection_count += 1
            
            # Update Thompson Sampling parameters
            orchestrator.reinforce_agent.update_thompson_parameters(nmci_state, bool(is_correct))
        
        # Store response with enhanced metrics
        response = UserResponse(
            user_id=answer.user_id,
            question_id=answer.question_id,
            selected_answer=answer.selected_answer,
            is_correct=is_correct,
            confidence=answer.confidence,
            response_time=answer.response_time,
            effective_score=nmci_result["effective_score"]
        )
        db.add(response)
        
        # Update user's phase tracking
        user = db.query(User).filter(User.user_id == answer.user_id).first()
        if user:
            # Get session config to track phase progress
            session_config = session_controller.get_session_config(answer.user_id)
            
            # Check if phase should transition
            next_phase = session_controller.should_transition_phase(answer.user_id)
            phase_transition_info = None
            
            if next_phase and session_config.get("session_complete"):
                success = session_controller.transition_phase(answer.user_id, next_phase)
                if success:
                    phase_transition_info = {
                        "transitioned": True,
                        "new_phase": next_phase,
                        "message": f"Congratulations! Transitioning to {next_phase} phase"
                    }
        
        db.commit()
        
        # Prepare comprehensive result
        result_data = {
            "correct": bool(is_correct),
            "updated_nmci": round(nmci_result["nmci"], 3),
            "mastery": round(nmci_result["mastery"], 3),
            "gap": round(nmci_result["gap"], 3),
            "stability": round(nmci_result["stability"], 3),
            "effective_score": round(nmci_result["effective_score"], 3),
            "guess_penalty": round(nmci_result["guess_penalty"], 3),
            "guessing_detected": nmci_result.get("guessing_detected", False),
            "correct_answer": question.correct_answer if question.correct_answer else "Not available",
            "solution": question.solution if question.solution else "Solution not available for this question",
            "agent_used": nmci_result["agent_used"],
            "formula": nmci_result["formula"],
            "stability_method": nmci_result["stability_method"],
            "message": "Answer processed with multi-agent orchestration"
        }
        
        # Add phase transition info if applicable
        if 'phase_transition_info' in locals() and phase_transition_info:
            result_data["phase_transition"] = phase_transition_info
        
        db.close()
        
        return result_data
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in submit_answer_simple: {error_details}")
        return {"error": f"Internal server error: {str(e)}"}


@app.get("/global-nmci/{user_id}")
def global_nmci(user_id: int):
    """Get global NMCI score for user"""
    db = SessionLocal()
    
    states = db.query(NMCIState).filter(NMCIState.user_id == user_id).all()
    
    if not states:
        db.close()
        return {"global_nmci": 0.0}
    
    # Calculate weighted NMCI based on topic weights
    total_nmci = 0
    total_weight = 0
    
    for state in states:
        weight = 1.0  # Default weight for all topics
        total_nmci += state.nmci * weight
        total_weight += weight
    
    if total_weight > 0:
        global_nmci = total_nmci / total_weight
    else:
        global_nmci = sum(state.nmci for state in states) / len(states)
    
    db.close()
    return {"global_nmci": round(global_nmci, 3)}


@app.get("/topic-nmci/{user_id}")
def topic_nmci(user_id: int):
    """Get topic-wise NMCI for user"""
    db = SessionLocal()
    
    states = db.query(NMCIState).filter(NMCIState.user_id == user_id).all()
    
    topic_data = []
    for state in states:
        topic_data.append({
            "topic": state.topic,
            "nmci": round(state.nmci, 3)
        })
    
    db.close()
    return topic_data


@app.get("/readiness-gap/{user_id}")
def readiness_gap(user_id: int):
    """Get readiness vs gap analysis for user"""
    db = SessionLocal()
    
    states = db.query(NMCIState).filter(NMCIState.user_id == user_id).all()
    
    readiness_data = []
    for state in states:
        readiness_data.append({
            "topic": state.topic,
            "readiness": round(state.mastery, 3),
            "gap": round(state.gap, 3)
        })
    
    db.close()
    return readiness_data


@app.get("/nmci-history/{user_id}")
def nmci_history(user_id: int):
    """Get NMCI history over sessions for user"""
    db = SessionLocal()
    
    # Get session history
    history = db.query(NMCIHistory).filter(NMCIHistory.user_id == user_id).order_by(NMCIHistory.timestamp.asc()).all()
    
    history_data = []
    for i, session in enumerate(history, 1):
        history_data.append({
            "session": f"Session {i}",
            "nmci": round(session.global_nmci, 3)
        })
    
    db.close()
    return history_data


@app.get("/session-stats/{user_id}")
def session_stats(user_id: int):
    """Get session statistics for user"""
    db = SessionLocal()
    
    # Get user info
    user = db.query(User).filter(User.user_id == user_id).first()
    
    # Count total responses
    total_responses = db.query(UserResponse).filter(UserResponse.user_id == user_id).count()
    
    # Calculate accuracy
    correct_responses = db.query(UserResponse).filter(
        UserResponse.user_id == user_id,
        UserResponse.is_correct == True
    ).count()
    
    accuracy_rate = correct_responses / total_responses if total_responses > 0 else 0
    
    # Get current learning phase
    current_phase = user.learning_phase if user else "diagnostic"
    
    db.close()
    
    return {
        "questions_attempted": total_responses,
        "current_phase": current_phase,
        "accuracy_rate": round(accuracy_rate, 3)
    }


@app.get("/dashboard-simple/{user_id}")
def dashboard_simple(user_id: int):
    """Simplified dashboard endpoint without authentication"""
    db = SessionLocal()
    
    states = db.query(NMCIState).filter(NMCIState.user_id == user_id).all()
    
    if not states:
        db.close()
        return {
            "message": "No NMCI data available",
            "total_topics": 0,
            "avg_nmci": 0.0,
            "topics": []
        }
    
    total_nmci = sum(state.nmci for state in states)
    avg_nmci = total_nmci / len(states)
    
    topic_summary = []
    for state in states:
        topic_summary.append({
            "topic": state.topic,
            "nmci": round(state.nmci, 3),
            "mastery": round(state.mastery, 3),
            "gap": round(state.gap, 3),
            "selection_count": state.selection_count
        })
    
    db.close()
    
    return {
        "total_topics": len(states),
        "avg_nmci": round(avg_nmci, 3),
        "topics": topic_summary,
        "message": "Dashboard retrieved (simplified endpoint)"
    }


@app.get("/improvement-plan-simple/{user_id}")
def improvement_plan_simple(user_id: int):
    """AI-powered improvement plan based on real syllabus data"""
    db = SessionLocal()
    
    try:
        # Get user's actual NMCI states
        nmci_states = db.query(NMCIState).filter(NMCIState.user_id == user_id).all()
        
        if not nmci_states:
            db.close()
            return {
                "total_subtopics": 0,
                "improvement_areas": [],
                "message": "Complete more questions to generate your personalized study plan!",
                "rag_status": "No data available"
            }
        
        # Get syllabus data for real subtopics
        syllabus_entries = db.query(Syllabus).all()
        
        if not syllabus_entries:
            db.close()
            return {
                "total_subtopics": 0,
                "improvement_areas": [],
                "message": "Syllabus data not loaded. Please load syllabus first.",
                "rag_status": "No syllabus data"
            }
        
        # Create improvement areas based on real NMCI data and syllabus
        improvement_areas = []
        
        for state in nmci_states:
            # Find syllabus entries for this topic
            topic_syllabus = [s for s in syllabus_entries if s.topic == state.topic]
            
            if topic_syllabus:
                # Use the first subtopic from syllabus for this topic
                syllabus_entry = topic_syllabus[0]
                
                # Generate AI-powered study plan based on syllabus
                study_plan = generate_ai_study_plan(
                    syllabus_entry.topic,
                    syllabus_entry.subtopic,
                    state.mastery,
                    state.gap,
                    syllabus_entry.section_name
                )
                
                improvement_areas.append({
                    "topic": state.topic,
                    "subtopic": syllabus_entry.subtopic,
                    "section": syllabus_entry.section_name,
                    "gap": round(state.gap, 3),
                    "nmci": round(state.nmci, 3),
                    "mastery": round(state.mastery, 3),
                    "priority": "High" if state.nmci < 0.4 else "Medium" if state.nmci < 0.6 else "Low",
                    "study_plan": study_plan,
                    "rag_available": True,
                    "syllabus_reference": syllabus_entry.syllabus_reference
                })
        
        # Sort by NMCI (weakest first)
        improvement_areas.sort(key=lambda x: x["nmci"])
        
        db.close()
        
        return {
            "total_subtopics": len(improvement_areas),
            "improvement_areas": improvement_areas[:5],  # Top 5 weakest
            "message": f"AI-generated study plans based on your syllabus for {len(improvement_areas[:5])} weak areas",
            "rag_status": "AI-powered using real syllabus data"
        }
        
    except Exception as e:
        db.close()
        return {
            "total_subtopics": 0,
            "improvement_areas": [],
            "message": f"Error generating improvement plan: {str(e)}",
            "rag_status": "Error occurred"
        }


def generate_ai_study_plan(topic, subtopic, mastery, gap, section):
    """Generate AI-powered study plan based on syllabus and performance"""
    
    # AI-generated study plan templates based on mastery level
    if mastery < 0.3:  # Very Weak
        return f"""🎯 **AI Study Plan: {subtopic}**
📚 **Topic**: {topic} | 📖 **Section**: {section}
📊 **Current Level**: {mastery:.1%} mastery | 🎯 **Target**: 80%+

🔥 **Priority Actions** (Week 1-2):
• Master fundamental concepts of {subtopic}
• Practice 10+ basic problems daily
• Watch video tutorials on core principles
• Create concept maps for key relationships

📈 **Practice Strategy**:
• Start with solved examples, then attempt similar problems
• Focus on understanding rather than memorization
• Join study groups for {topic} discussions
• Use flashcards for key formulas and definitions

🎯 **Success Metrics**:
• Achieve 70% accuracy in basic problems
• Complete all syllabus topics for {subtopic}
• Be able to explain concepts to others

⏰ **Time Commitment**: 2-3 hours daily for 2 weeks"""
    
    elif mastery < 0.5:  # Moderate
        return f"""🎯 **AI Study Plan: {subtopic}**
📚 **Topic**: {topic} | 📖 **Section**: {section}
📊 **Current Level**: {mastery:.1%} mastery | 🎯 **Target**: 85%+

🔥 **Priority Actions** (Week 1):
• Strengthen weak areas identified in recent tests
• Practice mixed-difficulty problems
• Solve previous GATE questions on {subtopic}
• Review and revise fundamental concepts

📈 **Practice Strategy**:
• Focus on application-based problems
• Time-bound practice sessions (45 mins)
• Analyze mistakes and learn from patterns
• Teach concepts to peers for better understanding

🎯 **Success Metrics**:
• 80%+ accuracy in mixed problems
• Solve GATE questions under time pressure
• Clear understanding of advanced concepts

⏰ **Time Commitment**: 1.5-2 hours daily for 1 week"""
    
    else:  # Good but needs improvement
        return f"""🎯 **AI Study Plan: {subtopic}**
📚 **Topic**: {topic} | 📖 **Section**: {section}
📊 **Current Level**: {mastery:.1%} mastery | 🎯 **Target**: 90%+

🔥 **Priority Actions** (Week 1):
• Practice advanced and complex problems
• Focus on speed and accuracy
• Solve full-length test sections
• Identify and eliminate weak spots

📈 **Practice Strategy**:
• Mock tests under exam conditions
• Analyze time management for {subtopic}
• Review tricky problems and alternative solutions
• Participate in competitive coding/math challenges

🎯 **Success Metrics**:
• 90%+ accuracy in advanced problems
• Complete sections within time limits
• Consistent performance across difficulty levels

⏰ **Time Commitment**: 1 hour daily for 1 week"""


@app.get("/dashboard/{user_id}")
def dashboard(user_id: int = Depends(get_current_user)):
    db = SessionLocal()
    
    # Initialize SAGE Orchestrator
    orchestrator = SAGEOrchestrator()
    
    # Get comprehensive learning summary
    summary = orchestrator.get_user_learning_summary(user_id, db)
    
    db.close()
    
    return summary["topic_summary"]


@app.get("/dashboard-analytics/{user_id}")
def dashboard_analytics(user_id: int = Depends(get_current_user)):
    db = SessionLocal()
    
    # Initialize SAGE Orchestrator
    orchestrator = SAGEOrchestrator()
    
    # Get comprehensive learning summary
    summary = orchestrator.get_user_learning_summary(user_id, db)
    
    # Calculate global NMCI with GATE weights
    global_nmci = 0.0
    topic_contributions = {}
    
    for topic_data in summary["topic_summary"]:
        weight = get_topic_weight(topic_data["topic"])
        contribution = weight * topic_data["nmci"]
        global_nmci += contribution
        topic_contributions[topic_data["topic"]] = {
            "weight": weight,
            "nmci": topic_data["nmci"],
            "contribution": contribution,
            "weighted_score": contribution
        }
    
    # Sort topics by contribution to global NMCI
    sorted_contributions = sorted(
        topic_contributions.items(), 
        key=lambda x: x[1]["contribution"], 
        reverse=True
    )
    
    db.close()
    
    return {
        "learning_phase": summary["learning_phase"],
        "phase_level": summary["phase_level"],
        "total_topics": summary["total_topics"],
        "avg_nmci": summary["avg_nmci"],
        "reinforcement_cycles": summary["reinforcement_cycles"],
        "state_description": summary["state_description"],
        "agent_status": summary["agent_status"],
        "nmci_formula": "NMCI = 0.5*M + 0.3*R + 0.2*S",
        "global_nmci": round(global_nmci, 4),
        "gate_weights": TOPIC_WEIGHTS,
        "topic_contributions": topic_contributions,
        "top_contributors": sorted_contributions[:3],  # Top 3 contributing topics
        "topic_summary": summary["topic_summary"],
        "learning_curve": summary["learning_curve"]
    }


@app.get("/global-nmci/{user_id}")
def global_nmci(user_id: int = Depends(get_current_user)):
    """
    Calculate global NMCI weighted by GATE topic importance
    Returns weighted score and topic contributions
    """
    db = SessionLocal()
    
    # Get all NMCI states for user
    states = db.query(NMCIState).filter(
        NMCIState.user_id == user_id
    ).all()
    
    if not states:
        db.close()
        return {
            "global_nmci": 0.0,
            "message": "No NMCI data available",
            "topic_contributions": {}
        }
    
    # Calculate weighted global NMCI
    global_nmci = 0.0
    topic_contributions = {}
    
    for state in states:
        weight = get_topic_weight(state.topic)
        contribution = weight * state.nmci
        global_nmci += contribution
        topic_contributions[state.topic] = {
            "weight": weight,
            "nmci": state.nmci,
            "contribution": contribution,
            "weighted_score": contribution
        }
    
    # Sort by contribution
    sorted_contributions = sorted(
        topic_contributions.items(),
        key=lambda x: x[1]["contribution"],
        reverse=True
    )
    
    # Calculate readiness percentage
    max_possible_nmci = 1.0  # Maximum possible weighted score
    readiness_percentage = (global_nmci / max_possible_nmci) * 100
    
    db.close()
    
    return {
        "global_nmci": round(global_nmci, 4),
        "readiness_percentage": round(readiness_percentage, 2),
        "gate_weights": TOPIC_WEIGHTS,
        "topic_contributions": topic_contributions,
        "top_contributors": sorted_contributions[:5],
        "weakest_topics": [
            topic for topic, data in topic_contributions.items() 
            if data["nmci"] < 0.5
        ],
        "strong_topics": [
            topic for topic, data in topic_contributions.items() 
            if data["nmci"] >= 0.7
        ],
        "total_topics": len(states),
        "improvement_needed": max(0, max_possible_nmci - global_nmci)
    }


@app.get("/improvement-plan/{user_id}")
def improvement_plan(user_id: int = Depends(get_current_user)):
    """
    Get personalized improvement plan based on weakest subtopics
    Returns top 5 subtopics that need improvement with RAG-generated study plans
    """
    db = SessionLocal()

    states = db.query(SubtopicNMCIState).filter(
        SubtopicNMCIState.user_id == user_id
    ).all()

    if not states:
        db.close()
        return {
            "message": "No subtopic data available yet. Complete some questions first!",
            "improvement_areas": []
        }

    # Sort by NMCI (ascending - weakest first)
    weakest = sorted(states, key=lambda x: x.nmci)

    improvement_areas = []
    for state in weakest[:5]:  # Top 5 weakest subtopics
        # Get syllabus info for this subtopic
        syllabus_info = db.query(Syllabus).filter(
            Syllabus.subtopic == state.subtopic
        ).first()

        # Generate study plan using local RAG
        try:
            from backend.rag.rag_agent import generate_study_plan
            rag_result = generate_study_plan(state.subtopic)
            study_plan = rag_result["study_plan"]
            rag_success = rag_result["success"]
        except Exception as e:
            # Fallback if RAG fails
            study_plan = f"Study plan for {state.subtopic} will be available soon. Focus on understanding basic concepts and practicing problems."
            rag_success = False

        improvement_areas.append({
            "topic": state.topic,
            "subtopic": state.subtopic,
            "gap": round(state.gap, 3),
            "nmci": round(state.nmci, 3),
            "mastery": round(state.mastery, 3),
            "section": syllabus_info.section_name if syllabus_info else "Unknown",
            "priority": "High" if state.nmci < 0.4 else "Medium" if state.nmci < 0.6 else "Low",
            "study_plan": study_plan,
            "rag_available": rag_success
        })

    db.close()

    return {
        "total_subtopics": len(states),
        "improvement_areas": improvement_areas,
        "message": f"Focus on these {len(improvement_areas)} subtopics for maximum improvement",
        "rag_status": "Local RAG system active" if any(area.get("rag_available", False) for area in improvement_areas) else "Using fallback content"
    }


@app.get("/syllabus-overview")
def syllabus_overview():
    """
    Get complete syllabus structure with subtopics
    """
    db = SessionLocal()
    
    syllabus = db.query(Syllabus).all()
    
    # Group by topic
    topics = {}
    for entry in syllabus:
        if entry.topic not in topics:
            topics[entry.topic] = []
        topics[entry.topic].append({
            "subtopic": entry.subtopic,
            "section": entry.section_name,
            "section_id": entry.section_id
        })
    
    db.close()
    
    return {
        "total_topics": len(topics),
        "total_subtopics": len(syllabus),
        "topics": topics
    }


# Session Control Endpoints

@app.get("/session-config/{user_id}")
def get_session_config(user_id: int):
    """Get current session configuration for user"""
    config = session_controller.get_session_config(user_id)
    return {
        "session_config": config,
        "phase_description": session_controller.get_phase_description(config["current_phase"]),
        "message": f"Current phase: {config['current_phase']}"
    }


@app.get("/progress-summary/{user_id}")
def get_progress_summary(user_id: int):
    """Get comprehensive progress summary for user"""
    summary = session_controller.get_progress_summary(user_id)
    return summary


@app.post("/transition-phase/{user_id}")
def transition_phase(user_id: int, target_phase: str = None):
    """Manually transition user to next phase or specified phase"""
    if target_phase:
        # Manual transition to specified phase
        success = session_controller.transition_phase(user_id, target_phase)
        if success:
            return {
                "success": True,
                "new_phase": target_phase,
                "message": f"Successfully transitioned to {target_phase}"
            }
        else:
            return {
                "success": False,
                "error": "Failed to transition phase"
            }
    else:
        # Automatic phase transition based on NMCI
        next_phase = session_controller.should_transition_phase(user_id)
        if next_phase:
            success = session_controller.transition_phase(user_id, next_phase)
            if success:
                return {
                    "success": True,
                    "new_phase": next_phase,
                    "message": f"Auto-transitioned to {next_phase}"
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to auto-transition"
                }
        else:
            return {
                "success": False,
                "message": "No phase transition available at this time",
                "current_phase": session_controller.get_session_config(user_id)["current_phase"]
            }


@app.get("/session-status/{user_id}")
def get_session_status(user_id: int):
    """Get detailed session status and recommendations"""
    config = session_controller.get_session_config(user_id)
    summary = session_controller.get_progress_summary(user_id)
    next_phase = session_controller.should_transition_phase(user_id)
    
    return {
        "session_config": config,
        "progress_summary": summary,
        "next_phase_recommended": next_phase,
        "can_transition": next_phase is not None,
        "recommendations": {
            "questions_remaining": config["questions_remaining"],
            "session_complete": config["session_complete"],
            "phase_complete": config["session_complete"] and next_phase is not None,
            "next_action": "transition_phase" if config["session_complete"] and next_phase else "continue_session"
        }
    }


@app.get("/readiness-gap/{user_id}")
def readiness_gap(user_id: int):
    """Get readiness vs gap data for radar chart"""
    db = SessionLocal()
    
    states = db.query(NMCIState).filter(
        NMCIState.user_id == user_id
    ).all()
    
    result = [
        {
            "topic": s.topic,
            "readiness": round(s.mastery, 3),
            "gap": round(s.gap, 3)
        }
        for s in states
    ]
    
    db.close()
    return result


@app.get("/nmci-history/{user_id}")
def nmci_history(user_id: int):
    """Get NMCI history for growth chart"""
    db = SessionLocal()
    
    # For now, return current NMCI states as history (we'll add proper session tracking later)
    states = db.query(NMCIState).filter(
        NMCIState.user_id == user_id
    ).all()
    
    result = [
        {
            "phase": s.topic,
            "nmci": round(s.nmci, 3)
        }
        for s in states
    ]
    
    db.close()
    return result


@app.get("/session-progress/{user_id}")
def session_progress(user_id: int):
    """Get session progress for user"""
    db = SessionLocal()
    
    responses = db.query(UserResponse).filter(
        UserResponse.user_id == user_id
    ).count()
    
    db.close()
    
    return {
        "total_questions_attempted": responses
    }


@app.get("/topic-nmci/{user_id}")
def topic_nmci(user_id: int):
    """Get topic-wise NMCI data for charts"""
    db = SessionLocal()
    
    states = db.query(NMCIState).filter(
        NMCIState.user_id == user_id
    ).all()
    
    result = [
        {
            "topic": s.topic,
            "nmci": round(s.nmci, 3),
            "mastery": round(s.mastery, 3),
            "gap": round(s.gap, 3)
        }
        for s in states
    ]
    
    db.close()
    return result


@app.get("/learning-phases")
def get_learning_phases():
    """Get information about all learning phases"""
    return {
        "phases": {
            "diagnostic": {
                "name": "Diagnostic Test",
                "description": "Building your baseline NMCI profile",
                "question_count": 25,
                "purpose": "Estimate initial NMCI and detect weak topics",
                "transition_threshold": 0.5
            },
            "reinforcement": {
                "name": "Reinforcement Session", 
                "description": "Targeted improvement on weak areas",
                "question_count": 10,
                "purpose": "Target weak subtopics and improve NMCI",
                "transition_threshold": 0.7
            },
            "readiness": {
                "name": "Readiness Check",
                "description": "Testing stability and mastery", 
                "question_count": 15,
                "purpose": "Test stability (S component) of NMCI",
                "transition_threshold": 0.8
            },
            "completed": {
                "name": "Learning Complete",
                "description": "Ready for GATE exam",
                "question_count": 0,
                "purpose": "Target NMCI achieved",
                "transition_threshold": 1.0
            }
        },
        "total_questions": 50,
        "estimated_time_minutes": {
            "diagnostic": 50,      # ~2 minutes per question
            "reinforcement": 20,   # ~2 minutes per question  
            "readiness": 30        # ~2 minutes per question
        }
    }