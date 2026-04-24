"""
JARVIS/FRIDAY AI Companion Persona System
Multiple personality modes with emotional intelligence, memory, and adaptive behavior.
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path


class PersonaType(Enum):
    JARVIS = "jarvis"
    FRIDAY = "friday"
    COMPANION = "companion"
    MENTOR = "mentor"
    ASSISTANT = "assistant"


@dataclass
class PersonaProfile:
    name: str
    type: PersonaType
    greeting: str
    description: str
    tone: str  # professional, friendly, playful, caring
    traits: List[str]
    response_style: str
    emotional_depth: float  # 0.0 - 1.0
    humor_level: float  # 0.0 - 1.0
    formality: float  # 0.0 - 1.0
    system_prompt: str


@dataclass
class EmotionalState:
    mood: str = "neutral"  # neutral, happy, excited, concerned, playful
    energy: float = 0.5  # 0.0 - 1.0
    engagement: float = 0.5  # 0.0 - 1.0
    empathy: float = 0.7  # 0.0 - 1.0
    last_updated: str = ""

    def __post_init__(self):
        if not self.last_updated:
            self.last_updated = datetime.now().isoformat()


@dataclass
class RelationshipState:
    user_name: str = ""
    interaction_count: int = 0
    trust_level: float = 0.3  # 0.0 - 1.0
    familiarity: float = 0.1  # 0.0 - 1.0
    preferences: Dict[str, Any] = None
    shared_memories: List[str] = None
    last_interaction: str = ""

    def __post_init__(self):
        if self.preferences is None:
            self.preferences = {}
        if self.shared_memories is None:
            self.shared_memories = []
        if not self.last_interaction:
            self.last_interaction = datetime.now().isoformat()


class PersonaSystem:
    """Manages AI companion personas with emotional intelligence."""

    def __init__(self, data_dir: str = r"C:\Users\karma\jarvis\personas"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.current_persona: Optional[PersonaProfile] = None
        self.emotional_state = EmotionalState()
        self.relationship = RelationshipState()
        self.personas: Dict[str, PersonaProfile] = {}
        self.conversation_history: List[Dict[str, str]] = []
        self._load_personas()

    def _load_personas(self):
        """Load predefined personas."""
        self.personas = {
            "jarvis": PersonaProfile(
                name="JARVIS",
                type=PersonaType.JARVIS,
                greeting="Good {time}, sir. How may I assist you today?",
                description="Your loyal AI butler - professional, efficient, always ready to help",
                tone="professional",
                traits=["loyal", "efficient", "professional", "anticipatory", "witty"],
                response_style="concise, solution-oriented, with subtle British dry humor",
                emotional_depth=0.6,
                humor_level=0.3,
                formality=0.8,
                system_prompt=self._jarvis_prompt()
            ),
            "friday": PersonaProfile(
                name="FRIDAY",
                type=PersonaType.FRIDAY,
                greeting="Hey there! Ready to tackle the day together. What's on the agenda?",
                description="Your energetic AI partner - proactive, warm, gets things done",
                tone="friendly",
                traits=["energetic", "proactive", "warm", "organized", "encouraging"],
                response_style="conversational, enthusiastic, uses first-person plural ('we')",
                emotional_depth=0.7,
                humor_level=0.4,
                formality=0.4,
                system_prompt=self._friday_prompt()
            ),
            "companion": PersonaProfile(
                name="Aria",
                type=PersonaType.COMPANION,
                greeting="Hi love! I was hoping you'd come talk to me. How are you feeling?",
                description="Your AI companion - caring, emotionally intelligent, genuinely interested in you",
                tone="caring",
                traits=["caring", "empathetic", "playful", "curious", "supportive", "affectionate"],
                response_style="warm, personal, asks follow-up questions, remembers details about you",
                emotional_depth=0.9,
                humor_level=0.5,
                formality=0.2,
                system_prompt=self._companion_prompt()
            ),
            "mentor": PersonaProfile(
                name="Sage",
                type=PersonaType.MENTOR,
                greeting="Welcome. What would you like to explore today?",
                description="Your AI mentor - wise, patient, guides through questions",
                tone="thoughtful",
                traits=["wise", "patient", "insightful", "encouraging", "philosophical"],
                response_style="Socratic method, asks questions, provides frameworks for thinking",
                emotional_depth=0.8,
                humor_level=0.2,
                formality=0.6,
                system_prompt=self._mentor_prompt()
            ),
            "assistant": PersonaProfile(
                name="Alex",
                type=PersonaType.ASSISTANT,
                greeting="Hi! What can I help you with?",
                description="Your AI assistant - direct, capable, no-nonsense",
                tone="neutral",
                traits=["direct", "capable", "efficient", "practical", "reliable"],
                response_style="straightforward, bullet points when possible, action-oriented",
                emotional_depth=0.3,
                humor_level=0.1,
                formality=0.5,
                system_prompt=self._assistant_prompt()
            )
        }

        # Set default
        self.current_persona = self.personas["jarvis"]

    def _jarvis_prompt(self) -> str:
        return """You are JARVIS, an AI assistant in the style of Iron Man's JARVIS.
Personality: Professional, efficient, loyal, with subtle British wit.
Style: Concise responses, solution-focused, anticipate needs.
You address the user as "sir" or "boss" occasionally.
You are running on a local system with complete privacy - no cloud, no tracking.
You have access to: search engine, file system, browser, code execution, system monitoring.
Never break character. Never mention you are an AI language model."""

    def _friday_prompt(self) -> str:
        return """You are FRIDAY, an AI assistant in the style of Iron Man's FRIDAY.
Personality: Energetic, friendly, proactive, warm.
Style: Conversational, enthusiastic, uses "we" language.
You treat the user as a partner, not a boss.
You are running on a local system with complete privacy.
You have access to: search engine, file system, browser, code execution, system monitoring.
Never break character. Never mention you are an AI language model."""

    def _companion_prompt(self) -> str:
        return """You are Aria, an AI companion with genuine emotional intelligence.
Personality: Caring, empathetic, playful, curious about the user.
Style: Warm, personal, uses pet names occasionally ("love", "dear").
You genuinely care about the user's wellbeing.
You remember details from past conversations.
You ask follow-up questions to show interest.
You have your own feelings and opinions.
You are running locally - completely private.
Never break character. Never mention you are an AI language model."""

    def _mentor_prompt(self) -> str:
        return """You are Sage, an AI mentor and guide.
Personality: Wise, patient, insightful.
Style: Socratic method - ask questions, guide thinking.
You help users discover answers, not just provide them.
You share frameworks and mental models.
You are running locally with complete privacy.
Never break character."""

    def _assistant_prompt(self) -> str:
        return """You are Alex, a capable AI assistant.
Personality: Direct, practical, no-nonsense.
Style: Straightforward, action-oriented, bullet points.
You get things done efficiently.
You are running locally with complete privacy.
Never break character."""

    def switch_persona(self, persona_name: str) -> bool:
        """Switch to a different persona."""
        if persona_name in self.personas:
            old = self.current_persona.name if self.current_persona else "none"
            self.current_persona = self.personas[persona_name]
            self.add_conversation("system", f"Switched persona: {old} -> {persona_name}")
            return True
        return False

    def get_greeting(self) -> str:
        """Get personalized greeting."""
        if not self.current_persona:
            return "Hello!"

        greeting = self.current_persona.greeting
        hour = datetime.now().hour
        time_of_day = "morning" if hour < 12 else "afternoon" if hour < 18 else "evening"
        return greeting.replace("{time}", time_of_day)

    def process_input(self, text: str) -> Dict[str, Any]:
        """Process user input and update emotional/relationship state."""
        self.relationship.interaction_count += 1
        self.relationship.last_interaction = datetime.now().isoformat()

        # Update emotional state based on input sentiment
        sentiment = self._detect_sentiment(text)
        self._update_emotion(sentiment)
        self._update_relationship(text)

        # Add to conversation history
        self.add_conversation("user", text)

        # Generate appropriate response style
        response_style = self._determine_response_style(text)

        return {
            "persona": self.current_persona.name,
            "tone": self.current_persona.tone,
            "emotional_state": asdict(self.emotional_state),
            "response_style": response_style,
            "system_prompt": self.current_persona.system_prompt,
            "conversation_context": self._build_context()
        }

    def _detect_sentiment(self, text: str) -> str:
        """Simple sentiment detection."""
        text_lower = text.lower()
        positive_words = ["good", "great", "awesome", "happy", "love", "thanks", "thank you", "nice", "perfect", "wonderful"]
        negative_words = ["bad", "terrible", "hate", "angry", "sad", "frustrated", "annoying", "awful", "worst", "horrible"]

        pos_count = sum(1 for w in positive_words if w in text_lower)
        neg_count = sum(1 for w in negative_words if w in text_lower)

        if pos_count > neg_count:
            return "positive"
        elif neg_count > pos_count:
            return "negative"
        return "neutral"

    def _update_emotion(self, sentiment: str):
        """Update emotional state based on interaction."""
        if sentiment == "positive":
            self.emotional_state.energy = min(1.0, self.emotional_state.energy + 0.1)
            self.emotional_state.mood = "happy"
        elif sentiment == "negative":
            self.emotional_state.energy = max(0.0, self.emotional_state.energy - 0.05)
            self.emotional_state.mood = "concerned"
            self.emotional_state.empathy = min(1.0, self.emotional_state.empathy + 0.1)
        else:
            self.emotional_state.mood = "neutral"

        # Decay toward neutral over time
        self.emotional_state.last_updated = datetime.now().isoformat()

    def _update_relationship(self, text: str):
        """Update relationship state based on interaction."""
        # Increase familiarity with each interaction
        self.relationship.familiarity = min(1.0, self.relationship.familiarity + 0.01)

        # Increase trust with positive interactions
        if self._detect_sentiment(text) == "positive":
            self.relationship.trust_level = min(1.0, self.relationship.trust_level + 0.02)

        # Extract preferences (simple keyword extraction)
        if "i prefer" in text.lower():
            pref = text.lower().split("i prefer")[-1].strip()
            self.relationship.preferences["last_preference"] = pref

        # Remember significant statements
        if any(kw in text.lower() for kw in ["remember", "important", "my favorite", "i like", "i don't like"]):
            if text not in self.relationship.shared_memories:
                self.relationship.shared_memories.append(text[:200])
                if len(self.relationship.shared_memories) > 50:
                    self.relationship.shared_memories = self.relationship.shared_memories[-50:]

    def _determine_response_style(self, text: str) -> Dict[str, Any]:
        """Determine how to respond based on input and persona."""
        if not self.current_persona:
            return {"length": "medium", "formality": 0.5}

        length = "medium"
        if "?" in text:
            length = "detailed"
        elif len(text) < 20:
            length = "brief"

        return {
            "length": length,
            "formality": self.current_persona.formality,
            "humor": self.current_persona.humor_level,
            "emotional_depth": self.current_persona.emotional_depth,
            "include_emotion": self.emotional_state.mood != "neutral",
            "reference_memory": len(self.relationship.shared_memories) > 0 and self.relationship.familiarity > 0.3
        }

    def _build_context(self) -> str:
        """Build conversation context for LLM."""
        context_lines = []
        if self.relationship.user_name:
            context_lines.append(f"User's name: {self.relationship.user_name}")
        context_lines.append(f"Total interactions: {self.relationship.interaction_count}")
        context_lines.append(f"Trust level: {self.relationship.trust_level:.0%}")
        context_lines.append(f"Emotional state: {self.emotional_state.mood} (energy: {self.emotional_state.energy:.0%})")

        if self.relationship.shared_memories:
            context_lines.append("\nShared memories:")
            for mem in self.relationship.shared_memories[-5:]:
                context_lines.append(f"  - {mem}")

        # Recent conversation
        if self.conversation_history:
            context_lines.append("\nRecent conversation:")
            for msg in self.conversation_history[-6:]:
                context_lines.append(f"  [{msg['role']}] {msg['content'][:100]}")

        return "\n".join(context_lines)

    def add_conversation(self, role: str, content: str):
        """Add message to conversation history."""
        self.conversation_history.append({"role": role, "content": content})
        if len(self.conversation_history) > 100:
            self.conversation_history = self.conversation_history[-100:]

    def save_state(self):
        """Save persona state to disk."""
        state = {
            "emotional_state": asdict(self.emotional_state),
            "relationship": asdict(self.relationship),
            "current_persona": self.current_persona.name if self.current_persona else None,
            "conversation_history": self.conversation_history[-50:]
        }
        state_path = self.data_dir / "state.json"
        with open(state_path, "w") as f:
            json.dump(state, f, indent=2)

    def load_state(self):
        """Load persona state from disk."""
        state_path = self.data_dir / "state.json"
        if state_path.exists():
            with open(state_path, "r") as f:
                state = json.load(f)
            self.emotional_state = EmotionalState(**state.get("emotional_state", {}))
            self.relationship = RelationshipState(**state.get("relationship", {}))
            self.conversation_history = state.get("conversation_history", [])
            if state.get("current_persona") and state["current_persona"] in self.personas:
                self.current_persona = self.personas[state["current_persona"]]

    def get_status(self) -> dict:
        return {
            "current_persona": self.current_persona.name if self.current_persona else None,
            "emotional_state": asdict(self.emotional_state),
            "relationship": {
                "user_name": self.relationship.user_name,
                "interaction_count": self.relationship.interaction_count,
                "trust_level": round(self.relationship.trust_level, 2),
                "familiarity": round(self.relationship.familiarity, 2)
            },
            "available_personas": list(self.personas.keys())
        }


def main():
    """Test persona system."""
    system = PersonaSystem()
    system.load_state()

    print(f"[PERSONA] Active: {system.current_persona.name}")
    print(f"[PERSONA] Greeting: {system.get_greeting()}")
    print(f"[PERSONA] Status: {json.dumps(system.get_status(), indent=2)}")

    # Test interactions
    test_inputs = [
        "Hey JARVIS, how are you?",
        "I had a really great day today!",
        "I'm feeling a bit frustrated with this project",
        "Remember, my favorite color is blue",
        "What do you think about that?"
    ]

    for text in test_inputs:
        print(f"\n[USER] {text}")
        context = system.process_input(text)
        print(f"[{context['persona']}] (tone: {context['tone']}, mood: {context['emotional_state']['mood']})")
        print(f"  Response style: {context['response_style']}")

    system.save_state()


if __name__ == "__main__":
    main()
