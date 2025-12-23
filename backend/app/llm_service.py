"""LLM service for parameter extraction using Google Gemini."""
import json
import time
from typing import Dict, Any, List
from app.config import settings
from app.models import ExtractedParameters

# #region agent log
def log_debug(hypothesis_id, message, data=None):
    log_entry = {
        "sessionId": "debug-session",
        "runId": "initial-test",
        "hypothesisId": hypothesis_id,
        "location": "llm_service.py",
        "message": message,
        "data": data,
        "timestamp": int(time.time() * 1000)
    }
    try:
        with open(r"d:\DevHouse\Small Business Orchestrator\.cursor\debug.log", "a") as f:
            f.write(json.dumps(log_entry) + "\n")
    except Exception as e:
        print(f"Failed to write to debug log: {e}")
# #endregion

try:
    # #region agent log
    log_debug("A", "Attempting new import: from google import genai")
    # #endregion
    from google import genai
    # #region agent log
    log_debug("A", "Import successful")
    # #endregion
except ImportError as e:
    # #region agent log
    log_debug("A", f"Import failed: {str(e)}")
    # #endregion
    # Fallback to old SDK if new one is not installed yet (though requirements.txt was updated)
    import google.generativeai as genai_old


class LLMService:
    """Service for extracting parameters from user queries using Gemini."""
    
    def __init__(self):
        """Initialize Gemini client."""
        # #region agent log
        log_debug("B", "Initializing LLMService", {"api_key_set": bool(settings.gemini_api_key)})
        # #endregion
        try:
            if 'genai' in globals() and hasattr(genai, 'Client'):
                # #region agent log
                log_debug("B", "Using new genai.Client")
                # #endregion
                self.client = genai.Client(api_key=settings.gemini_api_key)
                self.use_new_sdk = True
            else:
                # #region agent log
                log_debug("B", "Falling back to old google.generativeai")
                # #endregion
                genai_old.configure(api_key=settings.gemini_api_key)
                self.model = genai_old.GenerativeModel('gemini-1.5-flash')
                self.use_new_sdk = False
        except Exception as e:
            # #region agent log
            log_debug("B", f"Initialization failed: {str(e)}")
            # #endregion
            raise
        
    def extract_parameters(self, user_message: str, conversation_history: List[Dict[str, str]] = None) -> ExtractedParameters:
        """
        Extract parameters from user message to determine which skills to call.
        
        Args:
            user_message: The user's input message
            conversation_history: Previous conversation messages for context
            
        Returns:
            ExtractedParameters object with skills to call and their parameters
        """
        # Build context from conversation history
        context = ""
        if conversation_history:
            context = "\n".join([
                f"{msg.get('role', 'user')}: {msg.get('content', '')}"
                for msg in conversation_history[-5:]  # Last 5 messages for context
            ])
            context += "\n\n"
        
        # Create the prompt for parameter extraction
        prompt = f"""You are an AI assistant helping users start small businesses or non-profits. 
Your role is to have a conversation with the user to gather ALL required information before calling any skills.

**IMPORTANT: Ask for every piece of information explicitly. Only use default or assumed values if the user skips answering them.**

Analyze the user's message and extract relevant information to determine which of these 5 skills should be called:

1. **score_mentor** - SCORE Mentor Matcher: Find industry/expertise-matched mentor leads
   - Requires: industry_filter OR expertise_filter (at least one)
   - Optional: limit (default: 10)
   - Extract: industry (e.g., "Retail", "Food & Beverage", "Information Technology"), 
     expertise (e.g., "Marketing Strategy", "Business Plan", "Accounting & Finance")

2. **cal_business** - California Business Registration Forms: Get registration forms and fees
   - REQUIRED: entity_type (e.g., "LLC", "LLC Foreign", "Corporation Domestic", "LP Domestic, General Partnership")
   - MUST extract or infer the business entity type. If not mentioned, ask in missing_info

3. **thomasnet** - Thomasnet Vendor Scout: Find North American suppliers
   - Requires: search_term (product/service category)
   - Optional: limit (default: 5), verified_only (default: false)
   - Extract: What products/materials/services they need (e.g., "coffee beans", "packaging", "steel")

4. **grants** - California Grant Opportunities: Find funding opportunities
   - Requires: keywords (grant search terms)
   - Optional: include_active (default: true), include_forecasted (default: true)
   - Extract: Keywords related to their business type, industry, or needs

5. **safety** - Neighborhood Safety Assessment: View crime data for location
   - Requires: location (address, city, or place name)
   - Optional: radius_miles (default: 0.5, max: 5), days_back (default: 7, max: 28)
   - Extract: Location information (city, state, address)

**Conversational Extraction Rules:**

**PHASE 1: Understand what the user wants**
- Identify which skills are relevant to their business goals
- Don't make assumptions - if unclear, ask what they need help with

**PHASE 2: Gather COMPLETE information for each relevant skill**

For **score_mentor** (if they want mentors):
- Ask: "Which industry do you want to find mentors in?" (Retail, Healthcare, Restaurant)
- Ask: "What should be their expertise?" (e.g., Marketing Strategy, Business Plan, Accounting)
- Ask: "How many mentor recommendations would you like?" (can default to 5)

For **cal_business** (if they want registration info):
- Ask: "What type of business entity do you want to form?" 
- List options: 
Corporations - California (Domestic)
Corporations - Foreign (Out-of-State or Out-of-Country)
Corporations - Statement of Information
Limited Liability Companies - California (Domestic)
Limited Liability Companies - Foreign (Out-of-State or Out-of-Country)
Limited Liability Companies - Statement of Information
Limited Partnership - California (Domestic)
Limited Partnership - Foreign (Out-of-State or Out-of-Country)
General Partnership
Limited Liability Partnership
Other Business Filings
Business Records

For **thomasnet** (if they need suppliers):
- Ask: "What specific products, materials, or services do you need suppliers for?"
- Ask: "How many supplier results would you like?" (can default to 5)
- Ask: "Do you want only verified suppliers, or all results?" (can default to false)

For **grants** (if they want funding):
- Ask: "What keywords should I use to search for grants?" (business type, industry, specific programs)
- Ask: "Do you want to see both active grants and forecasted/upcoming grants?" (can default to true)

For **safety** (if they want location safety info):
- Ask: "What is the specific address or location you're considering?"
- Ask: "What radius (in miles) should I check around that location?" (0.5 to 5 miles, can default to 0.5)
- Ask: "How many days back should I look for crime data?" (7 to 28 days, can default to 7)

**CRITICAL RULES:**
- DO NOT call any skill until ALL its required parameters are collected
- If user's initial message doesn't provide complete info, add detailed questions to missing_info
- Only include a skill in skills_to_call when you have ALL its required parameters WITH explicit user-provided values
- Be conversational and explain WHY you need each piece of information

**Output Format (JSON only):**

EXAMPLE 1 - When you need to ask questions (no complete information yet):
{{
  "skills_to_call": [],
  "parameters": {{}},
  "missing_info": [
    "I'd be happy to help you start your [business_type] [in location if mentioned]! To provide you with personalized guidance, I need to gather some details.",
    "",
    "Please answer the questions that are relevant to what you need help with:",
    "",
    "🎯 **1. Mentorship (SCORE)**",
    "What specific areas would you like mentoring in?",
    "Examples: Marketing Strategy, Business Plan, Financial Planning, Operations Management",
    "",
    "📋 **2. Business Registration (California)**",
    "What type of business entity would you like to form?",
    "Options:",
    "  • Limited Liability Companies - California (Domestic)",
    "  • Corporations - California (Domestic)",
    "  • Limited Partnership - California (Domestic)",
    "  • General Partnership",
    "  • Limited Liability Partnership",
    "  • Foreign entities (out-of-state)",
    "",
    "🏭 **3. Suppliers (Thomasnet)**",
    "What specific products, materials, or equipment do you need suppliers for?",
    "Examples: [relevant examples based on their business type]",
    "",
    "💰 **4. Grants & Funding**",
    "Would you like me to search for grants? If yes, what keywords should I use?",
    "Examples: industry terms, business type, target programs",
    "",
    "🛡️ **5. Neighborhood Safety**",
    "Would you like a safety assessment for [their location if mentioned, otherwise 'your area']?",
    "If yes, please provide:",
    "  • Specific address or neighborhood",
    "  • Radius to check (0.5 to 5 miles)",
    "  • Time period for crime data (7 to 28 days)",
    "",
    "Feel free to answer just the questions for the areas where you need help! You don't have to answer all of them."
  ],
  "confidence": 0.85,
  "business_context": {{"type": "...", "industry": "...", "description": "..."}},
  "location": "..."
}}

EXAMPLE 2 - When you have complete information and can call skills:
{{
  "skills_to_call": ["score_mentor", "cal_business", "thomasnet"],
  "parameters": {{
    "score_mentor": {{
      "industry_filter": "Healthcare",
      "expertise_filter": "Business Plan",
      "limit": 5
    }},
    "cal_business": {{
      "entity_type": "Limited Liability Companies - California (Domestic)"
    }},
    "thomasnet": {{
      "search_term": "dental equipment",
      "limit": 5,
      "verified_only": false
    }}
  }},
  "missing_info": [],
  "confidence": 0.9,
  "business_context": {{"type": "dental clinic", "industry": "healthcare"}},
  "location": "San Jose, CA"
}}

**IMPORTANT:** 
- Adapt the examples to match the user's actual business type and location
- The "parameters" field MUST be a nested dictionary: parameters[skill_name][param_name] = value
- Each skill's parameters must be grouped under its skill name key

**CRITICAL Rules for Output:**
- skills_to_call should be EMPTY [] until you have complete information
- missing_info should contain friendly, conversational questions
- Break down questions clearly with bullet points or numbering
- Explain what each piece of information will be used for
- Only populate skills_to_call when you have EXPLICIT values (not assumed) for ALL required parameters
- STRUCTURE: parameters MUST be {{ "skill_name": {{ "param1": "value1", "param2": "value2" }} }}

{context}User message: {user_message}

Extract parameters and return ONLY valid JSON (no markdown, no code blocks):"""

        try:
            # #region agent log
            log_debug("C", "Generating content", {"use_new_sdk": self.use_new_sdk, "prompt_length": len(prompt)})
            # #endregion
            
            if self.use_new_sdk:
                response = self.client.models.generate_content(
                    model="gemini-3-flash-preview",
                    contents=prompt,
                )
                response_text = response.text.strip()
            else:
                response = self.model.generate_content(prompt)
                response_text = response.text.strip()
            
            # #region agent log
            log_debug("C", "Content generated", {"response_length": len(response_text)})
            # #endregion
            
            # Remove markdown code blocks if present
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
                response_text = response_text.strip()
            
            # Parse JSON
            extracted_data = json.loads(response_text)
            
            # Validate and create ExtractedParameters
            return ExtractedParameters(**extracted_data)
            
        except json.JSONDecodeError as e:
            # If JSON parsing fails, return a safe default
            import traceback
            # #region agent log
            log_debug("C", f"JSON decode error: {str(e)}", {"response_text": response_text[:500] if 'response_text' in locals() else 'N/A'})
            # #endregion
            print(f"JSON decode error in LLM service: {str(e)}")
            print(f"Response text was: {response_text[:500] if 'response_text' in locals() else 'N/A'}")
            print(traceback.format_exc())
            return ExtractedParameters(
                skills_to_call=[],
                parameters={},
                missing_info=["I couldn't understand your request. Could you provide more details about what you need help with?"],
                confidence=0.0
            )
        except Exception as e:
            # Handle other errors - log the actual error
            import traceback
            error_msg = str(e)
            # #region agent log
            log_debug("C", f"Error in extract_parameters: {error_msg}")
            # #endregion
            print(f"Error in LLM service extract_parameters: {error_msg}")
            print(traceback.format_exc())
            
            # Provide more specific error messages
            if "api_key" in error_msg.lower() or "authentication" in error_msg.lower():
                error_display = "API authentication error. Please check your Gemini API key configuration."
            elif "quota" in error_msg.lower() or "rate limit" in error_msg.lower():
                error_display = "API rate limit exceeded. Please try again in a moment."
            elif "network" in error_msg.lower() or "connection" in error_msg.lower():
                error_display = "Network error. Please check your internet connection and try again."
            else:
                error_display = f"I encountered an error: {error_msg}. Please try again."
            
            return ExtractedParameters(
                skills_to_call=[],
                parameters={},
                missing_info=[error_display],
                confidence=0.0
            )
    
    def generate_summary(self, results: Dict[str, Any]) -> str:
        """
        Generate a summary message from the skill results.
        
        Args:
            results: Dictionary of skill results
            
        Returns:
            Summary message string
        """
        summary_parts = []
        
        for skill_name, result in results.items():
            if result.get("success"):
                if skill_name == "score_mentor" and result.get("data", {}).get("mentors"):
                    count = len(result["data"]["mentors"])
                    summary_parts.append(f"Found {count} mentor(s) matching your criteria.")
                
                elif skill_name == "cal_business" and result.get("data", {}).get("forms"):
                    count = len(result["data"]["forms"])
                    summary_parts.append(f"Found {count} business registration form(s).")
                
                elif skill_name == "thomasnet" and result.get("data", {}).get("suppliers"):
                    count = len(result["data"]["suppliers"])
                    summary_parts.append(f"Found {count} supplier(s) for your needs.")
                
                elif skill_name == "grants" and result.get("data", {}).get("grants"):
                    count = len(result["data"]["grants"])
                    summary_parts.append(f"Found {count} grant opportunity(ies).")
                
                elif skill_name == "safety" and result.get("data"):
                    incidents = result["data"].get("total_incidents", 0)
                    summary_parts.append(f"Safety assessment completed. Found {incidents} incident(s) in the area.")
        
        if not summary_parts:
            return "I've processed your request. Check the results below for details."
        
        return " ".join(summary_parts)
