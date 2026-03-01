import random
import numpy as np
from typing import List, Optional

class ReinforceAdaptationAgent:
    """
    Reinforce Adaptation Agent - Thompson Sampling Bayesian Bandit for Adaptive Topic Selection
    Replaces UCB with probabilistic exploration-exploitation using Beta distributions
    """
    
    def __init__(self, reinforcement_thresholds=(0.5, 0.7)):
        self.low_threshold, self.high_threshold = reinforcement_thresholds
        
    def select_topic(self, states: List, all_topics: List[str]) -> str:
        """
        Enhanced Thompson Sampling for reinforcement learning
        Combines probabilistic exploration with gap-weighted targeting
        
        Algorithm:
        1. Sample θ ~ Beta(α, β) for each topic
        2. Weight by gap (1 - NMCI) to prioritize weak areas
        3. Select topic with highest weighted sample
        
        This naturally targets weak areas while maintaining exploration
        """
        if not states:
            # No existing state - return random topic for initial exploration
            return random.choice(all_topics)
        
        best_weighted_sample = -1.0
        selected_topic = None
        
        for state in states:
            # Sample θ ~ Beta(α, β) for each topic
            # This represents the estimated success probability
            theta_sample = np.random.beta(state.alpha, state.beta)
            
            # Weight by gap to prioritize weak areas in reinforcement phase
            # Higher gap = more weight = more likely to be selected
            gap_weight = 1 + (state.gap * 2)  # Amplify gap influence
            weighted_sample = theta_sample * gap_weight
            
            # Select topic with highest weighted sample
            if weighted_sample > best_weighted_sample:
                best_weighted_sample = weighted_sample
                selected_topic = state.topic
        
        return selected_topic if selected_topic else states[0].topic
    
    def select_difficulty(self, nmci: float) -> int:
        """
        Select difficulty level based on current NMCI
        Uses progressive difficulty scaling
        """
        if nmci < self.low_threshold:
            return 1  # Easy - focus on building foundation
        elif nmci < self.high_threshold:
            return 2  # Medium - progressive challenge
        else:
            return 3  # Hard - advanced problems
    
    def select_question(self, db_session, user_id: int, selected_topic: str, target_difficulty: int) -> Optional[object]:
        """
        Select specific question preventing repetition
        Implements 3-tier fallback system
        """
        from backend.models import Question, UserResponse
        
        # Get attempted question IDs to prevent repetition
        attempted = db_session.query(UserResponse.question_id).filter(
            UserResponse.user_id == user_id
        ).all()
        attempted_ids = [q[0] for q in attempted]
        
        # Tier 1: Unattempted questions with target difficulty and topic
        questions = db_session.query(Question).filter(
            Question.topic == selected_topic,
            Question.difficulty == target_difficulty,
            ~Question.question_id.in_(attempted_ids)
        ).all()
        
        if questions:
            return random.choice(questions)
        
        # Tier 2: Any unattempted questions in topic
        questions = db_session.query(Question).filter(
            Question.topic == selected_topic,
            ~Question.question_id.in_(attempted_ids)
        ).all()
        
        if questions:
            return random.choice(questions)
        
        # Tier 3: All questions in topic (if all attempted)
        questions = db_session.query(Question).filter(
            Question.topic == selected_topic
        ).all()
        
        if questions:
            return random.choice(questions)
        
        return None
    
    def should_reinforce(self, nmci: float) -> bool:
        """
        Determine if reinforcement cycle should be incremented
        """
        return nmci < self.low_threshold
    
    def get_learning_phase(self, states: List) -> str:
        """
        Determine current learning phase based on overall NMCI state
        """
        if not states:
            return "diagnostic"
        
        avg_nmci = sum(s.nmci for s in states) / len(states)
        
        if avg_nmci < self.low_threshold:
            return "reinforcement"
        elif avg_nmci < self.high_threshold:
            return "development"
        else:
            return "readiness"
    
    def update_thompson_parameters(self, state, is_correct: bool) -> None:
        """
        Update Thompson Sampling parameters based on answer correctness
        α (alpha) = successes, β (beta) = failures
        """
        if is_correct:
            state.alpha += 1  # Increment success count
        else:
            state.beta += 1   # Increment failure count
    
    def get_thompson_stats(self, states: List) -> dict:
        """
        Get comprehensive Thompson Sampling statistics for analysis
        """
        if not states:
            return {}
        
        stats = {}
        for state in states:
            # Calculate expected value and variance of Beta distribution
            expected_value = state.alpha / (state.alpha + state.beta) if (state.alpha + state.beta) > 0 else 0.5
            variance = (state.alpha * state.beta) / ((state.alpha + state.beta)**2 * (state.alpha + state.beta + 1)) if (state.alpha + state.beta) > 1 else 0.25
            
            # Calculate uncertainty (standard deviation)
            uncertainty = np.sqrt(variance)
            
            stats[state.topic] = {
                'alpha': state.alpha,
                'beta': state.beta,
                'successes': state.alpha - 1,  # Subtract prior
                'failures': state.beta - 1,    # Subtract prior
                'total_trials': (state.alpha - 1) + (state.beta - 1),
                'success_rate': expected_value,
                'uncertainty': uncertainty,
                'confidence_interval_width': 1.96 * uncertainty,  # 95% CI
                'nmci': state.nmci,
                'mastery': state.mastery,
                'selection_count': state.selection_count
            }
        
        return stats
    
    def get_exploration_status(self, states: List) -> dict:
        """
        Analyze exploration vs exploitation balance for Thompson Sampling
        """
        if not states:
            return {"status": "full_exploration", "message": "No data - exploring all topics"}
        
        total_trials = sum((s.alpha - 1) + (s.beta - 1) for s in states)
        explored_topics = len([s for s in states if (s.alpha - 1) + (s.beta - 1) > 0])
        uncertain_topics = len([s for s in states if min(s.alpha, s.beta) < 3])  # High uncertainty
        
        if uncertain_topics > 0:
            return {
                "status": "bayesian_exploration", 
                "message": f"Exploring {uncertain_topics} uncertain topics with high variance",
                "explored_ratio": explored_topics / len(states),
                "total_trials": total_trials,
                "uncertain_topics": uncertain_topics
            }
        else:
            return {
                "status": "bayesian_exploitation",
                "message": f"Exploiting {explored_topics} well-characterized topics",
                "explored_ratio": 1.0,
                "total_trials": total_trials,
                "uncertain_topics": 0
            }
    
    def get_topic_confidence(self, state) -> dict:
        """
        Get confidence metrics for a specific topic
        """
        total_trials = (state.alpha - 1) + (state.beta - 1)
        if total_trials == 0:
            return {
                "confidence_level": "none",
                "message": "No data available",
                "success_rate": 0.5,
                "uncertainty": 0.5
            }
        
        success_rate = state.alpha / (state.alpha + state.beta)
        variance = (state.alpha * state.beta) / ((state.alpha + state.beta)**2 * (state.alpha + state.beta + 1))
        uncertainty = np.sqrt(variance)
        
        # Classify confidence based on sample size
        if total_trials < 5:
            confidence_level = "very_low"
        elif total_trials < 10:
            confidence_level = "low"
        elif total_trials < 20:
            confidence_level = "medium"
        elif total_trials < 50:
            confidence_level = "high"
        else:
            confidence_level = "very_high"
        
        return {
            "confidence_level": confidence_level,
            "success_rate": success_rate,
            "uncertainty": uncertainty,
            "total_trials": total_trials,
            "message": f"Confidence: {confidence_level} based on {total_trials} trials"
        }
