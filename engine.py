import os
import asyncio
import edge_tts
from manim import *
from moviepy.editor import VideoFileClip, AudioFileClip

# --- SETTINGS ---
PROJECT_DIR = "D:/TalentBridge_Course_Engine"
AUDIO_PATH = f"{PROJECT_DIR}/temp_audio/rest_vs_graphql.mp3"
MANIM_OUTPUT_PATH = f"{PROJECT_DIR}/media/videos/engine/1080p60/TechLesson.mp4"
FINAL_VIDEO_PATH = f"{PROJECT_DIR}/output_videos/REST_vs_GraphQL_Master.mp4"

# 1. AUDIO ENGINE: Generate Voiceover (~60 seconds of audio)
async def generate_audio(text, output_path):
    print("Generating Audio...")
    communicate = edge_tts.Communicate(text, "en-IN-PrabhatNeural")
    await communicate.save(output_path)
    print(f"Audio saved to {output_path}")

# 2. VISUAL ENGINE: Manim Animation
class TechLesson(Scene):
    def construct(self):
        # --- SCENE 1: Introduction (0 - 8 seconds) ---
        title = Text("REST vs. GraphQL", font_size=60, color=BLUE)
        subtitle = Text("TalentBridge Technical Series", font_size=30, color=GRAY)
        subtitle.next_to(title, DOWN)
        
        self.play(Write(title), run_time=2)
        self.play(FadeIn(subtitle), run_time=1)
        self.wait(4)
        self.play(FadeOut(title), FadeOut(subtitle), run_time=1)

        # --- SCENE 2: REST Architecture (8 - 30 seconds) ---
        rest_title = Text("1. REST API Architecture", font_size=40, color=YELLOW).to_edge(UP)
        self.play(FadeIn(rest_title))

        # Create endpoints
        client = Rectangle(width=2, height=1, color=WHITE).shift(LEFT * 4)
        client_text = Text("Client", font_size=24).move_to(client.get_center())
        
        ep1 = Rectangle(width=3, height=1, color=RED).shift(RIGHT * 3 + UP * 1.5)
        ep1_text = Text("GET /users", font_size=24).move_to(ep1.get_center())
        
        ep2 = Rectangle(width=3, height=1, color=RED).shift(RIGHT * 3 + DOWN * 1.5)
        ep2_text = Text("GET /posts", font_size=24).move_to(ep2.get_center())

        self.play(Create(client), Write(client_text), run_time=1)
        self.play(Create(ep1), Write(ep1_text), Create(ep2), Write(ep2_text), run_time=2)
        
        # Arrows showing multiple requests
        a1 = Arrow(client.get_right(), ep1.get_left(), color=GRAY)
        a2 = Arrow(client.get_right(), ep2.get_left(), color=GRAY)
        
        self.play(GrowArrow(a1), GrowArrow(a2), run_time=2)
        
        # Text for Over-fetching
        prob_text = Text("Problem: Over-fetching & Under-fetching", font_size=24, color=RED)
        prob_text.next_to(client, DOWN * 2)
        self.play(Write(prob_text), run_time=2)
        self.wait(7) # Hold for voiceover

        self.play(FadeOut(Group(rest_title, client, client_text, ep1, ep1_text, ep2, ep2_text, a1, a2, prob_text)))

        # --- SCENE 3: GraphQL Architecture (30 - 60 seconds) ---
        gql_title = Text("2. GraphQL Architecture", font_size=40, color=GREEN).to_edge(UP)
        self.play(FadeIn(gql_title))

        client_gql = Rectangle(width=2, height=1, color=WHITE).shift(LEFT * 4)
        client_gql_text = Text("Client", font_size=24).move_to(client_gql.get_center())
        
        # Single Endpoint
        ep_gql = Rectangle(width=3, height=1, color=GREEN).shift(RIGHT * 3)
        ep_gql_text = Text("POST /graphql", font_size=24).move_to(ep_gql.get_center())

        self.play(Create(client_gql), Write(client_gql_text), Create(ep_gql), Write(ep_gql_text), run_time=2)

        # Single Arrow
        a_gql = Arrow(client_gql.get_right(), ep_gql.get_left(), color=GREEN)
        self.play(GrowArrow(a_gql), run_time=1)

        # FIX: Replaced buggy 'Code' block with robust 'Text' block
        code_str = "{\n  user(id: 1) {\n    name\n    posts\n  }\n}"
        code_block = Text(code_str, font_size=24, color="#A6E22E").next_to(client_gql, DOWN * 2).align_to(client_gql, LEFT)
        
        self.play(Write(code_block), run_time=3)
        self.wait(8) # Hold for voiceover explanation

        # Success text
        success_text = Text("Result: Exact Data, One Request", font_size=24, color=GREEN).next_to(code_block, RIGHT * 1.5)
        self.play(Write(success_text), run_time=2)
        self.wait(5)
        
        self.play(FadeOut(Group(gql_title, client_gql, client_gql_text, ep_gql, ep_gql_text, a_gql, code_block, success_text)))

        # Outro
        outro = Text("Thanks for watching!", font_size=48, color=BLUE)
        self.play(Write(outro), run_time=2)
        self.wait(2)


# 3. ASSEMBLY ENGINE: Stitch Audio and Video
def assemble_video():
    print("\nAssembling final video...")
    
    if not os.path.exists(MANIM_OUTPUT_PATH):
        print(f"\nERROR: Manim output not found at {MANIM_OUTPUT_PATH}")
        return

    video_clip = VideoFileClip(MANIM_OUTPUT_PATH)
    audio_clip = AudioFileClip(AUDIO_PATH)
    
    # Trim video or audio if one is slightly longer to match perfectly
    final_duration = min(video_clip.duration, audio_clip.duration)
    video_clip = video_clip.subclip(0, final_duration)
    audio_clip = audio_clip.subclip(0, final_duration)

    final_clip = video_clip.set_audio(audio_clip)
    
    final_clip.write_videofile(FINAL_VIDEO_PATH, codec="libx264", audio_codec="aac")
    print(f"\nSUCCESS! Final video ready at: {FINAL_VIDEO_PATH}")

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    
    script_text = """
    Welcome to TalentBridge Engineering. Today, we are breaking down REST APIs versus GraphQL. 
    For years, REST has been the industry standard. In a REST architecture, you have multiple specific endpoints. 
    For example, a user endpoint fetches user data, and a posts endpoint fetches their posts. 
    This often leads to two problems: Over-fetching, where you get more data than you need, 
    and Under-fetching, which requires making multiple network requests just to load one page. 
    Enter GraphQL. Instead of multiple endpoints, GraphQL uses a single endpoint. 
    With GraphQL, the client sends a specific query describing exactly the data it needs, 
    and the server responds with a JSON object containing precisely that data. Nothing more, nothing less. 
    This reduces payload size, improves performance, and makes scaling front-end applications much easier.
    """
    
    # Step 1: Generate Audio
    asyncio.run(generate_audio(script_text, AUDIO_PATH))
    
    # Step 2: Run Manim Animation (-qh means Quality High: 1080p, 60fps)
    print("Rendering Visuals...")
    os.system(f"manim -qh engine.py TechLesson")
    
    # Step 3: Assemble everything
    assemble_video()