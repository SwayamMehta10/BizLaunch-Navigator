"""Orchestrator for executing Browser Use skills."""
import asyncio
from typing import Dict, Any, Optional
from browser_use_sdk import BrowserUse
from app.config import settings
from app.models import (
    ScoreMentorParams,
    CalBusinessParams,
    ThomasnetParams,
    GrantParams,
    SafetyParams,
    SkillResult
)


class SkillOrchestrator:
    """Orchestrates Browser Use skill executions."""
    
    def __init__(self):
        """Initialize Browser Use client."""
        self.client = BrowserUse(api_key=settings.browser_use_api_key)
    
    def _parse_browser_use_result(self, result):
        """Parse Browser Use SDK response format."""
        import re
        
        # Handle if result is already a dict with proper structure
        if isinstance(result, dict) and 'data' in result:
            return result
        
        # Parse the string format: "success=True result={'data': {...}}"
        result_str = str(result)
        
        # Extract success status
        success_match = re.search(r'success=(True|False)', result_str)
        success = success_match.group(1) == 'True' if success_match else False
        
        # Extract result dict
        result_match = re.search(r"result=(\{.+?\})(?:\s+error=|$)", result_str, re.DOTALL)
        if result_match:
            try:
                import ast
                result_dict = ast.literal_eval(result_match.group(1))
                return result_dict
            except:
                pass
        
        # Fallback: return raw
        return {"raw": result_str}
    
    async def _retry_score_mentor_with_industry_match(self, params: Dict[str, Any], error_response: Dict) -> SkillResult:
        """Retry SCORE mentor skill with industry matching using LLM."""
        print(f"[SKILL:score_mentor] Retrying with industry matching...")
        
        # Extract available industries from error
        error_message = error_response.get('error', {}).get('message', '')
        
        # Use LLM to find closest match
        from app.llm_service import LLMService
        llm = LLMService()
        
        match_prompt = f"""Given the user's industry "{params.get('industry_filter', '')}" and this list of available industries:

{error_message}

Return ONLY the exact name of the single closest matching industry from the available list. Return just the industry name, nothing else."""

        try:
            import google
            if hasattr(google, 'genai'):
                from google import genai
                client = genai.Client(api_key=settings.gemini_api_key)
                response = client.models.generate_content(
                    model="gemini-3-flash-preview",
                    contents=match_prompt
                )
                matched_industry = response.text.strip().strip('"\'')
                print(f"[SKILL:score_mentor] LLM matched industry: {matched_industry}")
                
                # Retry with matched industry
                params['industry_filter'] = matched_industry
                return await self.execute_score_mentor(params)
            else:
                print(f"[SKILL:score_mentor] Gemini not available for retry")
                return SkillResult(
                    skill_name="score_mentor",
                    success=False,
                    error=f"Invalid industry: {error_message}"
                )
        except Exception as e:
            print(f"[SKILL:score_mentor] Error in retry: {str(e)}")
            return SkillResult(
                skill_name="score_mentor",
                success=False,
                error=f"Industry matching failed: {str(e)}"
            )
        
    async def execute_score_mentor(self, params: Dict[str, Any]) -> SkillResult:
        """Execute SCORE Mentor Matcher skill."""
        import time
        print(f"[SKILL:score_mentor] Starting execution...")
        try:
            # Validate that at least one filter is provided
            if not params.get("industry_filter") and not params.get("expertise_filter"):
                return SkillResult(
                    skill_name="score_mentor",
                    success=False,
                    error="At least one of industry_filter or expertise_filter must be provided"
                )
            
            # Prepare parameters
            skill_params = {
                "limit": params.get("limit", 10)
            }
            if params.get("industry_filter"):
                skill_params["industry_filter"] = params["industry_filter"]
            if params.get("expertise_filter"):
                skill_params["expertise_filter"] = params["expertise_filter"]
            
            print(f"[SKILL:score_mentor] Calling Browser Use API...")
            api_start = time.time()
            result = self.client.skills.execute_skill(
                skill_id=settings.score_mentor_skill_id,
                parameters=skill_params
            )
            api_time = time.time() - api_start
            print(f"[SKILL:score_mentor] ✓ API call completed in {api_time:.2f}s")
            
            # Parse Browser Use SDK response
            import json
            result_data = self._parse_browser_use_result(result)
            print(f"[SKILL:score_mentor] Parsed result: {json.dumps(result_data, indent=2)[:500]}...")
            
            # Check for INVALID_INDUSTRY error and retry
            if not result_data.get("success") and result_data.get("error", {}).get("code") == "INVALID_INDUSTRY":
                print(f"[SKILL:score_mentor] INVALID_INDUSTRY detected, attempting retry with matching...")
                return await self._retry_score_mentor_with_industry_match(params, result_data)
            
            return SkillResult(
                skill_name="score_mentor",
                success=result_data.get("success", True),
                data=result_data.get("data"),
                error=str(result_data.get("error")) if result_data.get("error") else None
            )
        except Exception as e:
            import traceback
            import json
            error_msg = str(e)
            print(f"Error executing score_mentor skill: {error_msg}")
            print(traceback.format_exc())
            return SkillResult(
                skill_name="score_mentor",
                success=False,
                error=f"Failed to retrieve mentors: {error_msg}"
            )
    
    async def execute_cal_business(self, params: Dict[str, Any]) -> SkillResult:
        """Execute Cal Business Registration Forms skill."""
        import time
        import json
        print(f"[SKILL:cal_business] Starting execution...")
        try:
            # Entity type is mandatory
            if not params.get("entity_type"):
                return SkillResult(
                    skill_name="cal_business",
                    success=False,
                    error="entity_type is required. Please specify the business entity type (e.g., LLC, Corporation, LLP)."
                )
            
            skill_params = {
                "entity_type": params["entity_type"]
            }
            
            print(f"[SKILL:cal_business] Calling Browser Use API with entity_type: {params['entity_type']}...")
            api_start = time.time()
            result = self.client.skills.execute_skill(
                skill_id=settings.cal_business_skill_id,
                parameters=skill_params
            )
            api_time = time.time() - api_start
            print(f"[SKILL:cal_business] ✓ API call completed in {api_time:.2f}s")
            
            result_data = self._parse_browser_use_result(result)
            print(f"[SKILL:cal_business] Parsed result: {json.dumps(result_data, indent=2)[:500]}...")
            
            return SkillResult(
                skill_name="cal_business",
                success=result_data.get("success", True),
                data=result_data.get("data"),
                error=str(result_data.get("error")) if result_data.get("error") else None
            )
        except Exception as e:
            import traceback
            error_msg = str(e)
            print(f"Error executing cal_business skill: {error_msg}")
            print(traceback.format_exc())
            return SkillResult(
                skill_name="cal_business",
                success=False,
                error=f"Failed to retrieve business forms: {error_msg}"
            )
    
    async def execute_thomasnet(self, params: Dict[str, Any]) -> SkillResult:
        """Execute Thomasnet Vendor Scout skill."""
        import time
        import json
        print(f"[SKILL:thomasnet] Starting execution...")
        try:
            if not params.get("search_term"):
                return SkillResult(
                    skill_name="thomasnet",
                    success=False,
                    error="search_term is required"
                )
            
            skill_params = {
                "search_term": params["search_term"],
                "limit": params.get("limit", 5),
                "verified_only": params.get("verified_only", False),
                "datadome": "P0UEyOHIJIq1h2Dk9gPIVEXmlSUPE20ifT6BNbzEZ8EZUGCGLijJ0IAwsx1DMv5EDEMh0N~WP8aeAUkRjhCutZZ5k87Jxly9LKdoC6WcWpgYeqI7E4hmTOEcZA6f9m15"
            }
            
            print(f"[SKILL:thomasnet] Calling Browser Use API for: {params['search_term']}...")
            api_start = time.time()
            result = self.client.skills.execute_skill(
                skill_id=settings.thomasnet_skill_id,
                parameters=skill_params
            )
            api_time = time.time() - api_start
            print(f"[SKILL:thomasnet] ✓ API call completed in {api_time:.2f}s")
            
            result_data = self._parse_browser_use_result(result)
            print(f"[SKILL:thomasnet] Parsed result: {json.dumps(result_data, indent=2)[:500]}...")
            
            return SkillResult(
                skill_name="thomasnet",
                success=result_data.get("success", True),
                data=result_data.get("data"),
                error=str(result_data.get("error")) if result_data.get("error") else None
            )
        except Exception as e:
            import traceback
            error_msg = str(e)
            print(f"Error executing thomasnet skill: {error_msg}")
            print(traceback.format_exc())
            return SkillResult(
                skill_name="thomasnet",
                success=False,
                error=f"Failed to retrieve suppliers: {error_msg}"
            )
    
    async def execute_grants(self, params: Dict[str, Any]) -> SkillResult:
        """Execute California Grant Opportunities skill."""
        import time
        import json
        print(f"[SKILL:grants] Starting execution...")
        try:
            if not params.get("keywords"):
                return SkillResult(
                    skill_name="grants",
                    success=False,
                    error="keywords is required"
                )
            
            skill_params = {
                "keywords": params["keywords"],
                "include_active": params.get("include_active", True),
                "include_forecasted": params.get("include_forecasted", True)
            }
            
            print(f"[SKILL:grants] Calling Browser Use API for keywords: {params['keywords']}...")
            api_start = time.time()
            result = self.client.skills.execute_skill(
                skill_id=settings.grant_skill_id,
                parameters=skill_params
            )
            api_time = time.time() - api_start
            print(f"[SKILL:grants] ✓ API call completed in {api_time:.2f}s")
            
            result_data = self._parse_browser_use_result(result)
            print(f"[SKILL:grants] Parsed result: {json.dumps(result_data, indent=2)[:500]}...")
            
            return SkillResult(
                skill_name="grants",
                success=result_data.get("success", True),
                data=result_data.get("data"),
                error=str(result_data.get("error")) if result_data.get("error") else None
            )
        except Exception as e:
            import traceback
            error_msg = str(e)
            print(f"Error executing grants skill: {error_msg}")
            print(traceback.format_exc())
            return SkillResult(
                skill_name="grants",
                success=False,
                error=f"Failed to retrieve grants: {error_msg}"
            )
    
    async def execute_safety(self, params: Dict[str, Any]) -> SkillResult:
        """Execute Neighborhood Safety Assessment skill."""
        import time
        import json
        print(f"[SKILL:safety] Starting execution...")
        try:
            if not params.get("location"):
                return SkillResult(
                    skill_name="safety",
                    success=False,
                    error="location is required"
                )
            
            skill_params = {
                "location": params["location"],
                "radius_miles": params.get("radius_miles", 0.5),
                "days_back": params.get("days_back", 7)
            }
            
            print(f"[SKILL:safety] Calling Browser Use API for location: {params['location']}...")
            api_start = time.time()
            result = self.client.skills.execute_skill(
                skill_id=settings.safety_skill_id,
                parameters=skill_params
            )
            api_time = time.time() - api_start
            print(f"[SKILL:safety] ✓ API call completed in {api_time:.2f}s")
            
            result_data = self._parse_browser_use_result(result)
            print(f"[SKILL:safety] Parsed result: {json.dumps(result_data, indent=2)[:500]}...")
            
            return SkillResult(
                skill_name="safety",
                success=result_data.get("success", True),
                data=result_data.get("data"),
                error=str(result_data.get("error")) if result_data.get("error") else None
            )
        except Exception as e:
            import traceback
            error_msg = str(e)
            print(f"Error executing safety skill: {error_msg}")
            print(traceback.format_exc())
            return SkillResult(
                skill_name="safety",
                success=False,
                error=f"Failed to retrieve safety data: {error_msg}"
            )
    
    async def execute_skills(self, skills_to_call: list, parameters: Dict[str, Dict[str, Any]]) -> Dict[str, SkillResult]:
        """
        Execute multiple skills in parallel.
        
        Args:
            skills_to_call: List of skill names to execute
            parameters: Dictionary mapping skill names to their parameters
            
        Returns:
            Dictionary mapping skill names to SkillResult objects
        """
        import time
        print(f"[ORCHESTRATOR] Starting execution of {len(skills_to_call)} skills: {skills_to_call}")
        
        tasks = []
        skill_mapping = {
            "score_mentor": self.execute_score_mentor,
            "cal_business": self.execute_cal_business,
            "thomasnet": self.execute_thomasnet,
            "grants": self.execute_grants,
            "safety": self.execute_safety
        }
        
        # Create tasks for each skill
        for skill_name in skills_to_call:
            if skill_name in skill_mapping:
                skill_params = parameters.get(skill_name, {})
                print(f"[ORCHESTRATOR] Creating task for {skill_name} with params: {skill_params}")
                tasks.append((skill_name, skill_mapping[skill_name](skill_params)))
        
        # Execute all skills in parallel
        results = {}
        if tasks:
            print(f"[ORCHESTRATOR] Gathering {len(tasks)} task(s) with asyncio.gather...")
            gather_start = time.time()
            task_results = await asyncio.gather(*[task[1] for task in tasks], return_exceptions=True)
            gather_time = time.time() - gather_start
            print(f"[ORCHESTRATOR] ✓ asyncio.gather completed in {gather_time:.2f}s")
            
            for (skill_name, _), result in zip(tasks, task_results):
                if isinstance(result, Exception):
                    import traceback
                    error_msg = str(result)
                    print(f"[ORCHESTRATOR] ✗ {skill_name} failed: {error_msg}")
                    print(traceback.format_exc())
                    results[skill_name] = SkillResult(
                        skill_name=skill_name,
                        success=False,
                        error=f"Failed to execute {skill_name}: {error_msg}"
                    )
                else:
                    print(f"[ORCHESTRATOR] ✓ {skill_name} completed successfully")
                    results[skill_name] = result
        
        return results

