"""
Session Controller for SAGE Adaptive Learning System
Manages phase-based question counts and learning progression
"""

from typing import Dict, List, Optional
from datetime import datetime
from sqlalchemy import func
from database import SessionLocal
from models import User, NMCIState, UserResponse

class SessionController:
    """
    Controls session flow and question allocation based on learning phases
    """
    
    # Phase-based question counts
    PHASE_QUESTION_COUNTS = {
        "diagnostic": 25,      # Baseline building phase
        "reinforcement": 10,    # Targeted improvement phase  
        "readiness": 15        # Stability testing phase
    }
    
    # Phase transition thresholds
    PHASE_THRESHOLDS = {
        "diagnostic_to_reinforcement": 0.5,  # Avg NMCI to exit diagnostic
        "reinforcement_to_readiness": 0.7,  # Avg NMCI to enter readiness
        "readiness_completion": 0.8         # Target NMCI for completion
    }
    
    def __init__(self):
        self.current_phase = "diagnostic"
        self.session_questions_answered = 0
        self.session_target_count = self.PHASE_QUESTION_COUNTS["diagnostic"]
    
    def get_session_config(self, user_id: int) -> Dict:
        """
        Get current session configuration for a user
        """
        db = SessionLocal()
        
        try:
            user = db.query(User).filter(User.user_id == user_id).first()
            if not user:
                return self._get_default_config()
            
            # Get user's current learning phase
            current_phase = user.learning_phase or "diagnostic"
            session_count = user.session_count or 0
            
            # Get questions answered in current session
            current_session_responses = db.query(UserResponse).filter(
                UserResponse.user_id == user_id,
                func.date(UserResponse.timestamp) == datetime.utcnow().date()
            ).count()
            
            config = {
                "current_phase": current_phase,
                "session_count": session_count,
                "questions_answered_current_session": current_session_responses,
                "target_questions": self.PHASE_QUESTION_COUNTS[current_phase],
                "questions_remaining": max(0, self.PHASE_QUESTION_COUNTS[current_phase] - current_session_responses),
                "session_complete": current_session_responses >= self.PHASE_QUESTION_COUNTS[current_phase]
            }
            
            return config
            
        except Exception as e:
            print(f"Error getting session config: {e}")
            return self._get_default_config()
        finally:
            db.close()
    
    def _get_default_config(self) -> Dict:
        """Return default configuration for new users"""
        return {
            "current_phase": "diagnostic",
            "session_count": 0,
            "questions_answered_current_session": 0,
            "target_questions": 25,
            "questions_remaining": 25,
            "session_complete": False
        }
    
    def should_transition_phase(self, user_id: int) -> Optional[str]:
        """
        Determine if user should transition to next phase
        Returns next phase name or None if no transition needed
        """
        db = SessionLocal()
        
        try:
            user = db.query(User).filter(User.user_id == user_id).first()
            if not user:
                return None
            
            current_phase = user.learning_phase or "diagnostic"
            
            # Get average NMCI for phase transition decisions
            nmci_states = db.query(NMCIState).filter(NMCIState.user_id == user_id).all()
            
            if not nmci_states:
                return None
            
            avg_nmci = sum(state.nmci for state in nmci_states) / len(nmci_states)
            
            # Phase transition logic
            if current_phase == "diagnostic":
                if avg_nmci >= self.PHASE_THRESHOLDS["diagnostic_to_reinforcement"]:
                    return "reinforcement"
            elif current_phase == "reinforcement":
                if avg_nmci >= self.PHASE_THRESHOLDS["reinforcement_to_readiness"]:
                    return "readiness"
            elif current_phase == "readiness":
                if avg_nmci >= self.PHASE_THRESHOLDS["readiness_completion"]:
                    return "completed"
            
            return None
            
        except Exception as e:
            print(f"Error checking phase transition: {e}")
            return None
        finally:
            db.close()
    
    def transition_phase(self, user_id: int, new_phase: str) -> bool:
        """
        Transition user to new learning phase
        """
        db = SessionLocal()
        
        try:
            user = db.query(User).filter(User.user_id == user_id).first()
            if not user:
                return False
            
            old_phase = user.learning_phase
            user.learning_phase = new_phase
            
            # Increment session count when completing a phase
            if old_phase != new_phase:
                user.session_count = (user.session_count or 0) + 1
            
            db.commit()
            print(f"User {user_id} transitioned from {old_phase} to {new_phase}")
            return True
            
        except Exception as e:
            print(f"Error transitioning phase: {e}")
            db.rollback()
            return False
        finally:
            db.close()
    
    def get_phase_description(self, phase: str) -> str:
        """Get human-readable description of learning phase"""
        descriptions = {
            "diagnostic": "Diagnostic Test - Building your baseline NMCI profile",
            "reinforcement": "Reinforcement Session - Targeted improvement on weak areas",
            "readiness": "Readiness Check - Testing stability and mastery",
            "completed": "Learning Complete - Ready for GATE exam"
        }
        return descriptions.get(phase, "Unknown Phase")
    
    def get_progress_summary(self, user_id: int) -> Dict:
        """
        Get comprehensive progress summary for user
        """
        db = SessionLocal()
        
        try:
            user = db.query(User).filter(User.user_id == user_id).first()
            if not user:
                return {"error": "User not found"}
            
            # Get NMCI states
            nmci_states = db.query(NMCIState).filter(NMCIState.user_id == user_id).all()
            
            # Calculate statistics
            if nmci_states:
                avg_nmci = sum(state.nmci for state in nmci_states) / len(nmci_states)
                total_topics = len(nmci_states)
                strong_topics = len([s for s in nmci_states if s.nmci >= 0.7])
                weak_topics = len([s for s in nmci_states if s.nmci < 0.5])
            else:
                avg_nmci = 0.0
                total_topics = 0
                strong_topics = 0
                weak_topics = 0
            
            # Get session config
            session_config = self.get_session_config(user_id)
            
            # Get next phase recommendation
            next_phase = self.should_transition_phase(user_id)
            
            summary = {
                "user_id": user_id,
                "current_phase": user.learning_phase,
                "phase_description": self.get_phase_description(user.learning_phase),
                "session_count": user.session_count,
                "avg_nmci": round(avg_nmci, 3),
                "total_topics_mastered": total_topics,
                "strong_topics": strong_topics,
                "weak_topics": weak_topics,
                "current_session": {
                    "questions_answered": session_config["questions_answered_current_session"],
                    "target_questions": session_config["target_questions"],
                    "questions_remaining": session_config["questions_remaining"],
                    "progress_percentage": round((session_config["questions_answered_current_session"] / session_config["target_questions"]) * 100, 1),
                    "session_complete": session_config["session_complete"]
                },
                "next_phase_recommended": next_phase,
                "overall_progress": self._calculate_overall_progress(avg_nmci, user.learning_phase)
            }
            
            return summary
            
        except Exception as e:
            print(f"Error getting progress summary: {e}")
            return {"error": str(e)}
        finally:
            db.close()
    
    def _calculate_overall_progress(self, avg_nmci: float, current_phase: str) -> float:
        """Calculate overall learning progress percentage"""
        if current_phase == "diagnostic":
            # Progress based on diagnostic completion
            return min(100, (avg_nmci / 0.5) * 100)  # 50% NMCI = 100% diagnostic progress
        elif current_phase == "reinforcement":
            # Progress from 50% to 70% NMCI
            return 50 + min(50, ((avg_nmci - 0.5) / 0.2) * 50)
        elif current_phase == "readiness":
            # Progress from 70% to 80% NMCI
            return 70 + min(30, ((avg_nmci - 0.7) / 0.1) * 30)
        else:
            return min(100, avg_nmci * 100)

# Global session controller instance
session_controller = SessionController()
