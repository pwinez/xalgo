"""
Constants and scoring configuration representing the core X-Algorithm priorities.
Based on the open-source x-algorithm repository (Prediction Score logic).
"""

# Base prediction weights mimicking the X algorithm values.
# These values dictate our bot's engagement priorities.
ENGAGEMENT_WEIGHTS = {
    "reply": 27.0,          # Highest weight - contextual replies
    "repost": 20.0,         # Secondary high weight
    "profile_click": 10.0,
    "like": 0.5,            # Basic like has exceptionally low weight compared to reply/repost
    "dwell_time": 0.005     # Weight multiplied by seconds of valid dwell
}

# Thresholds and Limits for algorithmic simulations
DWELL_TIME_MIN_SEC = 15.0
DWELL_TIME_MAX_SEC = 45.0
THREAD_DWELL_MIN_SEC = 5.0
THREAD_DWELL_MAX_SEC = 10.0

# 30-60 Minute rule: To pass the "Test Distribution" phase, engagement must happen within this window
TEST_DISTRIBUTION_MINUTES_MIN = 30
TEST_DISTRIBUTION_MINUTES_MAX = 60

# Penalty configurations
PENALTY_FAST_SCROLL_THRESHOLD_PX_PER_SEC = 1000 # Max pixels per second before penalty


class EngagementDecision:
    """
    Evaluates potential actions against the X Prediction Score to ensure maximum ROI.
    """
    
    @staticmethod
    def calculate_projected_score(reply: bool=False, repost: bool=False, like: bool=False, dwell_seconds: float=0.0) -> float:
        """
        Calculates projected engagement score based on given actions.
        Tweet Score = (Reply * W_reply) + (Repost * W_repost) + (DwellTime * W_dwell) + (Like * W_like)
        """
        score = 0.0
        if reply: 
            score += ENGAGEMENT_WEIGHTS["reply"]
        if repost: 
            score += ENGAGEMENT_WEIGHTS["repost"]
        if like: 
            score += ENGAGEMENT_WEIGHTS["like"]
        
        # Add dwell time cap if needed by original formula, assuming linear projection here
        score += (dwell_seconds * ENGAGEMENT_WEIGHTS["dwell_time"])
        return score

    @staticmethod
    def get_priority_action() -> str:
        """
        Determines the single best action based on the Engagement Hierarchy.
        Always returns 'reply' due to its highest weight in the X-Algorithm.
        """
        # A more complex system might dynamically pick based on bot persona quotas
        action = max(
            [("reply", ENGAGEMENT_WEIGHTS["reply"]), 
             ("repost", ENGAGEMENT_WEIGHTS["repost"]), 
             ("like", ENGAGEMENT_WEIGHTS["like"])], 
            key=lambda item: item[1]
        )
        return action[0]

