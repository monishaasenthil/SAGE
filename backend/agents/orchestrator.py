from typing import Dict, List, Tuple, Optional
from datetime import datetime

class SAGEOrchestrator:
    """
    Central Agent Orchestrator - True Multi-Agent Coordination
    Manages: Dashboard → Agents → Action → NMCI Update → Repeat
    """
    
    def __init__(self):
        from .boost_assist.diagnostic import BoostAssistAgent
        from .assist_analysis.nmci_engine import AssistAnalysisAgent
        from .reinforce_adaptation.sequencer import ReinforceAdaptationAgent
        
        self.analysis_agent = AssistAnalysisAgent()
        self.reinforce_agent = ReinforceAdaptationAgent()
        self.boost_agent = BoostAssistAgent()
        
        # Learning state machine
        self.learning_phases = {
            "diagnostic": 0,
            "reinforcement": 1, 
            "development": 2,
            "readiness": 3
        }
    
    # ---------- NMCI Update Coordination ----------
    def process_answer(self, current_state, is_correct: bool, confidence: float, response_time: float) -> Dict:
        """
        Coordinate NMCI update through AssistAnalysisAgent
        Returns complete update results for persistence
        """
        nmci_result = self.analysis_agent.update_nmci(
            current_state, is_correct, confidence, response_time
        )
        
        return {
            "mastery": nmci_result["mastery"],
            "gap": nmci_result["gap"], 
            "nmci": nmci_result["nmci"],
            "reinforcement_increment": nmci_result["reinforcement_increment"],
            "effective_score": nmci_result["effective_score"],
            "guess_penalty": nmci_result["guess_penalty"],
            "agent_used": "AssistAnalysisAgent"
        }
    
    # ---------- Question Selection Coordination ----------
    def decide_next_question(self, states: List, all_topics: List[str]) -> Dict:
        """
        Coordinate question selection through agent decision tree
        Returns decision with agent attribution
        """
        if not states:
            # New user - use BoostAssistAgent for diagnostic
            diagnostic_topics = self.boost_agent.initial_diagnostic(all_topics)
            selected_topic = diagnostic_topics[0] if diagnostic_topics else all_topics[0]
            
            return {
                "selected_topic": selected_topic,
                "target_difficulty": 1,  # Start with easy for diagnostic
                "strategy": "diagnostic",
                "agent_used": "BoostAssistAgent",
                "learning_phase": "diagnostic",
                "decision_rationale": "Initial diagnostic phase - broad topic exposure"
            }
        
        # Existing user - use ReinforceAdaptationAgent
        selected_topic = self.reinforce_agent.select_topic(states, all_topics)
        
        # Find weakest state for difficulty decision
        weakest_state = min(states, key=lambda x: x.nmci)
        weakest_nmci = weakest_state.nmci
        target_difficulty = self.reinforce_agent.select_difficulty(weakest_nmci)
        
        # Determine learning phase
        learning_phase = self.reinforce_agent.get_learning_phase(states)
        
        # Determine strategy rationale
        if weakest_nmci < 0.5:
            rationale = f"Critical NMCI ({weakest_nmci:.2f}) - Thompson Sampling targeting reinforcement on {selected_topic}"
        elif weakest_nmci < 0.7:
            rationale = f"Developing NMCI ({weakest_nmci:.2f}) - Thompson Sampling balancing exploration on {selected_topic}"
        else:
            rationale = f"Ready NMCI ({weakest_nmci:.2f}) - Thompson Sampling exploring new topic: {selected_topic}"
        
        return {
            "selected_topic": selected_topic,
            "target_difficulty": target_difficulty,
            "strategy": "adaptive",
            "agent_used": "ReinforceAdaptationAgent", 
            "learning_phase": learning_phase,
            "weakest_nmci": weakest_nmci,
            "decision_rationale": rationale
        }
    
    # ---------- Diagnostic Planning ----------
    def plan_diagnostic_session(self, all_topics: List[str], user_id: int, db_session) -> Dict:
        """
        Coordinate diagnostic session through BoostAssistAgent
        """
        diagnostic_topics = self.boost_agent.initial_diagnostic(all_topics)
        
        return {
            "diagnostic_topics": diagnostic_topics,
            "session_plan": f"Expose learner to {len(diagnostic_topics)} diverse topics for baseline NMCI",
            "agent_used": "BoostAssistAgent",
            "phase": "diagnostic"
        }
    
    # ---------- Learning State Management ----------
    def get_learning_state_summary(self, states: List) -> Dict:
        """
        Analyze current learning state across all agents
        """
        if not states:
            return {
                "learning_phase": "diagnostic",
                "phase_level": 0,
                "total_topics": 0,
                "avg_nmci": 0.0,
                "reinforcement_cycles": 0,
                "state_description": "New learner - diagnostic phase needed"
            }
        
        # Calculate metrics
        total_topics = len(states)
        avg_nmci = sum(s.nmci for s in states) / total_topics
        total_reinforcement = sum(s.reinforcement_count for s in states)
        learning_phase = self.reinforce_agent.get_learning_phase(states)
        
        # Determine phase level
        phase_level = self.learning_phases.get(learning_phase, 0)
        
        # State description
        if learning_phase == "diagnostic":
            description = "Initial assessment phase - building baseline NMCI"
        elif learning_phase == "reinforcement":
            description = f"Reinforcement phase - strengthening weak areas (avg NMCI: {avg_nmci:.2f})"
        elif learning_phase == "development":
            description = f"Development phase - progressive skill building (avg NMCI: {avg_nmci:.2f})"
        else:  # readiness
            description = f"Readiness phase - advanced problem solving (avg NMCI: {avg_nmci:.2f})"
        
        return {
            "learning_phase": learning_phase,
            "phase_level": phase_level,
            "total_topics": total_topics,
            "avg_nmci": avg_nmci,
            "reinforcement_cycles": total_reinforcement,
            "state_description": description,
            "agent_status": {
                "BoostAssistAgent": "active" if learning_phase == "diagnostic" else "standby",
                "AssistAnalysisAgent": "active",  # Always active for NMCI updates
                "ReinforceAdaptationAgent": "active" if learning_phase != "diagnostic" else "standby"
            }
        }
    
    # ---------- Agent Coordination ----------
    def orchestrate_session(self, user_id: int, db_session, answer_data: Dict = None) -> Dict:
        """
        Main orchestration method - coordinates all agents
        Central decision point for all learning operations
        """
        from backend.models import Question, NMCIState, NMCIHistory, UserResponse
        
        # Get current state
        current_states = db_session.query(NMCIState).filter(
            NMCIState.user_id == user_id
        ).all()
        
        all_topics = list(set(q.topic for q in db_session.query(Question).all()))
        
        if answer_data:
            # Answer submission flow
            return self._coordinate_answer_processing(
                user_id, db_session, answer_data, current_states
            )
        else:
            # Question request flow
            return self._coordinate_question_selection(
                user_id, db_session, current_states, all_topics
            )
    
    def _coordinate_answer_processing(self, user_id: int, db_session, answer_data: Dict, current_states: List) -> Dict:
        """
        Coordinate answer processing through agent pipeline with UCB bandit updates
        """
        from backend.models import Question, NMCIState, NMCIHistory, UserResponse
        
        # Get question details
        question = db_session.query(Question).filter(
            Question.question_id == answer_data['question_id']
        ).first()
        
        if not question:
            return {"error": "Question not found"}
        
        # Step 1: Find current state for topic
        current_state = None
        for state in current_states:
            if state.topic == question.topic:
                current_state = state
                break
        
        # Step 3: Update Thompson Sampling parameters and state
        previous_nmci = current_state.nmci if current_state else 0.0
        
        # Update Thompson Sampling parameters based on answer correctness
        self.reinforce_agent.update_thompson_parameters(current_state, answer_data['is_correct'])
        
        # Step 2: Process through AssistAnalysisAgent for NMCI update
        nmci_update = self.process_answer(
            current_state,
            answer_data['is_correct'],
            answer_data['confidence'],
            answer_data['response_time'],
            db_session,
            user_id,
            answer_data['question_id']
        )
        
        # Step 4: Update NMCI state with Thompson Sampling tracking
        if not current_state:
            new_state = NMCIState(
                user_id=user_id,
                topic=question.topic,
                mastery=nmci_update['mastery'],
                gap=nmci_update['gap'],
                nmci=nmci_update['nmci'],
                reinforcement_count=nmci_update['reinforcement_increment'],
                selection_count=1,  # First selection of this topic
                total_reward=0.0,  # Not used in Thompson Sampling
                alpha=1.0 + (1 if answer_data['is_correct'] else 0),  # Prior + result
                beta=1.0 + (0 if answer_data['is_correct'] else 1),   # Prior + result
                last_updated=datetime.utcnow()
            )
            db_session.add(new_state)
        else:
            current_state.mastery = nmci_update['mastery']
            current_state.gap = nmci_update['gap']
            current_state.nmci = nmci_update['nmci']
            current_state.reinforcement_count += nmci_update['reinforcement_increment']
            current_state.selection_count += 1
            # Thompson parameters already updated in step 3
            current_state.last_updated = datetime.utcnow()
        
        # Step 5: Store response with effective_score
        response = UserResponse(
            user_id=user_id,
            question_id=answer_data['question_id'],
            selected_answer=answer_data['selected_answer'],
            is_correct=answer_data['is_correct'],
            confidence=answer_data['confidence'],
            response_time=answer_data['response_time'],
            effective_score=nmci_update['effective_score']
        )
        db_session.add(response)
        
        # Step 6: Log NMCI history
        history_count = db_session.query(NMCIHistory).filter(
            NMCIHistory.user_id == user_id,
            NMCIHistory.topic == question.topic
        ).count()
        
        history_entry = NMCIHistory(
            user_id=user_id,
            topic=question.topic,
            nmci=nmci_update['nmci'],
            mastery=nmci_update['mastery'],
            gap=nmci_update['gap'],
            session_number=history_count + 1
        )
        db_session.add(history_entry)
        
        db_session.commit()
        
        # Get updated learning state
        updated_states = db_session.query(NMCIState).filter(
            NMCIState.user_id == user_id
        ).all()
        
        learning_summary = self.get_learning_state_summary(updated_states)
        
        # Get Thompson Sampling statistics
        thompson_stats = self.reinforce_agent.get_thompson_stats(updated_states)
        exploration_status = self.reinforce_agent.get_exploration_status(updated_states)
        
        return {
            "correct": answer_data['is_correct'],
            "updated_nmci": nmci_update['nmci'],
            "effective_score": nmci_update['effective_score'],
            "guess_penalty": nmci_update['guess_penalty'],
            "mastery": nmci_update['mastery'],
            "gap": nmci_update['gap'],
            "recency": nmci_update['recency'],
            "stability": nmci_update['stability'],
            "stability_method": nmci_update['stability_method'],
            "learning_phase": learning_summary["learning_phase"],
            "agent_used": nmci_update["agent_used"],
            "formula": nmci_update["formula"],
            "thompson_stats": thompson_stats,
            "exploration_status": exploration_status,
            "learning_state": learning_summary
        }
    
    def _coordinate_question_selection(self, user_id: int, db_session, current_states: List, all_topics: List[str]) -> Dict:
        """
        Coordinate question selection through UCB bandit decision tree
        """
        from backend.models import Question
        
        # Step 1: Agent decision making using UCB bandit
        decision = self.decide_next_question(current_states, all_topics)
        
        # Step 2: Question selection using ReinforceAdaptationAgent
        question = self.reinforce_agent.select_question(
            db_session, user_id, decision["selected_topic"], decision["target_difficulty"]
        )
        
        if not question:
            return {"error": "No question found"}
        
        # Step 3: Get learning state summary
        learning_summary = self.get_learning_state_summary(current_states)
        
        # Step 4: Get Thompson Sampling statistics for transparency
        thompson_stats = self.reinforce_agent.get_thompson_stats(current_states)
        exploration_status = self.reinforce_agent.get_exploration_status(current_states)
        
        return {
            "question_id": question.question_id,
            "topic": question.topic,
            "question": question.question_text,
            "options": question.options,
            "learning_phase": decision["learning_phase"],
            "strategy": decision["strategy"],
            "agent_used": decision["agent_used"],
            "selected_topic": decision["selected_topic"],
            "target_difficulty": decision["target_difficulty"],
            "weakest_nmci": decision.get("weakest_nmci"),
            "decision_rationale": decision["decision_rationale"],
            "learning_state": learning_summary,
            "thompson_stats": thompson_stats,
            "exploration_status": exploration_status
        }
    
    def get_user_learning_summary(self, user_id: int, db_session) -> Dict:
        """
        Get comprehensive learning summary for dashboard
        """
        from backend.models import NMCIState, NMCIHistory
        
        states = db_session.query(NMCIState).filter(
            NMCIState.user_id == user_id
        ).all()
        
        history = db_session.query(NMCIHistory).filter(
            NMCIHistory.user_id == user_id
        ).all()
        
        learning_summary = self.get_learning_state_summary(states)
        
        return {
            **learning_summary,
            "topic_summary": [
                {
                    "topic": s.topic,
                    "mastery": s.mastery,
                    "gap": s.gap,
                    "nmci": s.nmci,
                    "reinforcement_count": s.reinforcement_count
                }
                for s in states
            ],
            "learning_curve": [
                {
                    "topic": h.topic,
                    "session": h.session_number,
                    "nmci": h.nmci,
                    "mastery": h.mastery,
                    "gap": h.gap
                }
                for h in history
            ]
        }
