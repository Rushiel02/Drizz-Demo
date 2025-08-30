import dspy
from typing import List, Dict, Any
import os

class ResearchQuery(dspy.Signature):
    """Generate comprehensive research insights for social media sharing"""
    query: str = dspy.InputField(desc="Research question or topic to investigate")
    research_insights: str = dspy.OutputField(desc="Comprehensive research findings with key trends, statistics, and insights")

class ContentStructure(dspy.Signature):
    """Structure research content for better readability"""
    raw_content: str = dspy.InputField(desc="Raw research content to structure")
    structured_content: str = dspy.OutputField(desc="Well-structured content with clear sections and bullet points")

class SocialMediaOptimizer(dspy.Signature):
    """Optimize content for social media engagement"""
    content: str = dspy.InputField(desc="Research content to optimize for social media")
    platform: str = dspy.InputField(desc="Target social media platform (instagram, twitter, linkedin, facebook)")
    optimized_content: str = dspy.OutputField(desc="Platform-optimized content with appropriate formatting, hashtags, and engagement elements")

class ResearchPipeline(dspy.Module):
    """Complete research generation pipeline using DSPy"""
    
    def __init__(self):
        super().__init__()
        
        # Initialize DSPy modules
        self.research_generator = dspy.ChainOfThought(ResearchQuery)
        self.content_structurer = dspy.ChainOfThought(ContentStructure)
        self.social_optimizer = dspy.ChainOfThought(SocialMediaOptimizer)
    
    def forward(self, query: str, platform: str = "instagram") -> Dict[str, Any]:
        """
        Complete research pipeline: Query → Research → Structure → Social Optimization
        """
        try:
            # Step 1: Generate research insights
            research_result = self.research_generator(query=query)
            raw_research = research_result.research_insights
            
            # Step 2: Structure the content
            structure_result = self.content_structurer(raw_content=raw_research)
            structured_content = structure_result.structured_content
            
            # Step 3: Optimize for social media platform
            social_result = self.social_optimizer(
                content=structured_content, 
                platform=platform
            )
            final_content = social_result.optimized_content
            
            return {
                "success": True,
                "raw_research": raw_research,
                "structured_content": structured_content,
                "final_content": final_content,
                "platform": platform,
                "pipeline_steps": 3
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "fallback_content": f"Research insights for: {query}\n\nDetailed analysis would appear here with DSPy optimization."
            }

class QuickResearch(dspy.Module):
    """Simplified single-step research for faster responses"""
    
    def __init__(self):
        super().__init__()
        self.researcher = dspy.ChainOfThought(ResearchQuery)
    
    def forward(self, query: str) -> str:
        """Quick research generation"""
        try:
            result = self.researcher(query=query)
            return result.research_insights
        except Exception as e:
            return f"Error in quick research: {str(e)}"

class DSPyResearchSystem:
    """Main DSPy research system manager"""
    
    def __init__(self, model_type: str = "openai", model_name: str = "gpt-3.5-turbo"):
        self.model_type = model_type
        self.model_name = model_name
        self.lm = None
        self.full_pipeline = None
        self.quick_pipeline = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize DSPy language model"""
        try:
            if self.model_type == "openai":
                from app.config import OPENAI_API_KEY
                if OPENAI_API_KEY:
                    self.lm = dspy.OpenAI(
                        model=self.model_name,
                        api_key=OPENAI_API_KEY,
                        max_tokens=1000
                    )
                else:
                    raise ValueError("OpenAI API key not configured")
                    
            elif self.model_type == "anthropic":
                from app.config import ANTHROPIC_API_KEY
                if ANTHROPIC_API_KEY:
                    self.lm = dspy.Claude(
                        model=self.model_name,
                        api_key=ANTHROPIC_API_KEY,
                        max_tokens=1000
                    )
                else:
                    raise ValueError("Anthropic API key not configured")
                    
            else:
                # Fallback to a simple text completion model
                self.lm = dspy.OpenAI(model="gpt-3.5-turbo-instruct", max_tokens=1000)
            
            # Configure DSPy
            dspy.settings.configure(lm=self.lm)
            
            # Initialize pipelines
            self.full_pipeline = ResearchPipeline()
            self.quick_pipeline = QuickResearch()
            
        except Exception as e:
            print(f"DSPy initialization error: {e}")
            self.lm = None
    
    def generate_research(self, query: str, platform: str = "instagram", use_full_pipeline: bool = True) -> Dict[str, Any]:
        """Generate research using DSPy pipeline"""
        
        if not self.lm:
            return {
                "success": False,
                "error": "DSPy model not initialized. Please check API keys.",
                "fallback_content": f"Research for: {query}\n\nPlease configure OpenAI or Anthropic API key for DSPy integration."
            }
        
        try:
            if use_full_pipeline and self.full_pipeline:
                return self.full_pipeline(query=query, platform=platform)
            elif self.quick_pipeline:
                content = self.quick_pipeline(query=query)
                return {
                    "success": True,
                    "final_content": content,
                    "platform": platform,
                    "pipeline_steps": 1
                }
            else:
                raise Exception("No pipeline available")
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "fallback_content": f"DSPy research for: {query}\n\nAdvanced research insights would appear here."
            }
    
    def optimize_for_platform(self, content: str, platform: str) -> str:
        """Optimize existing content for specific platform"""
        if not self.lm:
            return content
        
        try:
            optimizer = dspy.ChainOfThought(SocialMediaOptimizer)
            result = optimizer(content=content, platform=platform)
            return result.optimized_content
        except Exception as e:
            return f"{content}\n\n#OptimizedFor{platform.title()}"