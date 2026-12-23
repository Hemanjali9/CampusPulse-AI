CLASSIFICATION_PROMPT = """Analyze a campus complaint and return strict JSON:
category, subcategory, location, summary"""

PRIORITY_PROMPT = """Analyze campus complaint severity and return strict JSON:
priority, reason, safety_risk"""

DUPLICATE_PROMPT = """Compare complaint text with active complaints. Return strict JSON:
possible_duplicate_ids, similarity_scores, recommended_action, explanation"""

ASSIGNMENT_PROMPT = """Recommend a campus department and return strict JSON:
department_id, department_name, reason"""

RESOLUTION_PROMPT = """Recommend advisory maintenance actions and return strict JSON:
actions, explanation"""
