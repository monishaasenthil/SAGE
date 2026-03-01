from datetime import datetime
import numpy as np

class AssistAnalysisAgent:
    """
    Assist Analysis Agent - Official SAGE NMCI Computation (Phase 2)
    Implements validated M+R+S weighted formulation with empirical weights
    Enhanced with historical stability calculation
    """
    
    def __init__(self, learning_rate=0.4, weights=(0.5, 0.3, 0.2)):
        self.learning_rate = learning_rate
        self.w1, self.w2, self.w3 = weights  # Validated empirical weights
    
    def detect_guess_penalty(self, is_correct, confidence, response_time):
        """
        Enhanced SAGE guess detection with multiple indicators:
        1. Low confidence + fast response (lucky guess)
        2. High confidence + wrong answer (overconfidence)
        3. Very fast response regardless of confidence (random guess)
        4. Low confidence correct (uncertain knowledge)
        """
        penalty = 0.0
        
        # Indicator 1: Very fast response (< 5 seconds) suggests guessing
        if response_time < 5:
            penalty += 0.3
        
        # Indicator 2: Low confidence on correct answer
        if is_correct and confidence < 0.5:
            penalty += 0.4  # Lucky guess likely
        
        # Indicator 3: High confidence on wrong answer (overconfidence penalty)
        if not is_correct and confidence > 0.7:
            penalty += 0.5  # Overconfident but wrong
        
        # Indicator 4: Extremely fast + low confidence (random guess)
        if response_time < 3 and confidence < 0.4:
            penalty += 0.5  # Clear random guess
        
        # Cap penalty at 0.9 (never completely zero out correct answers)
        return min(penalty, 0.9)
    
    def calculate_effective_score(self, is_correct, confidence, guess_penalty):
        """
        Official SAGE Effective Score formula
        E = Correctness × Confidence × (1 − GuessPenalty)
        """
        return is_correct * confidence * (1 - guess_penalty)
    
    def calculate_stability(self, db_session, user_id, topic, effective_score):
        """
        Enhanced Stability calculation based on historical variance
        S = 1 − normalized_variance(last_k_effective_scores)
        Lower variance = more consistent performance = higher stability
        """
        from backend.models import UserResponse, Question
        
        try:
            # Get last 5 responses for this user in this topic
            recent_responses = db_session.query(UserResponse.effective_score).join(
                Question, UserResponse.question_id == Question.question_id
            ).filter(
                UserResponse.user_id == user_id,
                Question.topic == topic
            ).order_by(UserResponse.response_id.desc()).limit(5).all()
            
            recent_scores = [r.effective_score for r in recent_responses if r.effective_score is not None]
            
            # Add current score to the list
            recent_scores.insert(0, effective_score)
            
            if len(recent_scores) >= 3:
                # Calculate variance of recent effective scores
                variance = np.var(recent_scores)
                # Normalize variance to [0, 1] range (max variance is 0.25 for binary outcomes)
                normalized_variance = min(variance / 0.25, 1.0)
                stability = max(0.1, 1 - normalized_variance)  # Lower variance = higher stability
            elif len(recent_scores) == 2:
                # Not enough data - use simple consistency check
                stability = 0.8 if abs(recent_scores[0] - recent_scores[1]) < 0.3 else 0.5
            else:
                # First attempt - neutral baseline
                stability = 0.6
            
            return stability
            
        except Exception as e:
            print(f"Error calculating stability: {e}")
            return 0.6  # Fallback to neutral baseline
    
    def update_nmci(self, current_state, is_correct, confidence, response_time, db_session=None, user_id=None, topic=None):
        """
        Official SAGE NMCI computation (Phase 2 validated formulation)
        Enhanced with historical stability calculation and improved guessing detection
        M_new = (1 − λ)M_old + λE
        NMCI = w1*M + w2*R + w3*S
        """
        # -------------------------------
        # 1. Correctness
        # -------------------------------
        correctness = 1 if is_correct else 0
        
        # -------------------------------
        # 2. Enhanced Guess Detection
        # -------------------------------
        guess_penalty = self.detect_guess_penalty(is_correct, confidence, response_time)
        
        # -------------------------------
        # 3. Effective Score (E)
        # -------------------------------
        effective_score = self.calculate_effective_score(correctness, confidence, guess_penalty)
        
        # -------------------------------
        # 4. Mastery Update (M)
        # -------------------------------
        if not current_state:
            mastery = effective_score
        else:
            mastery = (1 - self.learning_rate) * current_state.mastery + self.learning_rate * effective_score
        
        # Ensure mastery stays in [0, 1]
        mastery = max(0.0, min(1.0, mastery))
        
        # -------------------------------
        # 5. Recency (R)
        # -------------------------------
        recency = effective_score
        
        # -------------------------------
        # 6. Stability (S) - Enhanced Historical Variance
        # -------------------------------
        if db_session and user_id and topic:
            stability = self.calculate_stability(db_session, user_id, topic, effective_score)
        else:
            # Fallback to response-time based stability for backward compatibility
            if response_time < 5:
                stability = 0.5  # Very fast responses - likely guessing
            elif response_time < 15:
                stability = 0.8  # Normal response time - stable
            else:
                stability = 0.6  # Slow responses - may indicate uncertainty
        
        # -------------------------------
        # 7. FINAL NMCI (OFFICIAL SAGE MODEL)
        # -------------------------------
        # NMCI = w1*M + w2*R + w3*S where w1 + w2 + w3 = 1
        nmci = (self.w1 * mastery) + (self.w2 * recency) + (self.w3 * stability)
        
        # Ensure NMCI stays in [0, 1]
        nmci = max(0.0, min(1.0, nmci))
        gap = 1 - mastery
        
        # Reinforcement counting for weak NMCI
        reinforcement_increment = 1 if nmci < 0.5 else 0
        
        return {
            "mastery": mastery,
            "gap": gap,
            "nmci": nmci,
            "reinforcement_increment": reinforcement_increment,
            "effective_score": effective_score,
            "guess_penalty": guess_penalty,
            "recency": recency,
            "stability": stability,
            "agent_used": "AssistAnalysisAgent",
            "formula": "NMCI = 0.5*M + 0.3*R + 0.2*S",
            "stability_method": "historical_variance" if db_session else "response_time",
            "guessing_detected": guess_penalty > 0.3
        }
