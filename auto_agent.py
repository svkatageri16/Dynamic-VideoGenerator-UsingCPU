import os
import subprocess
import asyncio
import edge_tts
import time
from mutagen.mp3 import MP3
from google import genai
from google.genai.errors import APIError
from groq import Groq
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips

# --- Configuration ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY") 
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "YOUR_GROQ_API_KEY") 

gemini_client = genai.Client(api_key=GEMINI_API_KEY)
groq_client = Groq(api_key=GROQ_API_KEY)

GEMINI_MODEL = 'gemini-2.5-flash'
GROQ_MODEL = 'llama-3.3-70b-versatile'

PROJECT_DIR = "D:/TalentBridge_Course_Engine"
MANIM_SCRIPT_PATH = f"{PROJECT_DIR}/generated_script.py"
AUDIO_PATH = f"{PROJECT_DIR}/temp_audio/dynamic_voice.mp3"
FINAL_VIDEO_PATH = f"{PROJECT_DIR}/output_videos/Final_Dynamic_Video.mp4"

os.makedirs(f"{PROJECT_DIR}/temp_audio", exist_ok=True)
os.makedirs(f"{PROJECT_DIR}/output_videos", exist_ok=True)


# --- THE BULLETPROOF DUAL-LLM ROUTER ---
def smart_llm_call(prompt: str, system_instruction: str = "") -> str:
    """Tries Gemini. If ANY error occurs (429, 503, timeout), falls back to Groq instantly."""
    
    full_prompt = f"{system_instruction}\n\n{prompt}" if system_instruction else prompt

    try:
        # ATTEMPT 1: Primary Engine (Gemini)
        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            contents=full_prompt,
        )
        return response.text.replace().strip()

    except Exception as gemini_err:
        # CATCH-ALL: If Gemini fails for ANY reason, log it and switch to Groq.
        print(f"\n[Router Alert] Gemini failed ({type(gemini_err).__name__}). Falling back to Groq Llama 3...")
        
        try:
            # ATTEMPT 2: Fallback Engine (Groq)
            chat_completion = groq_client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": prompt}
                ],
                model=GROQ_MODEL,
                temperature=0.2,
            )
            return chat_completion.choices[0].message.content.strip()
            
        except Exception as groq_err:
            # FATAL: Both APIs are completely down.
            print(f"\n[FATAL Router Error] Both Gemini and Groq failed. Groq Error: {groq_err}")
            raise Exception("CRITICAL: Both Primary (Gemini) and Fallback (Groq) AI agents are currently unavailable.")


# --- 1. THE SCRIPT AGENT (Dynamic Duration & Structure) ---
def generate_voiceover_script(prompt):
    print("\n[Script Agent] Writing educational script...")
    system_instruction = """
    Write a highly engaging educational voiceover script. 
    YOU decide the length based on the complexity of the topic (anywhere from 30 seconds to 3 minutes).
    Structure it strictly as:
    1. Hook/Intro: Introduce the concept simply.
    2. Deep Dive: Explain the core mechanics or math in depth.
    3. Outro: A quick summary and sign-off.
    DO NOT include visual directions, brackets, or markdown. ONLY output the words to be spoken.
    """
    return smart_llm_call(prompt=f"Explain this concept: '{prompt}'", system_instruction=system_instruction)
    
    # Strip markdown asterisks ONLY from the voiceover, protecting the Python code
    return raw_script.replace("*", "").strip()


# --- 2. THE AUDIO ENGINE ---
async def generate_audio(text, output_path):
    print("\n[Audio Engine] Synthesizing voiceover...")
    communicate = edge_tts.Communicate(text, "en-IN-PrabhatNeural")
    await communicate.save(output_path)


# --- 3. THE CODER AGENT (Script-Aware 3B1B Engine) ---
def generate_manim_code(prompt, audio_duration, voiceover_script):
    print(f"\n[Coder Agent] Architecting high-performance Manim scene for {audio_duration}s...")
    
    system_instruction = f"""
    You are an elite mathematical animator mimicking the 3Blue1Brown visual style using Manim CE.
    
    CRITICAL AUDIO SYNCHRONIZATION (THE SCRIPT):
    You are animating to this EXACT voiceover script:
    "{voiceover_script}"
    
    The audio track takes EXACTLY {audio_duration} seconds to read.
    You MUST read the script above and choreograph your animations to match the conceptual flow of the words. 
    - When the script introduces a concept, animate it onto the screen.
    - When the script moves to a new concept, clear the screen and animate the next part.
    - Mathematically pace your `run_time` and `self.wait()` commands so the visual beats align with the script and sum up to exactly {audio_duration} seconds.

    CRITICAL TEXT LAYOUT & WRAPPING RULES (ABSOLUTELY MANDATORY):
    1. NEVER use `Text()` without a `width` parameter. If you use `Text` or `MarkupText` for sentences, you MUST specify `width=config.frame_width - 2`. 
    2. DO NOT use `scale_to_fit_width` on text blocks. Rely on the `width` parameter.
    3. NO OVERLAPPING: You MUST group elements sequentially. Use `VGroup(*objects).arrange(DOWN, buff=0.7)`. Then center the entire group with `group.move_to(ORIGIN)`.
    4. RESPONSIVE EQUATIONS: If an equation is too wide, only then use `equation.scale_to_fit_width(config.frame_width - 2)`.

    STRICT 3B1B AESTHETIC:
    1. Class MUST be named 'DynamicScene'. Output ONLY valid Python code.
    2. PREMIUM ANIMATIONS: Use `Write()`, `FadeIn(shift=UP)`, and `Transform(eq1, eq2)` to morph formulas dynamically.
    3. ABSTRACT ONLY: Use simple shapes (Circles, Lines, Axes) and `MathTex`. NEVER use `ImageMobject`.
    """
    
    code = smart_llm_call(prompt=f"CONCEPT TO ANIMATE: {prompt}", system_instruction=system_instruction)
    code = code.replace("```python", "").replace("```", "").strip()
    
    with open(MANIM_SCRIPT_PATH, "w") as f:
        f.write(code)
    
    return code


# --- 4. THE CRITIC AGENT (Cache-Busting & Self-Healing) ---
def execute_and_heal(max_retries=4):
    error_history = ""
    for attempt in range(max_retries):
        print(f"\n[Engine] Compiling Video (Attempt {attempt + 1}/{max_retries})...")
        
        # CRITICAL FIX: Added --disable_caching to prevent mixing old and new video concepts
        command = f"manim -qh --disable_caching {MANIM_SCRIPT_PATH} DynamicScene"
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        stdout, stderr = process.communicate()
        
        if process.returncode == 0:
            print("[Engine] Compilation Successful!")
            return True
        else:
            print(f"[Error] Compilation failed on attempt {attempt + 1}.")
            error_tail = stderr[-1000:] if stderr else "Unknown error"
            
            print(f"\n--- MANIM TRACEBACK ---\n{error_tail}\n-----------------------\n")
            
            if attempt < max_retries - 1:
                print("[Critic Agent] Pausing to respect rate limits...")
                time.sleep(8) 
                
                print("[Critic Agent] Analyzing traceback to heal code...")
                error_history += f"\nAttempt {attempt + 1} Failed with:\n{error_tail}\n"
                
                with open(MANIM_SCRIPT_PATH, "r") as f:
                    bad_code = f.read()
                
                system_instruction = "You are a debugging agent for Manim CE. Fix the structural errors based on the traceback. Ensure VGroups are used for layout to prevent overlapping. Return ONLY raw, corrected Python code."
                fix_prompt = f"HISTORY OF FAILURES:\n{error_history}\n\nCURRENT BROKEN CODE:\n{bad_code}"
                
                try:
                    fixed_code = smart_llm_call(prompt=fix_prompt, system_instruction=system_instruction)
                    fixed_code = fixed_code.replace("```python", "").replace("```", "").strip()
                    with open(MANIM_SCRIPT_PATH, "w") as f:
                        f.write(fixed_code)
                except Exception as api_err:
                    print(f"[API Error] Limit hit: {api_err}. Pausing longer...")
                    time.sleep(15) 
            else:
                return False


# --- 5. THE COMPILER ---
def assemble_video():
    print("\n[Compiler] Synchronizing and Rendering Master File...")
    
    # CRITICAL FIX: Pointing to the new High Quality (1080p60) folder
    video_path = f"{PROJECT_DIR}/media/videos/generated_script/1080p60/DynamicScene.mp4"
    
    if not os.path.exists(video_path):
        print(f"[Compiler Error] Video asset missing at {video_path}")
        return

    video_clip = VideoFileClip(video_path)
    audio_clip = AudioFileClip(AUDIO_PATH)
    
    # Freeze final frame to ensure perfect sync if video finishes slightly early
    if video_clip.duration < audio_clip.duration:
        last_frame_time = max(0, video_clip.duration - 0.1)
        last_frame = video_clip.to_ImageClip(t=last_frame_time)
        last_frame = last_frame.set_duration(audio_clip.duration - video_clip.duration)
        video_clip = concatenate_videoclips([video_clip, last_frame])
    else:
        video_clip = video_clip.subclip(0, audio_clip.duration)

    final_clip = video_clip.set_audio(audio_clip)
    final_clip.write_videofile(FINAL_VIDEO_PATH, codec="libx264", audio_codec="aac")
    print(f"\n[Success] Autonomous Pipeline Complete: {FINAL_VIDEO_PATH}")


# --- MASTER EXECUTION PIPELINE ---
def run_pipeline(user_prompt: str) -> str:
    # STEP 1: AI writes the script
    voiceover_script = generate_voiceover_script(user_prompt)
    
    # STEP 2: Generate the MP3 file immediately
    asyncio.run(generate_audio(voiceover_script, AUDIO_PATH))
    
    # STEP 3: Measure exact duration
    audio_file = MP3(AUDIO_PATH)
    audio_duration = round(audio_file.info.length)
    
    # STEP 4: Pass BOTH duration AND the actual script text to the Coder Agent
    generate_manim_code(user_prompt, audio_duration, voiceover_script)
    
    # STEP 5: Compile Manim and Self-Heal
    success = execute_and_heal(max_retries=4)
    
    if success:
        # STEP 6: Final Assembly
        assemble_video()
        return FINAL_VIDEO_PATH
    else:
        raise Exception("The AI struggled to compile this specific layout. Please try simplifying your prompt.")