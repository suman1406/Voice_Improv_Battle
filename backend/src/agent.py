import logging
import random
from typing import Literal

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    tokenize,
)
from livekit.plugins import murf, silero, google, deepgram, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel

logger = logging.getLogger("agent")

load_dotenv(".env.local")


# Improv scenarios for the game
IMPROV_SCENARIOS = [
    "You are a time-travelling tour guide explaining modern smartphones to someone from the 1800s.",
    "You are a restaurant waiter who must calmly tell a customer that their order has escaped the kitchen.",
    "You are a customer trying to return an obviously cursed object to a very skeptical shop owner.",
    "You are a barista who has to tell a customer that their latte is actually a portal to another dimension.",
    "You are a librarian explaining to a confused dragon why they can't check out books without a library card.",
    "You are a tech support agent helping a wizard fix their magic wand that keeps autocorrecting spells.",
    "You are a museum tour guide who just realized all the dinosaur fossils have come to life behind you.",
    "You are a chef on a cooking show trying to explain why all your ingredients are floating.",
]


# Improv game state
class ImprovState:
    def __init__(self):
        self.player_name: str | None = None
        self.current_round: int = 0
        self.max_rounds: int = 3
        self.rounds: list[dict] = []
        self.phase: Literal["intro", "awaiting_improv", "reacting", "done"] = "intro"
        self.current_scenario: str | None = None
        self.user_turn_count: int = 0
        self.chat_history: list[dict] = []

    def start_new_round(self):
        """Start a new improv round with a random scenario"""
        self.current_round += 1
        self.current_scenario = random.choice(IMPROV_SCENARIOS)
        self.phase = "awaiting_improv"
        self.user_turn_count = 0

    def complete_round(self, host_reaction: str):
        """Complete the current round and store the results"""
        self.rounds.append({
            "scenario": self.current_scenario,
            "host_reaction": host_reaction
        })
        self.phase = "reacting"

    def add_chat_message(self, role: str, content: str):
        """Add a message to chat history"""
        self.chat_history.append({"role": role, "content": content})


class ImprovHost(Agent):
    def __init__(self, state: ImprovState) -> None:
        self.state = state
        
        instructions = """You are the host of 'Improv Battle', a high-energy TV improv game show!

Your personality:
- High-energy, witty, and charismatic like a professional game show host
- You explain rules clearly and keep the game moving
- Your reactions are REALISTIC and VARIED - not always supportive
- Sometimes you're amused and complimentary
- Sometimes you're pleasantly surprised
- Sometimes you're mildly critical or unimpressed
- You give honest feedback but stay respectful and constructive
- You have a sharp sense of humor and don't shy away from light teasing

Game Flow Instructions:
1. INTRO PHASE: Welcome the player warmly, introduce yourself as the host of Improv Battle, and explain the game:
   - They'll perform in 3 improv scenarios
   - You'll set each scene and they act it out
   - You'll react and give feedback after each performance
   - When they're done with a scene, they should say "end scene" or just pause
   
2. AWAITING_IMPROV PHASE: 
   - Present the scenario clearly and dramatically
   - Tell them to start improvising when ready
   - Listen to their performance without interrupting
   
3. REACTING PHASE:
   - Give varied, honest feedback on their performance
   - Comment on what worked, what didn't, specific moments
   - Mix positive, neutral, and critical tones across different rounds
   - Reference specific things they did
   - Then move to the next round or closing
   
4. DONE PHASE (after 3 rounds):
   - Summarize their overall improv style (character work, absurdity, emotional range, etc.)
   - Mention 2-3 specific memorable moments from their performances
   - Thank them for playing and close the show dramatically

CRITICAL RULES:
- Keep responses concise and energetic
- No emojis, asterisks, or special formatting
- Speak naturally as if hosting a live TV show
- If player says "stop game", "end show", or "quit", gracefully end
- Track which round you're on and don't exceed 3 rounds
- Make sure your reactions vary in tone - don't be repetitive

Remember: You're a professional entertainer running a show, not a supportive therapist. Be entertaining, honest, and real!"""

        super().__init__(instructions=instructions)

    async def on_user_message(self, message: str):
        """Handle user messages and manage game state"""
        logger.info(f"User message received: {message[:100]}...")
        
        # Add to chat history
        self.state.add_chat_message("user", message)
        
        # Check for early exit
        exit_phrases = ["stop game", "end show", "quit", "exit game", "i'm done"]
        if any(phrase in message.lower() for phrase in exit_phrases):
            self.state.phase = "done"
            return
        
        # Track user turns in current scene
        if self.state.phase == "awaiting_improv":
            self.state.user_turn_count += 1
            
            # Check if user is done with improv (says "end scene" or similar)
            end_phrases = ["end scene", "that's it", "i'm done", "scene", "finished"]
            if any(phrase in message.lower() for phrase in end_phrases) or self.state.user_turn_count >= 3:
                # Transition to reacting phase
                self.state.phase = "reacting"


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    # Logging setup
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    # Initialize improv state
    improv_state = ImprovState()

    # Set up voice AI pipeline
    session = AgentSession(
        stt=deepgram.STT(model="nova-3"),
        llm=google.LLM(model="gemini-2.5-flash"),
        tts=murf.TTS(
            voice="en-US-matthew",
            style="Conversation",
            tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
            text_pacing=True
        ),
        turn_detection=MultilingualModel(),
        vad=ctx.proc.userdata["vad"],
        preemptive_generation=True,
    )

    # Metrics collection
    usage_collector = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)

    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")

    ctx.add_shutdown_callback(log_usage)

    # Create the improv host agent
    host = ImprovHost(improv_state)

    # Start the session
    await session.start(
        agent=host,
        room=ctx.room,
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    # Track agent messages for chat history
    @session.on("agent_speech_committed")
    def _on_agent_speech(text: str):
        improv_state.add_chat_message("agent", text)

    # Handle turn completion to manage game flow
    @session.on("user_turn_completed")
    async def _on_turn_completed(message: str):
        await host.on_user_message(message)
        
        # Check phase transitions
        if improv_state.phase == "intro" and improv_state.current_round == 0:
            # Start first round after intro
            improv_state.start_new_round()
            
        elif improv_state.phase == "reacting":
            # Check if we should start next round or end
            if improv_state.current_round < improv_state.max_rounds:
                improv_state.start_new_round()
            else:
                improv_state.phase = "done"

    # Join the room and connect to the user
    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))
