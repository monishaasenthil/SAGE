import random

class BoostAssistAgent:
    """
    Boost Assist Agent - Initial profiling and baseline setup
    Handles diagnostic phase and initial topic exposure
    """
    
    def initial_diagnostic(self, all_topics):
        """
        Select diverse topics for initial diagnostic session
        Ensures broad coverage across all available topics
        """
        # Sample up to 5 topics or all topics if less than 5
        sample_size = min(5, len(all_topics))
        return random.sample(all_topics, sample_size)
    
    def baseline_setup(self, user_id, db_session):
        """
        Setup baseline NMCI state for new user
        Creates initial mastery estimates across topics
        """
        from backend.models import NMCIState
        
        # Get all topics for baseline
        all_topics = list(set(q.topic for q in db_session.query(Question).all()))
        
        baseline_states = []
        for topic in all_topics:
            # Initial mastery starts at 0.3 (moderate uncertainty)
            initial_mastery = 0.3
            initial_gap = 1 - initial_mastery
            initial_nmci = initial_mastery  # NMCI = mastery initially
            
            state = NMCIState(
                user_id=user_id,
                topic=topic,
                mastery=initial_mastery,
                gap=initial_gap,
                nmci=initial_nmci,
                reinforcement_count=0
            )
            baseline_states.append(state)
        
        return baseline_states
