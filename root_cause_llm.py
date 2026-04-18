import google.generativeai as genai

def explain_risk(factors: dict):
    prompt = f"""
    Explain accident risk based on:
    Lane changes: {factors.get('lane_changes')}
    Speed variance: {factors.get('speed_variance')}
    Road hazards: {factors.get('road_hazards')}
    Traffic density: {factors.get('traffic_density')}
    """

    response = genai.GenerativeModel("gemini-1.5-flash") \
        .generate_content(prompt)

    return response.text
