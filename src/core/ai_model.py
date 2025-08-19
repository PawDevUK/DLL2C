import json
import torch
from typing import List, Dict, Optional, Any
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import requests
from pathlib import Path
import logging

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LocalAIModel:
    """Manages local AI models (Ollama, Hugging Face, etc.)"""
    
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.DEFAULT_MODEL
        self.model = None
        self.tokenizer = None
        self.pipeline = None
        self.model_type = self._detect_model_type()
        
    def _detect_model_type(self) -> str:
        """Detect the type of model being used"""
        if self.model_name.startswith("ollama:"):
            return "ollama"
        elif self.model_name.startswith("openai:"):
            return "openai"
        elif self.model_name.startswith("anthropic:"):
            return "anthropic"
        else:
            return "huggingface"
    
    def load_model(self) -> bool:
        """Load the specified model"""
        try:
            if self.model_type == "ollama":
                return self._load_ollama_model()
            elif self.model_type == "huggingface":
                return self._load_huggingface_model()
            elif self.model_type in ["openai", "anthropic"]:
                return True  # API-based models don't need loading
            return False
        except Exception as e:
            logger.error(f"Error loading model {self.model_name}: {e}")
            return False
    
    def _load_ollama_model(self) -> bool:
        """Load Ollama model"""
        model_name = self.model_name.replace("ollama:", "")
        try:
            # Check if Ollama is running
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m["name"] for m in models]
                if model_name not in model_names:
                    logger.info(f"Pulling Ollama model: {model_name}")
                    pull_response = requests.post(
                        "http://localhost:11434/api/pull",
                        json={"name": model_name},
                        timeout=300
                    )
                    if pull_response.status_code != 200:
                        logger.error(f"Failed to pull model {model_name}")
                        return False
                logger.info(f"Ollama model {model_name} ready")
                return True
            else:
                logger.error("Ollama server not running. Please start Ollama first.")
                return False
        except requests.exceptions.RequestException:
            logger.error("Cannot connect to Ollama. Please ensure Ollama is installed and running.")
            return False
    
    def _load_huggingface_model(self) -> bool:
        """Load Hugging Face model"""
        try:
            logger.info(f"Loading Hugging Face model: {self.model_name}")
            
            # Check if GPU is available
            device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Using device: {device}")
            
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                device_map="auto" if device == "cuda" else None,
                low_cpu_mem_usage=True
            )
            
            # Create pipeline
            self.pipeline = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if device == "cuda" else -1
            )
            
            logger.info(f"Successfully loaded {self.model_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading Hugging Face model: {e}")
            return False
    
    def generate_response(self, prompt: str, context: List[Dict] = None) -> str:
        """Generate a response from the AI model"""
        try:
            if self.model_type == "ollama":
                return self._generate_ollama_response(prompt, context)
            elif self.model_type == "huggingface":
                return self._generate_huggingface_response(prompt, context)
            elif self.model_type == "openai":
                return self._generate_openai_response(prompt, context)
            elif self.model_type == "anthropic":
                return self._generate_anthropic_response(prompt, context)
            else:
                return "Model type not supported"
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"Error generating response: {str(e)}"
    
    def _generate_ollama_response(self, prompt: str, context: List[Dict] = None) -> str:
        """Generate response using Ollama"""
        model_name = self.model_name.replace("ollama:", "")
        
        # Build context if provided
        full_prompt = prompt
        if context:
            context_str = "\n".join([f"Q: {item.get('question', '')}\nA: {item.get('answer', '')}" 
                                   for item in context])
            full_prompt = f"Context:\n{context_str}\n\nQuestion: {prompt}\nAnswer:"
        
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": model_name,
                    "prompt": full_prompt,
                    "temperature": settings.MODEL_TEMPERATURE,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json().get("response", "No response generated")
            else:
                return f"Error: {response.status_code} - {response.text}"
                
        except requests.exceptions.RequestException as e:
            return f"Connection error to Ollama: {str(e)}"
    
    def _generate_huggingface_response(self, prompt: str, context: List[Dict] = None) -> str:
        """Generate response using Hugging Face model"""
        if not self.pipeline:
            return "Model not loaded. Please load the model first."
        
        # Build context if provided
        full_prompt = prompt
        if context:
            context_str = "\n".join([f"Q: {item.get('question', '')}\nA: {item.get('answer', '')}" 
                                   for item in context])
            full_prompt = f"Context:\n{context_str}\n\nQuestion: {prompt}\nAnswer:"
        
        try:
            outputs = self.pipeline(
                full_prompt,
                max_length=len(full_prompt.split()) + settings.MAX_TOKENS,
                temperature=settings.MODEL_TEMPERATURE,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            generated_text = outputs[0]["generated_text"]
            # Extract only the new response part
            response = generated_text[len(full_prompt):].strip()
            return response if response else "No response generated"
            
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def _generate_openai_response(self, prompt: str, context: List[Dict] = None) -> str:
        """Generate response using OpenAI API (fallback)"""
        if not settings.OPENAI_API_KEY:
            return "OpenAI API key not configured"
        
        try:
            import openai
            client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            
            messages = []
            if context:
                for item in context:
                    messages.append({"role": "user", "content": item.get("question", "")})
                    messages.append({"role": "assistant", "content": item.get("answer", "")})
            
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=settings.MODEL_TEMPERATURE,
                max_tokens=settings.MAX_TOKENS
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"OpenAI API error: {str(e)}"
    
    def _generate_anthropic_response(self, prompt: str, context: List[Dict] = None) -> str:
        """Generate response using Anthropic API (fallback)"""
        if not settings.ANTHROPIC_API_KEY:
            return "Anthropic API key not configured"
        
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
            
            # Build context if provided
            full_prompt = prompt
            if context:
                context_str = "\n".join([f"Human: {item.get('question', '')}\nAssistant: {item.get('answer', '')}" 
                                       for item in context])
                full_prompt = f"{context_str}\n\nHuman: {prompt}\nAssistant:"
            
            response = client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=settings.MAX_TOKENS,
                temperature=settings.MODEL_TEMPERATURE,
                messages=[{"role": "user", "content": full_prompt}]
            )
            
            return response.content[0].text
            
        except Exception as e:
            return f"Anthropic API error: {str(e)}"
    
    def is_loaded(self) -> bool:
        """Check if the model is loaded and ready"""
        if self.model_type == "ollama":
            try:
                response = requests.get("http://localhost:11434/api/tags", timeout=5)
                return response.status_code == 200
            except:
                return False
        elif self.model_type == "huggingface":
            return self.model is not None and self.tokenizer is not None
        elif self.model_type in ["openai", "anthropic"]:
            return True
        return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        return {
            "name": self.model_name,
            "type": self.model_type,
            "loaded": self.is_loaded(),
            "temperature": settings.MODEL_TEMPERATURE,
            "max_tokens": settings.MAX_TOKENS
        }

# Global model instance
ai_model = LocalAIModel()
